import React, { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { generateInfographic } from '../api/imageGenerationApi';

function MainPageInfographics() {
  const location = useLocation();
  const navigate = useNavigate();
  const [email, setEmail] = useState(null);
  const [seller, setSeller] = useState('');
  const [asin, setAsin] = useState('');
  const [workType, setWorkType] = useState('');
  const [imageDimensions, setImageDimensions] = useState('1000x1000');
  const [imageSize, setImageSize] = useState('10 MB');
  const [dpi, setDpi] = useState('');
  const [customDimensions, setCustomDimensions] = useState('');
  const [customSize, setCustomSize] = useState('');
  const [customDpi, setCustomDpi] = useState('');
  const [uploadedImages, setUploadedImages] = useState([]);
  const [customPrompts, setCustomPrompts] = useState(['', '', '', '', '']);
  const [selectedInputImages, setSelectedInputImages] = useState([[], [], [], [], []]);
  const [inspirationalImages, setInspirationalImages] = useState([[], [], [], [], []]);
  const [inspirationalTags, setInspirationalTags] = useState(['', '', '', '', '']);
  const [generatedPreviews, setGeneratedPreviews] = useState([null, null, null, null, null]);
  const [previewImage, setPreviewImage] = useState(null);
  const [dragOverCard, setDragOverCard] = useState(null);
  const [generatingStates, setGeneratingStates] = useState([false, false, false, false, false]); // Loading states for each infographic
  
  // Progressive disclosure state
  const [attributesExpanded, setAttributesExpanded] = useState(true);
  const [themeExpanded, setThemeExpanded] = useState(true);
  
  // Theme mode state (dark by default)
  const [isDarkMode, setIsDarkMode] = useState(true);

  // Attributes state
  const [subcategory, setSubcategory] = useState('');
  const [quote, setQuote] = useState('');
  const [useCase, setUseCase] = useState('');
  const [benefits, setBenefits] = useState('');
  const [product, setProduct] = useState('');
  const [keyIngredients, setKeyIngredients] = useState('');
  const [relevanceStats, setRelevanceStats] = useState('');

  // Theme state
  const [gender, setGender] = useState('');
  const [environment, setEnvironment] = useState('');
  const [backgroundEffect, setBackgroundEffect] = useState('');
  const [action, setAction] = useState('');
  const [fontType, setFontType] = useState('');
  const [fontColor, setFontColor] = useState('');

  // Mock data
  const sellers = ['Seller A', 'Seller B', 'Seller C', 'Seller D'];
  const asins = ['ASIN001', 'ASIN002', 'ASIN003', 'ASIN004'];
  const dimensions = ['1000x1000', '1500x1500', '2000x2000', 'Custom'];
  const sizes = ['10 MB', '5 MB', '15 MB', '20 MB', 'Custom'];
  const dpiOptions = ['72 DPI', '150 DPI', '300 DPI', 'Custom'];
  const backendPrompt = 'Professional e-commerce product image with clean white background';

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const emailParam = params.get('email');
    const userEmail = location.state?.email || emailParam;
    setEmail(userEmail);

    // Pre-fill data from allocation page if available
    if (location.state?.seller) {
      setSeller(location.state.seller);
    }
    if (location.state?.asins && location.state.asins.length > 0) {
      setAsin(location.state.asins[0]); // Set first ASIN as default
    }
    if (location.state?.workType) {
      setWorkType(location.state.workType);
    }
  }, [location]);

  const handleImageUpload = (e) => {
    const files = Array.from(e.target.files);
    files.forEach(file => {
      const reader = new FileReader();
      reader.onload = (event) => {
        setUploadedImages(prev => [...prev, {
          id: Date.now() + Math.random(),
          src: event.target.result,
          name: file.name
        }]);
      };
      reader.readAsDataURL(file);
    });
  };

  const removeImage = (id) => {
    setUploadedImages(prev => prev.filter(img => img.id !== id));
  };

  const updateCustomPrompt = (index, value) => {
    const newPrompts = [...customPrompts];
    newPrompts[index] = value;
    setCustomPrompts(newPrompts);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDropOnCard = (cardIndex, e, type = 'input') => {
    e.preventDefault();
    e.stopPropagation();
    const imageId = e.dataTransfer.getData('imageId');
    if (imageId) {
      const image = uploadedImages.find(img => img.id === parseFloat(imageId));
      if (image) {
        if (type === 'input') {
          const newSelected = [...selectedInputImages];
          if (!newSelected[cardIndex].find(img => img.id === image.id)) {
            newSelected[cardIndex] = [...newSelected[cardIndex], image];
            setSelectedInputImages(newSelected);
          }
        } else if (type === 'inspirational') {
          const newInspirational = [...inspirationalImages];
          if (!newInspirational[cardIndex].find(img => img.id === image.id)) {
            newInspirational[cardIndex] = [...newInspirational[cardIndex], image];
            setInspirationalImages(newInspirational);
          }
        }
      }
    }
    setDragOverCard(null);
  };

  const handleDragStart = (e, imageId) => {
    e.dataTransfer.effectAllowed = 'copy';
    e.dataTransfer.setData('imageId', imageId.toString());
  };

  const removeSelectedImage = (cardIndex, imageId) => {
    const newSelected = [...selectedInputImages];
    newSelected[cardIndex] = newSelected[cardIndex].filter(img => img.id !== imageId);
    setSelectedInputImages(newSelected);
  };

  const removeInspirationalImage = (cardIndex, imageId) => {
    const newInspirational = [...inspirationalImages];
    newInspirational[cardIndex] = newInspirational[cardIndex].filter(img => img.id !== imageId);
    setInspirationalImages(newInspirational);
  };

  const updateInspirationalTags = (index, value) => {
    const newTags = [...inspirationalTags];
    newTags[index] = value;
    setInspirationalTags(newTags);
  };

  const handleGenerate = async (infographicIndex) => {
    // Set loading state
    const newGeneratingStates = [...generatingStates];
    newGeneratingStates[infographicIndex] = true;
    setGeneratingStates(newGeneratingStates);

    try {
      // Prepare image specs
      const imageSpecs = {
        dimensions: imageDimensions === 'Custom' ? customDimensions : imageDimensions,
        size: imageSize === 'Custom' ? customSize : imageSize,
        dpi: dpi === 'Custom' ? customDpi : dpi
      };

      // Prepare attributes based on infographic type
      const attributes = {
        seller: seller,
        asin: asin,
        product: product,
        subcategory: subcategory,
        quote: quote,
        useCase: useCase,
        benefits: benefits,
        keyIngredients: keyIngredients,
        relevanceStats: relevanceStats,
        font_color: fontColor  // Add font color to attributes
      };

      // Build comprehensive prompt from form fields
      const promptParts = [];
      
      if (product) promptParts.push(`Product: ${product}`);
      if (subcategory) promptParts.push(`Category: ${subcategory}`);
      if (environment) promptParts.push(`Setting: ${environment} environment`);
      if (action) promptParts.push(`Scene: ${action}`);
      if (backgroundEffect) promptParts.push(`Background: ${backgroundEffect}`);
      if (gender) promptParts.push(`Target: ${gender}`);
      
      // Add infographic-specific context
      switch (infographicIndex) {
        case 0:
          if (useCase) promptParts.push(`Focus: Single scene showing one use case in action`);
          break;
        case 1:
          if (keyIngredients) promptParts.push(`Focus: Single scene highlighting key ingredients`);
          break;
        case 2:
          if (relevanceStats) promptParts.push(`Focus: Single scene emphasizing statistics and relevance`);
          break;
        case 3:
          // Don't include quote text in prompt - it will be added as overlay
          promptParts.push(`Focus: Single marketing scene with promotional aesthetic`);
          break;
        case 4:
          if (benefits) promptParts.push(`Focus: Single scene for comparison and benefits`);
          break;
      }
      
      const prompt = promptParts.join('. ') + '. Create ONE professional lifestyle-focused product photograph in ONE single scene with clean composition. Do NOT create multiple scenes or collages.';

      // Prepare theme
      const themeDescription = [
        gender && `Gender: ${gender}`,
        environment && `Environment: ${environment}`,
      ].filter(Boolean).join(', ');

      // Parse inspirational tags (comma-separated string to array)
      const tagsArray = inspirationalTags[infographicIndex]
        .split(',')
        .map(tag => tag.trim())
        .filter(tag => tag.length > 0);

      // Convert selected images to File objects
      const convertImageToFile = async (imgData) => {
        const response = await fetch(imgData.src);
        const blob = await response.blob();
        return new File([blob], imgData.name || 'image.jpg', { type: blob.type });
      };

      const inputImageFiles = await Promise.all(
        selectedInputImages[infographicIndex].map(img => convertImageToFile(img))
      );

      const inspirationalImageFiles = await Promise.all(
        inspirationalImages[infographicIndex].map(img => convertImageToFile(img))
      );

      // Prepare overlay_type and overlay_data based on infographic type
      let overlayType = '';
      let overlayData = {};
      let overlayText = '';
      
      switch (infographicIndex) {
        case 0: // Use Cases
          overlayType = 'use_cases';  // Changed from 'use_case' to match backend
          overlayText = useCase;
          const useCaseLines = useCase.split('\n').filter(line => line.trim());
          overlayData = {
            heading: useCaseLines[0] || 'TOP BENEFITS',
            use_cases: useCaseLines.slice(1).filter(b => b.trim()),  // Changed from 'bullets' to 'use_cases'
            icons: ['sparkle', 'leaf', 'shield']  // Default icons
          };
          break;
          
        case 1: // Key Ingredients (Two-column layout)
          overlayType = 'key_ingredients';  // Changed from 'ingredients' to match backend
          overlayText = keyIngredients;
          
          // Parse ingredients - supports two formats:
          // Format 1 (Simple list - each line is an ingredient):
          // Natural extract
          // Organically made 100%
          // Aloe vera
          // Zinc, Vitamins
          //
          // Format 2 (Grouped with benefits):
          // INGREDIENT1
          // • benefit 1
          // • benefit 2
          // 
          // INGREDIENT2
          // • benefit 1
          // • benefit 2
          
          const ingredientLines = keyIngredients.split('\n').map(line => line.trim()).filter(line => line);
          
          // Check if ANY line starts with a bullet
          const hasBullets = ingredientLines.some(line => line.startsWith('•'));
          
          if (!hasBullets) {
            // SIMPLE LIST MODE - Each line is a separate ingredient
            // Convert all lines to a simple ingredient list
            overlayData = {
              ingredients: ingredientLines.map((line, idx) => ({
                name: line,
                benefits: [],  // No sub-benefits in simple mode
                icon: idx % 2 === 0 ? 'leaf' : 'star'  // Alternate icons
              }))
            };
          } else {
            // GROUPED MODE - Parse ingredient groups with benefits
            let leftTitle = '';
            let leftBullets = [];
            let rightTitle = '';
            let rightBullets = [];
            
            // Find blank line separator or midpoint
            let separatorIndex = -1;
            for (let i = 0; i < ingredientLines.length; i++) {
              // Look for transition: bullet → non-bullet (new ingredient title)
              if (i > 0 && 
                  ingredientLines[i - 1].startsWith('•') && 
                  !ingredientLines[i].startsWith('•')) {
                separatorIndex = i;
                break;
              }
            }
            
            if (separatorIndex === -1) {
              // No separator found, split at midpoint
              separatorIndex = Math.floor(ingredientLines.length / 2);
            }
            
            // Parse first ingredient
            if (ingredientLines.length > 0) {
              leftTitle = ingredientLines[0].replace(/^•\s*/, ''); // Remove bullet if present
              
              // Collect bullets for first ingredient
              for (let i = 1; i < separatorIndex; i++) {
                if (ingredientLines[i].startsWith('•')) {
                  leftBullets.push(ingredientLines[i].replace(/^•\s*/, ''));
                }
              }
            }
            
            // Parse second ingredient
            if (separatorIndex < ingredientLines.length) {
              rightTitle = ingredientLines[separatorIndex].replace(/^•\s*/, '');
              
              // Collect bullets for second ingredient
              for (let i = separatorIndex + 1; i < ingredientLines.length; i++) {
                if (ingredientLines[i].startsWith('•')) {
                  rightBullets.push(ingredientLines[i].replace(/^•\s*/, ''));
                }
              }
            }
            
            overlayData = {
              ingredients: [
                {
                  name: leftTitle,
                  benefits: leftBullets,
                  icon: 'leaf'  // Default icon
                },
                {
                  name: rightTitle,
                  benefits: rightBullets,
                  icon: 'sparkle'  // Default icon
                }
              ]
            };
          }
          break;
          
        case 2: // Statistics/Relevance
          overlayType = 'statistics';  // Changed from 'relevance' to match backend
          overlayText = relevanceStats;
          const statsLines = relevanceStats.split('\n').filter(line => line.trim());
          // Parse stats - expecting format like "95% - Customer Satisfaction"
          const stats = statsLines.map(line => {
            const match = line.match(/^(.+?)\s*[-–—]\s*(.+)$/);
            if (match) {
              return { value: match[1].trim(), label: match[2].trim() };
            }
            return { value: line.substring(0, 10).trim(), label: line.substring(10).trim() };
          }).filter(s => s.value && s.label);
          
          overlayData = {
            heading: 'PROVEN RESULTS',
            stats: stats.length > 0 ? stats : [
              { value: '95%', label: 'Customer Satisfaction' },
              { value: '1M+', label: 'Happy Customers' },
              { value: '4.8★', label: 'Average Rating' }
            ],
            layout: 'vertical'
          };
          break;
          
        case 3: // Marketing Quotes
          overlayType = 'marketing_quote';  // Changed from 'marketing' to match backend
          overlayText = quote;
          overlayData = {
            quote: quote,
            author: 'Verified Customer'  // Default author
          };
          break;
          
        case 4: // Comparison/Benefits
          overlayType = 'comparison';
          overlayText = benefits;
          const benefitLines = benefits.split('\n').filter(line => line.trim());
          overlayData = {
            heading: benefitLines[0] || 'WHY CHOOSE US',
            left_items: benefitLines.slice(1, Math.ceil(benefitLines.length / 2) + 1).filter(b => b.trim()),
            right_items: benefitLines.slice(Math.ceil(benefitLines.length / 2) + 1).filter(b => b.trim())
          };
          break;
      }

      // Call API
      const result = await generateInfographic({
        infographic_type: infographicIndex + 1, // API expects 1-5, not 0-4
        overlay_text: overlayText,
        overlay_type: overlayType,
        overlay_data: overlayData,
        prompt: prompt,
        image_specs: imageSpecs,
        attributes: attributes,
        theme: themeDescription,
        background_effect: backgroundEffect,
        action: action,
        font_type: fontType,
        inspirational_tags: tagsArray,
        input_images: inputImageFiles,
        inspirational_images: inspirationalImageFiles
      });

      if (result.success) {
        // Update preview with base64 image
        const newPreviews = [...generatedPreviews];
        newPreviews[infographicIndex] = `data:image/jpeg;base64,${result.image}`;
        setGeneratedPreviews(newPreviews);
      } else {
        alert(`Generation failed: ${result.error}`);
      }
    } catch (error) {
      console.error('Generation error:', error);
      alert(`Generation error: ${error.message}`);
    } finally {
      // Clear loading state
      const newGeneratingStates = [...generatingStates];
      newGeneratingStates[infographicIndex] = false;
      setGeneratingStates(newGeneratingStates);
    }
  };

  const handleTextareaResize = (e) => {
    e.target.style.height = 'auto';
    e.target.style.height = e.target.scrollHeight + 'px';
  };

  const goToImageOnlyMode = () => {
    navigate('/image-only', {
      state: {
        email,
        seller: location.state?.seller || seller,
        asins:  location.state?.asins  || [asin],
        workType: location.state?.workType || workType,
      }
    });
  };

  return (
    <div style={styles.mainContainer}>
      {/* Header */}
      <div style={styles.header}>
        <div style={styles.headerLeft}>
          <h1 style={styles.headerTitle}>Listro Imagen</h1>
          <p style={styles.tagline}>
            {workType ? `${workType.charAt(0).toUpperCase() + workType.slice(1).replace('-', ' ')} Generation` : 'AI-Powered Product Image Generation'}
          </p>
        </div>
        <div style={{
          ...styles.userSection,
          visibility: 'visible',
          opacity: 1
        }}>
          {email ? (
            <p style={{
              ...styles.userInfo,
              fontSize: '0.9rem'
            }}>
              Logged in as <span style={{
                ...styles.emailText,
                fontWeight: '700'
              }}>{email}</span>
            </p>
          ) : (
            <p style={{
              ...styles.userInfo,
              fontSize: '0.9rem'
            }}>Not logged in</p>
          )}
          {/* ── Only Image Mode Toggle ── */}
          <button
            onClick={goToImageOnlyMode}
            style={{
              background: 'linear-gradient(90deg, #ff6b35, #ff9500)',
              color: '#fff',
              border: 'none',
              padding: '8px 16px',
              borderRadius: '20px',
              cursor: 'pointer',
              fontSize: '0.82rem',
              fontWeight: '700',
              letterSpacing: '0.4px',
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              boxShadow: '0 0 16px rgba(255,107,53,0.4)',
              transition: 'all 0.2s ease',
            }}
            onMouseOver={e => { e.currentTarget.style.boxShadow = '0 0 28px rgba(255,107,53,0.7)'; e.currentTarget.style.transform = 'scale(1.04)'; }}
            onMouseOut={e  => { e.currentTarget.style.boxShadow = '0 0 16px rgba(255,107,53,0.4)'; e.currentTarget.style.transform = 'scale(1)'; }}
            title="Switch to Image-Only mode (no text overlay)"
          >
            📷 Only Image
          </button>

          <button 
            onClick={() => setIsDarkMode(!isDarkMode)}
            style={styles.themeToggle}
            onMouseOver={(e) => {
              e.target.style.transform = 'scale(1.1)';
              e.target.style.boxShadow = '0 0 25px rgba(0, 255, 200, 0.7)';
            }}
            onMouseOut={(e) => {
              e.target.style.transform = 'scale(1)';
              e.target.style.boxShadow = '0 0 15px rgba(0, 255, 200, 0.4)';
            }}
            title={isDarkMode ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
          >
            {isDarkMode ? '☀️' : '🌙'}
          </button>
        </div>
      </div>

      <div style={styles.contentWrapper}>
        <div style={styles.mainContent}>
          {/* Left Sidebar */}
          <div style={styles.leftSidebar}>
            {/* Seller Selection */}
            <div style={styles.sidebarSection}>
              <h3 style={styles.sidebarTitle}>Selection</h3>
              <div style={styles.specGroup}>
                <label style={styles.specLabel}>Seller</label>
                {location.state?.seller ? (
                  <div style={styles.disabledField}>{seller}</div>
                ) : (
                  <select 
                    value={seller} 
                    onChange={(e) => setSeller(e.target.value)}
                    style={styles.specDropdown}
                  >
                    <option value="">Select Seller</option>
                    {sellers.map(s => <option key={s} value={s}>{s}</option>)}
                  </select>
                )}
              </div>

              <div style={styles.specGroup}>
                <label style={styles.specLabel}>ASIN</label>
                <select 
                  value={asin} 
                  onChange={(e) => setAsin(e.target.value)}
                  style={styles.specDropdown}
                >
                  <option value="">Select ASIN</option>
                  {(location.state?.asins || asins).map(a => <option key={a} value={a}>{a}</option>)}
                </select>
              </div>
            </div>

            {/* Image Specs */}
            <div style={styles.sidebarSection}>
              <h3 style={styles.sidebarTitle}>Image Specs</h3>

            <div style={styles.specGroup}>
              <label style={styles.specLabel}>Dimensions</label>
              <select 
                value={imageDimensions} 
                onChange={(e) => setImageDimensions(e.target.value)}
                style={styles.specDropdown}
              >
                <option value="">Select</option>
                {dimensions.map(d => <option key={d} value={d}>{d}</option>)}
              </select>
              {imageDimensions === 'Custom' && (
                <input 
                  type="text" 
                  placeholder="e.g., 1200x1200" 
                  value={customDimensions}
                  onChange={(e) => setCustomDimensions(e.target.value)}
                  style={styles.customInput}
                />
              )}
            </div>

            <div style={styles.specGroup}>
              <label style={styles.specLabel}>Max Size (KB)</label>
              <select 
                value={imageSize} 
                onChange={(e) => setImageSize(e.target.value)}
                style={styles.specDropdown}
              >
                <option value="">Select</option>
                {sizes.map(s => <option key={s} value={s}>{s}</option>)}
              </select>
              {imageSize === 'Custom' && (
                <input 
                  type="text" 
                  placeholder="e.g., 300 KB" 
                  value={customSize}
                  onChange={(e) => setCustomSize(e.target.value)}
                  style={styles.customInput}
                />
              )}
            </div>

            <div style={styles.specGroup}>
              <label style={styles.specLabel}>DPI</label>
              <select 
                value={dpi} 
                onChange={(e) => setDpi(e.target.value)}
                style={styles.specDropdown}
              >
                <option value="">Select</option>
                {dpiOptions.map(d => <option key={d} value={d}>{d}</option>)}
              </select>
              {dpi === 'Custom' && (
                <input 
                  type="text" 
                  placeholder="e.g., 600 DPI" 
                  value={customDpi}
                  onChange={(e) => setCustomDpi(e.target.value)}
                  style={styles.customInput}
                />
              )}
            </div>
            </div>
          </div>

          {/* Center Content */}
          <div style={styles.centerContent}>
            {/* Attributes Section */}
            <div style={styles.section}>
              <div 
                style={styles.sectionHeader}
                onClick={() => setAttributesExpanded(!attributesExpanded)}
              >
                <h3 style={styles.sectionTitle}>Attributes</h3>
                <span style={styles.expandIcon}>{attributesExpanded ? '▼' : '▶'}</span>
              </div>
              {attributesExpanded && (
              <div style={styles.attributesGrid}>
                <div style={styles.attributeField}>
                  <label style={styles.attributeLabel}>Subcategory</label>
                  <textarea
                    value={subcategory}
                    onChange={(e) => {
                      setSubcategory(e.target.value);
                      handleTextareaResize(e);
                    }}
                    onInput={handleTextareaResize}
                    placeholder="e.g., Kitchen Tools"
                    style={styles.attributeInput}
                    rows="1"
                  />
                </div>
                <div style={styles.attributeField}>
                  <label style={styles.attributeLabel}>Product</label>
                  <textarea
                    value={product}
                    onChange={(e) => {
                      setProduct(e.target.value);
                      handleTextareaResize(e);
                    }}
                    onInput={handleTextareaResize}
                    placeholder="e.g., Face Wash, T-Shirt, Rice"
                    style={styles.attributeInput}
                    rows="1"
                  />
                </div>
                <div style={styles.attributeField}>
                  <label style={styles.attributeLabel}>Quote</label>
                  <textarea
                    value={quote}
                    onChange={(e) => {
                      setQuote(e.target.value);
                      handleTextareaResize(e);
                    }}
                    onInput={handleTextareaResize}
                    placeholder="Enter product quote"
                    style={styles.attributeInput}
                    rows="1"
                  />
                </div>
                <div style={styles.attributeField}>
                  <label style={styles.attributeLabel}>Use Case</label>
                  <textarea
                    value={useCase}
                    onChange={(e) => {
                      setUseCase(e.target.value);
                      handleTextareaResize(e);
                    }}
                    onInput={handleTextareaResize}
                    placeholder="e.g., Daily cooking"
                    style={styles.attributeInput}
                    rows="1"
                  />
                </div>
                <div style={styles.attributeField}>
                  <label style={styles.attributeLabel}>Benefits</label>
                  <textarea
                    value={benefits}
                    onChange={(e) => {
                      setBenefits(e.target.value);
                      handleTextareaResize(e);
                    }}
                    onInput={handleTextareaResize}
                    placeholder="Key benefits"
                    style={styles.attributeInput}
                    rows="1"
                  />
                </div>
                <div style={styles.attributeField}>
                  <label style={styles.attributeLabel}>Key Ingredients/USP</label>
                  <textarea
                    value={keyIngredients}
                    onChange={(e) => {
                      setKeyIngredients(e.target.value);
                      handleTextareaResize(e);
                    }}
                    onInput={handleTextareaResize}
                    placeholder="e.g., Natural extracts, Unique features"
                    style={styles.attributeInput}
                    rows="1"
                  />
                </div>
                <div style={styles.attributeField}>
                  <label style={styles.attributeLabel}>Relevance/Statistics</label>
                  <textarea
                    value={relevanceStats}
                    onChange={(e) => {
                      setRelevanceStats(e.target.value);
                      handleTextareaResize(e);
                    }}
                    onInput={handleTextareaResize}
                    placeholder="e.g., 95% customer satisfaction, Trending product"
                    style={styles.attributeInput}
                    rows="1"
                  />
                </div>
              </div>
              )}
            </div>

            {/* Theme Section */}
            <div style={styles.section}>
              <div 
                style={styles.sectionHeader}
                onClick={() => setThemeExpanded(!themeExpanded)}
              >
                <h3 style={styles.sectionTitle}>Theme</h3>
                <span style={styles.expandIcon}>{themeExpanded ? '▼' : '▶'}</span>
              </div>
              {themeExpanded && (
              <div style={styles.themeGrid}>
                <div style={styles.themeField}>
                  <label style={styles.themeLabel}>Gender</label>
                  <select
                    value={gender}
                    onChange={(e) => setGender(e.target.value)}
                    style={styles.themeSelect}
                  >
                    <option value="">Select Gender</option>
                    <option value="male">Male</option>
                    <option value="female">Female</option>
                    <option value="kids">Kids</option>
                    <option value="family">Family</option>
                    <option value="none">None</option>
                  </select>
                </div>
                <div style={styles.themeField}>
                  <label style={styles.themeLabel}>Environment</label>
                  <select
                    value={environment}
                    onChange={(e) => setEnvironment(e.target.value)}
                    style={styles.themeSelect}
                  >
                    <option value="">Select Environment</option>
                    <option value="professional-office">Professional Office</option>
                    <option value="modern-workspace">Modern Workspace</option>
                    <option value="studio-setup">Studio Setup</option>
                    <option value="minimalist-interior">Minimalist Interior</option>
                    <option value="home-kitchen">Home Kitchen</option>
                    <option value="living-room">Living Room</option>
                    <option value="bedroom">Bedroom</option>
                    <option value="bathroom-vanity">Bathroom / Vanity</option>
                    <option value="outdoor-park">Outdoor – Park</option>
                    <option value="outdoor-garden">Outdoor – Garden</option>
                    <option value="outdoor-street">Outdoor – Street</option>
                    <option value="urban-lifestyle">Urban Lifestyle</option>
                    <option value="city-rooftop">City Rooftop</option>
                    <option value="cafe-coffee-shop">Café / Coffee Shop</option>
                    <option value="nature-forest">Nature – Forest</option>
                    <option value="nature-beach">Nature – Beach</option>
                    <option value="product-showcase-table">Product Showcase Table</option>
                    <option value="retail-shelf">Retail Shelf</option>
                    <option value="supermarket-display">Supermarket Display</option>
                    <option value="minimal-clean-background">Minimal Clean Background</option>
                    <option value="gradient-background">Gradient Background</option>
                  </select>
                </div>
                <div style={styles.themeField}>
                  <label style={styles.themeLabel}>Background Effect</label>
                  <select
                    value={backgroundEffect}
                    onChange={(e) => setBackgroundEffect(e.target.value)}
                    style={styles.themeSelect}
                  >
                    <option value="">Select Background Effect</option>
                    <option value="solid-color-background">Solid Color Background</option>
                    <option value="soft-light">Soft Light</option>
                    <option value="sunlight-glow">Sunlight Glow</option>
                    <option value="moonlight">Moonlight</option>
                    <option value="sparkle-particles">Sparkle Particles</option>
                    <option value="smoky-mist">Smoky Mist</option>
                    <option value="foggy-haze">Foggy Haze</option>
                    <option value="gradient-flow">Gradient Flow</option>
                    <option value="vaporwave-neon">Vaporwave Neon</option>
                    <option value="bokeh-blur">Bokeh Blur</option>
                    <option value="shadow-play">Shadow Play</option>
                    <option value="holographic-effect">Holographic Effect</option>
                    <option value="glassmorphism">Glassmorphism</option>
                    <option value="minimal-clean">Minimal Clean</option>
                  </select>
                </div>
                <div style={styles.themeField}>
                  <label style={styles.themeLabel}>Action</label>
                  <select
                    value={action}
                    onChange={(e) => setAction(e.target.value)}
                    style={styles.themeSelect}
                  >
                    <option value="">Select Action</option>
                    <option value="holding">Holding</option>
                    <option value="using-product">Using Product</option>
                    <option value="showcasing">Showcasing</option>
                    <option value="unboxing">Unboxing</option>
                    <option value="cooking">Cooking</option>
                    <option value="chopping">Chopping</option>
                    <option value="serving">Serving</option>
                    <option value="cleaning">Cleaning</option>
                    <option value="organizing">Organizing</option>
                    <option value="applying-makeup">Applying Makeup</option>
                    <option value="recording">Recording</option>
                    <option value="gaming">Gaming</option>
                    <option value="typing">Typing</option>
                    <option value="lifting">Lifting</option>
                    <option value="yoga-pose">Yoga Pose</option>
                  </select>
                </div>
                <div style={styles.themeField}>
                  <label style={styles.themeLabel}>Font Type</label>
                  <select
                    value={fontType}
                    onChange={(e) => setFontType(e.target.value)}
                    style={styles.themeSelect}
                  >
                    <option value="">Select Font</option>
                    <option value="Montserrat">Montserrat</option>
                    <option value="Arial">Arial</option>
                    <option value="Times New Roman">Times New Roman</option>
                    <option value="Helvetica">Helvetica</option>
                  </select>
                </div>
                <div style={styles.themeField}>
                  <label style={styles.themeLabel}>Font Color</label>
                  <input
                    type="color"
                    value={fontColor}
                    onChange={(e) => setFontColor(e.target.value)}
                    style={styles.colorPicker}
                  />
                  <input
                    type="text"
                    value={fontColor}
                    onChange={(e) => setFontColor(e.target.value)}
                    placeholder="#000000"
                    style={styles.colorInput}
                  />
                </div>
              </div>
              )}
            </div>

            {/* Upload Section */}
            <div style={styles.section}>
              <h3 style={styles.sectionTitle}>Upload Images</h3>
              <label style={styles.uploadBox}>
                <input 
                  type="file" 
                  multiple 
                  accept="image/*"
                  onChange={handleImageUpload}
                  style={{ display: 'none' }}
                />
                <div style={styles.uploadContent}>
                  <div style={styles.uploadIcon}>📤</div>
                  <p style={styles.uploadText}>Drag & drop or click to upload</p>
                  <p style={styles.uploadSubtext}>Min 1 image (Main Product Image)</p>
                </div>
              </label>

              {/* Uploaded Images Preview */}
              {uploadedImages.length > 0 && (
                <div style={styles.uploadedImagesContainer}>
                  <p style={styles.uploadedImagesTitle}>Uploaded Images ({uploadedImages.length})</p>
                  <div style={styles.imageGrid}>
                    {uploadedImages.map(img => (
                      <div
                        key={img.id}
                        style={styles.imageCard}
                        draggable
                        onDragStart={(e) => handleDragStart(e, img.id)}
                        onClick={() => setPreviewImage(img)}
                      >
                        <img src={img.src} alt={img.name} style={styles.previewImage} />
                        <button 
                          onClick={(e) => {
                            e.stopPropagation();
                            removeImage(img.id);
                          }}
                          style={styles.removeButton}
                        >
                          ×
                        </button>
                      </div>
                    ))}
                  </div>
                  <p style={styles.dragHint}>💡 Drag images to Generated Image sections below to set as input</p>
                </div>
              )}
            </div>

            {/* Generated Images Section */}
            <div style={styles.section}>
              <h3 style={styles.sectionTitle}>Generated Variations (5 Images)</h3>
              <div style={styles.generatedContainer}>
                {[
                  { id: 0, name: 'Infographic-1: Use Cases/Benefits' },
                  { id: 1, name: 'Infographic-2: Key Ingredients/USP' },
                  { id: 2, name: 'Infographic-3: Relevance/Statistics/Product in Action' },
                  { id: 3, name: 'Infographic-4: Marketing Quotes' },
                  { id: 4, name: 'Infographic-5: Comparison' }
                ].map((infographic) => (
                  <div key={infographic.id} style={styles.infographicRow}>
                    <h4 style={styles.infographicTitle}>{infographic.name}</h4>
                    <div style={styles.infographicContent}>
                      
                      {/* Input Images Drop Zone */}
                      <div style={styles.columnSection}>
                        <label style={styles.columnLabel}>Input Images</label>
                        <div
                          style={{
                            ...styles.dropZone,
                            backgroundColor: dragOverCard === `input-${infographic.id}` ? 'rgba(14, 165, 233, 0.15)' : 'rgba(14, 165, 233, 0.05)'
                          }}
                          onDragOver={(e) => {
                            handleDragOver(e);
                            setDragOverCard(`input-${infographic.id}`);
                          }}
                          onDragLeave={() => setDragOverCard(null)}
                          onDrop={(e) => handleDropOnCard(infographic.id, e, 'input')}
                        >
                          {selectedInputImages[infographic.id].length > 0 ? (
                            <div style={styles.selectedInputGrid}>
                              {selectedInputImages[infographic.id].map(img => (
                                <div key={img.id} style={styles.selectedInputCard}>
                                  <img
                                    src={img.src}
                                    alt={img.name}
                                    style={styles.selectedInputImage}
                                    onClick={() => setPreviewImage(img)}
                                  />
                                  <button
                                    onClick={() => removeSelectedImage(infographic.id, img.id)}
                                    style={styles.removeSelectedButton}
                                  >
                                    ✕
                                  </button>
                                </div>
                              ))}
                            </div>
                          ) : (
                            <div style={styles.dropZoneContent}>
                              <div style={styles.dropIcon}>📥</div>
                              <p style={styles.dropText}>Drag input images</p>
                            </div>
                          )}
                        </div>
                      </div>

                      {/* Inspirational Images Drop Zone */}
                      <div style={styles.columnSection}>
                        <label style={styles.columnLabel}>Inspirational Images</label>
                        <div
                          style={{
                            ...styles.dropZone,
                            backgroundColor: dragOverCard === `inspirational-${infographic.id}` ? 'rgba(14, 165, 233, 0.15)' : 'rgba(14, 165, 233, 0.05)'
                          }}
                          onDragOver={(e) => {
                            handleDragOver(e);
                            setDragOverCard(`inspirational-${infographic.id}`);
                          }}
                          onDragLeave={() => setDragOverCard(null)}
                          onDrop={(e) => handleDropOnCard(infographic.id, e, 'inspirational')}
                        >
                          {inspirationalImages[infographic.id].length > 0 ? (
                            <div style={styles.selectedInputGrid}>
                              {inspirationalImages[infographic.id].map(img => (
                                <div key={img.id} style={styles.selectedInputCard}>
                                  <img
                                    src={img.src}
                                    alt={img.name}
                                    style={styles.selectedInputImage}
                                    onClick={() => setPreviewImage(img)}
                                  />
                                  <button
                                    onClick={() => removeInspirationalImage(infographic.id, img.id)}
                                    style={styles.removeSelectedButton}
                                  >
                                    ✕
                                  </button>
                                </div>
                              ))}
                            </div>
                          ) : (
                            <div style={styles.dropZoneContent}>
                              <div style={styles.dropIcon}>💡</div>
                              <p style={styles.dropText}>Drag inspiration</p>
                            </div>
                          )}
                        </div>
                      </div>

                      {/* Inspirational Tags */}
                      <div style={styles.columnSectionMedium}>
                        <label style={styles.columnLabel}>Inspirational Tags</label>
                        <textarea
                          value={inspirationalTags[infographic.id]}
                          onChange={(e) => {
                            updateInspirationalTags(infographic.id, e.target.value);
                            handleTextareaResize(e);
                          }}
                          onInput={handleTextareaResize}
                          placeholder="Add tags, keywords, or inspiration..."
                          style={styles.inspirationalTagsTextarea}
                          rows="1"
                        />
                      </div>

                      {/* Generate Button */}
                      <div style={styles.columnSectionButton}>
                        <div style={{height: 'calc(0.7rem + 6px)', marginBottom: '6px'}}></div>
                        <div style={{marginTop: '15px'}}>
                          <button
                            style={{
                              ...styles.generateButtonLarge,
                              opacity: generatingStates[infographic.id] ? 0.6 : 1,
                              cursor: generatingStates[infographic.id] ? 'not-allowed' : 'pointer'
                            }}
                            onClick={() => handleGenerate(infographic.id)}
                            disabled={generatingStates[infographic.id]}
                            onMouseOver={(e) => !generatingStates[infographic.id] && (e.target.style.boxShadow = '0 8px 40px var(--glow)')}
                            onMouseOut={(e) => !generatingStates[infographic.id] && (e.target.style.boxShadow = '0 6px 30px var(--glow)')}
                          >
                            {generatingStates[infographic.id] ? '⏳ Generating...' : '✨ Generate'}
                          </button>
                        </div>
                      </div>

                      {/* Generated Preview - Only show if image is generated */}
                      {generatedPreviews[infographic.id] && (
                        <div style={styles.columnSectionLarge}>
                          <label style={styles.columnLabel}>Preview</label>
                          <div style={styles.previewBoxLarge}>
                            <img
                              src={generatedPreviews[infographic.id]}
                              alt="Generated"
                              style={styles.previewBoxImage}
                              onClick={() => setPreviewImage({ src: generatedPreviews[infographic.id], name: `${infographic.name}` })}
                            />
                          </div>
                        </div>
                      )}

                      {/* Approve Button - Only show if image is generated */}
                      {generatedPreviews[infographic.id] && (
                        <div style={styles.columnSection}>
                          <label style={styles.columnLabel}>&nbsp;</label>
                          <button
                            style={styles.approveButtonLarge}
                            onMouseOver={(e) => e.target.style.boxShadow = '0 8px 40px rgba(16, 185, 129, 0.6)'}
                            onMouseOut={(e) => e.target.style.boxShadow = '0 6px 30px rgba(16, 185, 129, 0.4)'}
                          >
                            ✓ Approve
                          </button>
                        </div>
                      )}

                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Download Approved Button */}
            <div style={styles.downloadSection}>
              <button
                style={styles.downloadApprovedButton}
                onMouseOver={(e) => e.target.style.transform = 'translateY(-2px)'}
                onMouseOut={(e) => e.target.style.transform = 'translateY(0)'}
              >
                📥 Download Approved Images
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Image Preview Modal */}
      {previewImage && (
        <div style={styles.modalOverlay} onClick={() => setPreviewImage(null)}>
          <div style={styles.modalContent} onClick={(e) => e.stopPropagation()}>
            <button
              style={styles.closeButton}
              onClick={() => setPreviewImage(null)}
            >
              ✕
            </button>
            <img src={previewImage.src} alt={previewImage.name} style={styles.previewImageFull} />
            <p style={styles.previewImageName}>{previewImage.name}</p>
          </div>
        </div>
      )}

      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
        :root {
          ${isDarkMode ? `
          --bg-primary: #0a0a0f;
          --bg-secondary: #151520;
          --bg-tertiary: #1e1e2e;
          --accent-primary: #00d9ff;
          --accent-secondary: #7c3aed;
          --accent-tertiary: #a78bfa;
          --text-primary: #ffffff;
          --text-secondary: #b4b4c8;
          --text-muted: #6b7280;
          --success: #10b981;
          --warning: #f59e0b;
          --error: #ef4444;
          --border: rgba(255, 255, 255, 0.1);
          --glow: rgba(0, 217, 255, 0.3);
          --section-bg: rgba(255, 255, 255, 0.03);
          --section-shadow: rgba(0, 0, 0, 0.3);
          --section-header-bg: rgba(0, 217, 255, 0.05);
          --section-header-border: rgba(0, 217, 255, 0.1);
          ` : `
          --bg-primary: #ffffff;
          --bg-secondary: #fafbfc;
          --bg-tertiary: #f5f7fa;
          --accent-primary: #0ea5e9;
          --accent-secondary: #8b5cf6;
          --accent-tertiary: #a78bfa;
          --text-primary: #0f172a;
          --text-secondary: #1e293b;
          --text-muted: #334155;
          --success: #10b981;
          --warning: #f59e0b;
          --error: #ef4444;
          --border: rgba(15, 23, 42, 0.12);
          --glow: rgba(14, 165, 233, 0.15);
          --section-bg: rgba(255, 255, 255, 0.6);
          --section-shadow: rgba(0, 0, 0, 0.06);
          --section-header-bg: rgba(14, 165, 233, 0.06);
          --section-header-border: rgba(14, 165, 233, 0.15);
          `}
        }
        
        * {
          margin: 0;
          padding: 0;
          box-sizing: border-box;
        }

        ::-webkit-scrollbar {
          width: 6px;
        }

        ::-webkit-scrollbar-track {
          background: ${isDarkMode ? 'rgba(0, 0, 0, 0.2)' : 'rgba(0, 0, 0, 0.05)'};
        }

        ::-webkit-scrollbar-thumb {
          background: ${isDarkMode ? 'rgba(0, 255, 200, 0.3)' : 'rgba(14, 165, 233, 0.3)'};
          border-radius: 3px;
        }

        ::-webkit-scrollbar-thumb:hover {
          background: ${isDarkMode ? 'rgba(0, 255, 200, 0.5)' : 'rgba(14, 165, 233, 0.5)'};
        }

        select {
          color-scheme: ${isDarkMode ? 'dark' : 'light'};
        }

        select option {
          background: var(--bg-tertiary);
          color: var(--text-primary);
          padding: 8px;
        }

        select option:hover {
          background: var(--accent-primary);
          color: var(--bg-primary);
        }

        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(10px); }
          to { opacity: 1; transform: translateY(0); }
        }

        @keyframes slideInLeft {
          from { opacity: 0; transform: translateX(-20px); }
          to { opacity: 1; transform: translateX(0); }
        }
      `}</style>
    </div>
  );
}

const styles = {
  mainContainer: {
    width: '100vw',
    height: '100vh',
    background: 'linear-gradient(135deg, var(--bg-primary) 0%, var(--bg-secondary) 100%)',
    color: 'var(--text-primary)',
    fontFamily: '"Inter", sans-serif',
    display: 'flex',
    flexDirection: 'column',
    overflow: 'hidden'
  },
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    background: 'rgba(255, 255, 255, 0.03)',
    backdropFilter: 'blur(20px)',
    padding: '16px 40px',
    borderBottom: '1px solid var(--border)',
    boxShadow: '0 4px 24px rgba(0, 0, 0, 0.3)',
    height: 'auto',
    minHeight: '70px'
  },
  headerLeft: {
    display: 'flex',
    flexDirection: 'column',
    gap: '4px'
  },
  headerTitle: {
    fontSize: '1.8rem',
    fontWeight: '700',
    background: 'linear-gradient(135deg, var(--accent-primary), var(--accent-secondary))',
    WebkitBackgroundClip: 'text',
    WebkitTextFillColor: 'transparent',
    margin: 0,
    letterSpacing: '-0.5px'
  },
  tagline: {
    fontSize: '0.7rem',
    color: 'var(--text-muted)',
    margin: 0,
    fontWeight: '400',
    letterSpacing: '0.5px'
  },
  userSection: {
    display: 'flex',
    alignItems: 'center',
    gap: '16px'
  },
  themeToggle: {
    background: 'linear-gradient(135deg, rgba(0, 255, 200, 0.3) 0%, rgba(0, 180, 255, 0.3) 100%)',
    border: '2px solid rgba(0, 255, 200, 0.6)',
    borderRadius: '50%',
    width: '44px',
    height: '44px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    cursor: 'pointer',
    fontSize: '1.4rem',
    marginLeft: '16px',
    transition: 'all 0.3s ease',
    boxShadow: '0 0 15px rgba(0, 255, 200, 0.4)'
  },
  userInfo: {
    fontSize: '0.85rem',
    color: 'var(--text-muted)',
    margin: 0
  },
  emailText: {
    color: 'var(--accent-primary)',
    fontWeight: '600'
  },
  contentWrapper: {
    display: 'flex',
    flexDirection: 'column',
    gap: '14px',
    padding: '16px 40px',
    flex: 1,
    overflow: 'hidden',
    animation: 'fadeIn 0.6s ease-out'
  },

  dropdown: {
    background: 'var(--bg-tertiary)',
    border: '1px solid var(--border)',
    color: 'var(--text-primary)',
    padding: '7px 10px',
    borderRadius: '5px',
    fontSize: '0.8rem',
    fontFamily: '"Inter", sans-serif',
    cursor: 'pointer',
    transition: 'all 0.2s ease',
    outline: 'none'
  },
  mainContent: {
    display: 'flex',
    gap: '14px',
    flex: 1,
    minHeight: 0,
    overflow: 'hidden'
  },
  leftSidebar: {
    width: '240px',
    background: 'rgba(255, 255, 255, 0.03)',
    backdropFilter: 'blur(10px)',
    border: '1px solid var(--border)',
    borderRadius: '12px',
    padding: '16px',
    overflowY: 'auto',
    boxShadow: '0 4px 24px rgba(0, 0, 0, 0.2)'
  },
  sidebarSection: {
    marginBottom: '24px',
    paddingBottom: '20px',
    borderBottom: '1px solid var(--border)'
  },
  sidebarTitle: {
    fontSize: '1rem',
    fontWeight: '700',
    color: 'var(--accent-primary)',
    marginBottom: '16px',
    marginTop: 0,
    letterSpacing: '0.5px',
    textTransform: 'uppercase'
  },
  specGroup: {
    marginBottom: '14px',
    display: 'flex',
    flexDirection: 'column',
    gap: '5px'
  },
  specLabel: {
    fontSize: '0.7rem',
    fontWeight: '600',
    color: 'var(--text-muted)',
    textTransform: 'uppercase',
    letterSpacing: '0.5px'
  },
  specDropdown: {
    background: 'var(--bg-tertiary)',
    border: '1px solid var(--border)',
    color: 'var(--text-primary)',
    padding: '5px 8px',
    borderRadius: '4px',
    fontSize: '0.75rem',
    fontFamily: '"Inter", sans-serif',
    cursor: 'pointer',
    transition: 'all 0.2s ease',
    outline: 'none'
  },
  disabledField: {
    background: 'var(--bg-tertiary)',
    border: '1px solid var(--border)',
    color: 'var(--accent-primary)',
    padding: '5px 8px',
    borderRadius: '4px',
    fontSize: '0.75rem',
    fontFamily: '"Inter", sans-serif',
    fontWeight: '600',
    display: 'flex',
    alignItems: 'center',
    minHeight: '30px'
  },
  customInput: {
    background: 'rgba(0, 0, 0, 0.4)',
    border: '1px solid rgba(0, 255, 200, 0.2)',
    color: '#e0e0e0',
    padding: '5px 8px',
    borderRadius: '4px',
    fontSize: '0.75rem',
    fontFamily: '"Inter", sans-serif',
    marginTop: '4px',
    outline: 'none'
  },
  centerContent: {
    flex: 1,
    display: 'flex',
    flexDirection: 'column',
    gap: '14px',
    overflowY: 'auto',
    overflowX: 'hidden',
    paddingRight: '6px',
    maxHeight: '100%'
  },
  section: {
    background: 'var(--section-bg)',
    backdropFilter: 'blur(10px)',
    border: '1px solid var(--border)',
    borderRadius: '12px',
    padding: '16px',
    boxShadow: '0 4px 24px var(--section-shadow)',
    transition: 'all 0.3s ease',
    position: 'relative'
  },
  sectionHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    cursor: 'pointer',
    userSelect: 'none',
    padding: '8px 12px',
    marginBottom: '10px',
    background: 'var(--section-header-bg)',
    borderRadius: '8px',
    border: '1px solid var(--section-header-border)',
    transition: 'all 0.2s ease'
  },
  sectionTitle: {
    fontSize: '1rem',
    fontWeight: '700',
    color: 'var(--accent-primary)',
    margin: 0,
    letterSpacing: '0.5px',
    textTransform: 'uppercase'
  },
  expandIcon: {
    fontSize: '1.1rem',
    color: 'var(--accent-primary)',
    transition: 'transform 0.3s ease',
    fontWeight: 'bold'
  },
  uploadBox: {
    display: 'block',
    cursor: 'pointer'
  },
  uploadContent: {
    background: 'rgba(14, 165, 233, 0.04)',
    border: '1px dashed var(--accent-primary)',
    borderRadius: '6px',
    padding: '18px 12px',
    textAlign: 'center',
    transition: 'all 0.2s ease',
    opacity: 0.7
  },
  uploadIcon: {
    fontSize: '1.8rem',
    marginBottom: '6px'
  },
  uploadText: {
    fontSize: '0.8rem',
    fontWeight: '500',
    color: '#e0e0e0',
    margin: '0 0 3px 0'
  },
  uploadSubtext: {
    fontSize: '0.7rem',
    color: '#666',
    margin: 0
  },
  uploadedImagesContainer: {
    marginTop: '10px'
  },
  imageGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(70px, 1fr))',
    gap: '8px'
  },
  imageCard: {
    position: 'relative',
    background: 'rgba(14, 165, 233, 0.05)',
    border: '1px solid var(--border)',
    borderRadius: '5px',
    overflow: 'hidden',
    transition: 'all 0.2s ease'
  },
  previewImage: {
    width: '100%',
    height: '70px',
    objectFit: 'cover'
  },
  removeButton: {
    position: 'absolute',
    top: '1px',
    right: '1px',
    background: 'rgba(255, 50, 50, 0.8)',
    color: '#fff',
    border: 'none',
    borderRadius: '50%',
    width: '18px',
    height: '18px',
    cursor: 'pointer',
    fontSize: '0.8rem',
    transition: 'all 0.2s ease',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center'
  },
  promptGroup: {
    display: 'flex',
    flexDirection: 'column',
    gap: '5px'
  },
  promptLabel: {
    fontSize: '0.7rem',
    fontWeight: '600',
    color: 'var(--text-muted)',
    textTransform: 'uppercase',
    letterSpacing: '0.5px'
  },
  promptInputDisabled: {
    background: 'var(--bg-tertiary)',
    border: '1px solid var(--border)',
    color: 'var(--text-secondary)',
    padding: '6px 10px',
    borderRadius: '5px',
    fontSize: '0.75rem',
    fontFamily: '"Inter", sans-serif',
    cursor: 'not-allowed',
    opacity: 0.6
  },
  generatedGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
    gap: '10px',
    marginBottom: '10px'
  },
  generatedContainer: {
    display: 'flex',
    flexDirection: 'column',
    gap: '20px'
  },
  infographicRow: {
    background: 'rgba(255, 255, 255, 0.02)',
    border: '1px solid var(--border)',
    borderRadius: '12px',
    padding: '16px',
    transition: 'all 0.3s ease'
  },
  infographicTitle: {
    fontSize: '0.95rem',
    fontWeight: '700',
    color: 'var(--accent-primary)',
    marginBottom: '12px',
    marginTop: 0,
    letterSpacing: '0.3px'
  },
  infographicContent: {
    display: 'flex',
    gap: '12px',
    alignItems: 'flex-start',
    flexWrap: 'nowrap',
    overflowX: 'auto',
    paddingBottom: '8px'
  },
  columnSection: {
    display: 'flex',
    flexDirection: 'column',
    minWidth: '150px',
    flex: '1'
  },
  columnSectionMedium: {
    display: 'flex',
    flexDirection: 'column',
    minWidth: '220px',
    flex: '1.3'
  },
  columnSectionButton: {
    display: 'flex',
    flexDirection: 'column',
    minWidth: '160px',
    flex: '0.9',
    justifyContent: 'center',
    alignItems: 'center'
  },
  columnSectionLarge: {
    display: 'flex',
    flexDirection: 'column',
    minWidth: '250px',
    flex: '1.5'
  },
  columnLabel: {
    fontSize: '0.7rem',
    fontWeight: '600',
    color: 'var(--text-muted)',
    marginBottom: '6px',
    textTransform: 'uppercase',
    letterSpacing: '0.5px'
  },
  inspirationalTagsTextarea: {
    background: 'var(--bg-tertiary)',
    border: '1px solid var(--border)',
    color: 'var(--text-primary)',
    padding: '10px 12px',
    borderRadius: '8px',
    fontSize: '0.8rem',
    fontFamily: '"Inter", sans-serif',
    resize: 'none',
    outline: 'none',
    minHeight: '100px',
    overflow: 'hidden',
    transition: 'height 0.2s ease',
    lineHeight: '1.5'
  },
  generateButton: {
    background: 'linear-gradient(90deg, #00ffc8 0%, #00b4ff 100%)',
    color: '#000',
    border: 'none',
    padding: '10px 28px',
    fontSize: '0.9rem',
    fontWeight: '600',
    borderRadius: '6px',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    boxShadow: '0 0 20px rgba(0, 255, 200, 0.5)',
    width: '100%',
    letterSpacing: '0.5px'
  },
  generateButtonLarge: {
    background: 'linear-gradient(135deg, var(--accent-primary), var(--accent-secondary))',
    color: '#ffffff',
    border: 'none',
    padding: '0',
    fontSize: '0.65rem',
    fontWeight: '700',
    borderRadius: '6px',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    boxShadow: '0 3px 15px var(--glow)',
    letterSpacing: '0.5px',
    textTransform: 'uppercase',
    height: '42px',
    minHeight: '42px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    gap: '5px',
    width: '140px',
    maxWidth: '140px'
  },
  approveButton: {
    background: 'linear-gradient(135deg, var(--success), #059669)',
    color: 'var(--text-primary)',
    border: 'none',
    padding: '12px 20px',
    fontSize: '0.85rem',
    fontWeight: '700',
    borderRadius: '8px',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    boxShadow: '0 4px 20px rgba(16, 185, 129, 0.3)',
    letterSpacing: '0.5px',
    textTransform: 'uppercase',
    height: '100px',
    minHeight: '100px',
    opacity: 1
  },
  approveButtonLarge: {
    background: 'linear-gradient(135deg, var(--success), #059669)',
    color: '#ffffff',
    border: 'none',
    padding: '0',
    fontSize: '0.8rem',
    fontWeight: '700',
    borderRadius: '8px',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    boxShadow: '0 4px 20px rgba(16, 185, 129, 0.3)',
    letterSpacing: '0.6px',
    textTransform: 'uppercase',
    height: '50px',
    minHeight: '50px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    gap: '6px',
    width: '100%'
  },
  previewBox: {
    background: 'rgba(0, 0, 0, 0.3)',
    border: '1px solid var(--border)',
    borderRadius: '8px',
    minHeight: '100px',
    maxHeight: '150px',
    height: '100px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    overflow: 'hidden',
    cursor: 'pointer',
    transition: 'all 0.3s ease'
  },
  previewBoxLarge: {
    background: 'rgba(0, 0, 0, 0.3)',
    border: '2px solid var(--accent-primary)',
    borderRadius: '12px',
    minHeight: '200px',
    height: '200px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    overflow: 'hidden',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    boxShadow: '0 4px 24px rgba(0, 217, 255, 0.2)'
  },
  downloadSection: {
    marginTop: '24px',
    padding: '20px',
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center'
  },
  previewBoxLarge: {
    background: 'rgba(0, 0, 0, 0.3)',
    border: '2px solid var(--accent-primary)',
    borderRadius: '12px',
    minHeight: '200px',
    height: '200px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    overflow: 'hidden',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    boxShadow: '0 4px 24px rgba(0, 217, 255, 0.2)'
  },
  downloadSection: {
    marginTop: '24px',
    padding: '20px',
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center'
  },
  downloadApprovedButton: {
    background: 'linear-gradient(135deg, var(--accent-primary), var(--accent-secondary))',
    color: '#ffffff',
    border: 'none',
    padding: '16px 48px',
    fontSize: '1rem',
    fontWeight: '700',
    borderRadius: '10px',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    boxShadow: '0 6px 30px var(--glow)',
    letterSpacing: '0.8px',
    textTransform: 'uppercase',
    display: 'flex',
    alignItems: 'center',
    gap: '10px'
  },
  previewBoxImage: {
    width: '100%',
    height: '100%',
    objectFit: 'cover'
  },
  previewPlaceholder: {
    textAlign: 'center',
    padding: '20px'
  },
  generatedCard: {
    background: 'rgba(255, 255, 255, 0.03)',
    backdropFilter: 'blur(10px)',
    border: '1px solid var(--border)',
    borderRadius: '12px',
    overflow: 'hidden',
    transition: 'all 0.3s ease',
    boxShadow: '0 4px 16px rgba(0, 0, 0, 0.2)',
    position: 'relative'
  },
  promptSection: {
    padding: '6px 10px',
    borderTop: '1px solid rgba(0, 255, 200, 0.1)'
  },
  cardPromptLabel: {
    fontSize: '0.6rem',
    fontWeight: '600',
    color: '#666',
    textTransform: 'uppercase',
    display: 'block',
    marginBottom: '3px'
  },
  cardPromptTextarea: {
    width: '100%',
    background: 'rgba(0, 0, 0, 0.4)',
    border: '1px solid rgba(0, 255, 200, 0.1)',
    color: '#e0e0e0',
    padding: '4px 6px',
    borderRadius: '3px',
    fontSize: '0.65rem',
    fontFamily: '"Inter", sans-serif',
    resize: 'vertical',
    outline: 'none'
  },
  generateButton: {
    background: 'linear-gradient(90deg, #00ffc8 0%, #00b4ff 100%)',
    color: '#000',
    border: 'none',
    padding: '10px 28px',
    fontSize: '0.9rem',
    fontWeight: '600',
    borderRadius: '6px',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    boxShadow: '0 0 20px rgba(0, 255, 200, 0.5)',
    width: '100%',
    letterSpacing: '0.5px'
  },
  placeholderIcon: {
    fontSize: '1.8rem',
    marginBottom: '6px'
  },
  placeholderText: {
    color: '#666',
    margin: 0,
    fontSize: '0.75rem'
  },
  uploadedImagesTitle: {
    fontSize: '0.8rem',
    fontWeight: '600',
    color: '#00ffc8',
    marginBottom: '10px',
    marginTop: 0
  },
  dragHint: {
    fontSize: '0.7rem',
    color: '#666',
    marginTop: '10px',
    marginBottom: 0,
    textAlign: 'center',
    fontStyle: 'italic'
  },
  dropZone: {
    border: '2px dashed var(--accent-primary)',
    borderRadius: '6px',
    padding: '12px',
    minHeight: '100px',
    maxHeight: '150px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    transition: 'all 0.2s ease',
    overflow: 'auto',
    opacity: 0.8
  },
  dropZoneContent: {
    textAlign: 'center'
  },
  dropIcon: {
    fontSize: '1.4rem',
    marginBottom: '4px'
  },
  dropText: {
    margin: 0,
    fontSize: '0.7rem',
    color: 'var(--text-secondary)'
  },
  selectedInputGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(45px, 1fr))',
    gap: '6px'
  },
  selectedInputCard: {
    position: 'relative',
    background: 'rgba(14, 165, 233, 0.08)',
    border: '1px solid var(--accent-primary)',
    borderRadius: '4px',
    overflow: 'hidden',
    cursor: 'pointer',
    opacity: 0.85
  },
  selectedInputImage: {
    width: '100%',
    height: '45px',
    objectFit: 'cover'
  },
  removeSelectedButton: {
    position: 'absolute',
    top: '-2px',
    right: '-2px',
    background: 'rgba(255, 50, 50, 0.9)',
    color: '#fff',
    border: 'none',
    borderRadius: '50%',
    width: '16px',
    height: '16px',
    cursor: 'pointer',
    fontSize: '0.7rem',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center'
  },
  modalOverlay: {
    position: 'fixed',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    background: 'rgba(0, 0, 0, 0.8)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    zIndex: 1000
  },
  modalContent: {
    position: 'relative',
    background: 'rgba(10, 8, 20, 0.95)',
    border: '1px solid rgba(0, 255, 200, 0.3)',
    borderRadius: '10px',
    padding: '20px',
    maxWidth: '80vw',
    maxHeight: '80vh',
    overflow: 'auto'
  },
  closeButton: {
    position: 'absolute',
    top: '10px',
    right: '10px',
    background: 'rgba(255, 50, 50, 0.8)',
    color: '#fff',
    border: 'none',
    borderRadius: '50%',
    width: '28px',
    height: '28px',
    cursor: 'pointer',
    fontSize: '1.2rem',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center'
  },
  previewImageFull: {
    width: '100%',
    maxHeight: '70vh',
    objectFit: 'contain',
    borderRadius: '6px'
  },
  previewImageName: {
    marginTop: '12px',
    fontSize: '0.8rem',
    color: '#00ffc8',
    textAlign: 'center',
    wordBreak: 'break-word'
  },
  attributesGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
    gap: '12px'
  },
  attributeField: {
    display: 'flex',
    flexDirection: 'column',
    gap: '5px'
  },
  attributeLabel: {
    fontSize: '0.7rem',
    fontWeight: '600',
    color: 'var(--accent-primary)',
    textTransform: 'uppercase',
    letterSpacing: '0.5px'
  },
  attributeInput: {
    background: 'var(--bg-tertiary)',
    border: '1px solid var(--border)',
    color: 'var(--text-primary)',
    padding: '8px 12px',
    borderRadius: '6px',
    fontSize: '0.85rem',
    fontFamily: '"Inter", sans-serif',
    outline: 'none',
    resize: 'none',
    overflow: 'hidden',
    minHeight: '38px',
    transition: 'height 0.2s ease'
  },
  themeGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
    gap: '12px'
  },
  themeField: {
    display: 'flex',
    flexDirection: 'column',
    gap: '5px'
  },
  themeLabel: {
    fontSize: '0.7rem',
    fontWeight: '600',
    color: '#00b4ff',
    textTransform: 'uppercase',
    letterSpacing: '0.5px'
  },
  themeInput: {
    background: 'rgba(0, 0, 0, 0.4)',
    border: '1px solid rgba(0, 180, 255, 0.2)',
    color: '#e0e0e0',
    padding: '7px 10px',
    borderRadius: '5px',
    fontSize: '0.8rem',
    fontFamily: '"Inter", sans-serif',
    outline: 'none',
    transition: 'all 0.2s ease'
  },
  themeSelect: {
    background: 'var(--bg-tertiary)',
    border: '1px solid var(--border)',
    color: 'var(--text-primary)',
    padding: '7px 10px',
    borderRadius: '5px',
    fontSize: '0.8rem',
    fontFamily: '"Inter", sans-serif',
    cursor: 'pointer',
    outline: 'none',
    transition: 'all 0.2s ease'
  },
  colorPicker: {
    width: '50px',
    height: '35px',
    border: '1px solid rgba(0, 180, 255, 0.2)',
    borderRadius: '5px',
    cursor: 'pointer',
    background: 'transparent'
  },
  colorInput: {
    background: 'var(--bg-tertiary)',
    border: '1px solid var(--border)',
    color: 'var(--text-primary)',
    padding: '5px 8px',
    borderRadius: '5px',
    fontSize: '0.75rem',
    fontFamily: '"Inter", sans-serif',
    outline: 'none',
    marginTop: '4px',
    width: 'calc(100% - 60px)'
  }
};

export default MainPageInfographics;
