import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { getSellers, getSellerListings, getClaimsData, claimListing, releaseClaim } from '../api/listingsApi';

function SellerAllocationPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const email = location.state?.email || new URLSearchParams(window.location.search).get('email');

  const [selectedSeller, setSelectedSeller] = useState('');
  const [selectedAsins, setSelectedAsins] = useState([]);
  const [selectedWorkType, setSelectedWorkType] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [sortConfig, setSortConfig] = useState({ key: null, direction: 'asc' });
  const [isDarkMode, setIsDarkMode] = useState(false);
  const [showSortMenu, setShowSortMenu] = useState(false);
  
  // State for live data
  const [sellers, setSellers] = useState([]);
  const [fullListingData, setFullListingData] = useState([]);
  const [claimsData, setClaimsData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Fetch sellers on component mount
  useEffect(() => {
    fetchSellers();
    fetchClaimsData();
  }, []);

  // Fetch sellers list
  const fetchSellers = async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await getSellers();
      if (result.success) {
        setSellers(result.sellers);
      } else {
        setError(result.error || 'Failed to fetch sellers');
      }
    } catch (err) {
      setError('Failed to fetch sellers');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Fetch claims data
  const fetchClaimsData = async () => {
    try {
      const result = await getClaimsData();
      if (result.success) {
        setClaimsData(result.claims);
      }
    } catch (err) {
      console.error('Failed to fetch claims:', err);
    }
  };

  // Fetch listings when seller changes
  const fetchListingsForSeller = async (storeName) => {
    setLoading(true);
    setError(null);
    try {
      const result = await getSellerListings(storeName);
      if (result.success) {
        setFullListingData(result.listings);
      } else {
        setError(result.error || 'Failed to fetch listings');
        setFullListingData([]);
      }
    } catch (err) {
      setError('Failed to fetch listings');
      setFullListingData([]);
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Work types configuration
  const workTypes = [
    { id: 'infographics', name: 'Infographics', icon: '📊', description: 'Create product infographics' },
    { id: 'a-plus', name: 'A++', icon: '⭐', description: 'A+ Content creation' },
    { id: 'brand-store', name: 'Brand Store', icon: '🏪', description: 'Brand store images' },
    { id: 'a-plus-special', name: 'A++ Special', icon: '🎯', description: 'Special A++ content' }
  ];

  // Sort options
  const sortOptions = [
    { key: 'storeName', label: 'Store Name' },
    { key: 'asin1', label: 'ASIN' },
    { key: 'listingId', label: 'Listing ID' },
    { key: 'status', label: 'Status' },
    { key: 'claimedStatus', label: 'Claimed By' },
    { key: 'lastClaim', label: 'Last Claim (IST)' }
  ];

  // Handler: Sort
  const handleSort = (key) => {
    let direction = 'asc';
    if (sortConfig.key === key && sortConfig.direction === 'asc') {
      direction = 'desc';
    }
    setSortConfig({ key, direction });
    setShowSortMenu(false);
  };

  // Create claims lookup map from array
  const claimsDataByAsin = claimsData.reduce((acc, claim) => {
    acc[claim.asin] = {
      claimedStatus: claim.claimedStatus,
      claimedBy: claim.claimedBy,
      lastClaim: claim.lastClaim,
      startTime: claim.startTime,
      endTime: claim.endTime
    };
    return acc;
  }, {});

  // Filter and sort data
  const getFilteredAndSortedData = () => {
    let filtered = fullListingData;

    // Apply search filter
    if (searchQuery) {
      filtered = filtered.filter(item => 
        item.storeName.toLowerCase().includes(searchQuery.toLowerCase()) ||
        item.asin1.toLowerCase().includes(searchQuery.toLowerCase()) ||
        item.listingId.toLowerCase().includes(searchQuery.toLowerCase()) ||
        item.itemName.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (claimsDataByAsin[item.asin1]?.claimedBy || '').toLowerCase().includes(searchQuery.toLowerCase())
      );
    }

    // Apply sorting
    if (sortConfig.key) {
      filtered = [...filtered].sort((a, b) => {
        let aValue = a[sortConfig.key];
        let bValue = b[sortConfig.key];

        // Handle claim data sorting
        if (sortConfig.key === 'claimedStatus') {
          aValue = claimsDataByAsin[a.asin1]?.claimedStatus || 'Unclaimed';
          bValue = claimsDataByAsin[b.asin1]?.claimedStatus || 'Unclaimed';
        } else if (sortConfig.key === 'lastClaim') {
          aValue = claimsDataByAsin[a.asin1]?.lastClaim || '-';
          bValue = claimsDataByAsin[b.asin1]?.lastClaim || '-';
        }

        if (aValue < bValue) {
          return sortConfig.direction === 'asc' ? -1 : 1;
        }
        if (aValue > bValue) {
          return sortConfig.direction === 'asc' ? 1 : -1;
        }
        return 0;
      });
    }

    return filtered;
  };

  // Handler: Download CSV
  const handleDownloadData = () => {
    if (!selectedSeller || fullListingData.length === 0) return;
    
    // Create CSV content
    const headers = ['Seller ID', 'Store Name', 'Listing ID', 'Item Name', 'Item Description', 'Seller SKU', 
                     'Price', 'Quantity', 'Open Date', 'Image URL', 'Category', 'Subcategory', 
                     'ASIN1', 'ASIN2', 'ASIN3', 'Status', 'Listing Link'];
    
    const csvContent = [
      headers.join(','),
      ...fullListingData.map(row => [
        row.sellerId,
        `"${row.storeName}"`,
        row.listingId,
        `"${row.itemName}"`,
        `"${row.itemDescription}"`,
        row.sellerSku,
        row.price,
        row.quantity,
        row.openDate,
        row.imageUrl,
        row.category,
        row.subcategory,
        row.asin1,
        row.asin2,
        row.asin3,
        row.status,
        row.listingLink
      ].join(','))
    ].join('\n');

    // Create and download file
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    link.setAttribute('href', url);
    link.setAttribute('download', `${selectedSeller}_Full_Data_${new Date().toISOString().split('T')[0]}.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  // Handler: Seller change
  const handleSellerChange = (e) => {
    const sellerName = e.target.value;
    setSelectedSeller(sellerName);
    setSelectedAsins([]);
    setSearchQuery('');
    setSortConfig({ key: null, direction: 'asc' });
    
    if (sellerName) {
      fetchListingsForSeller(sellerName);
    } else {
      setFullListingData([]);
    }
  };

  // Handler: Toggle ASIN selection
  const handleAsinToggle = (asin) => {
    if (selectedAsins.includes(asin)) {
      setSelectedAsins(selectedAsins.filter(a => a !== asin));
    } else {
      setSelectedAsins([...selectedAsins, asin]);
    }
  };

  // Handler: Proceed to main page
  const handleProceed = () => {
    if (!selectedSeller || selectedAsins.length === 0 || !selectedWorkType) {
      alert('Please select seller, at least one ASIN, and work type');
      return;
    }

    navigate('/mainpage', {
      state: {
        email,
        seller: selectedSeller,
        asins: selectedAsins,
        workType: selectedWorkType
      }
    });
  };

  return (
    <div style={{
      ...styles.container,
      background: isDarkMode 
        ? 'linear-gradient(135deg, #0f0a1a 0%, #1a0f2e 100%)'
        : 'linear-gradient(135deg, #ffffff 0%, #fafbfc 100%)',
      color: isDarkMode ? '#e0e0e0' : '#0f172a'
    }}>
      {/* Header */}
      <div style={{
        ...styles.header,
        background: isDarkMode ? 'rgba(10, 8, 20, 0.95)' : 'rgba(255, 255, 255, 0.95)',
        borderBottom: isDarkMode ? '2px solid rgba(0, 255, 200, 0.2)' : '2px solid rgba(14, 165, 233, 0.15)',
        boxShadow: isDarkMode ? '0 4px 20px rgba(0, 0, 0, 0.5)' : '0 2px 8px rgba(0, 0, 0, 0.06)'
      }}>
        <div style={styles.headerLeft}>
          <h1 style={styles.headerTitle}>Listro Imagen</h1>
          <p style={{
            ...styles.tagline,
            color: isDarkMode ? '#888' : '#334155'
          }}>Seller & ASIN Allocation</p>
        </div>
        <div style={{
        quantity: 75,
        openDate: '2024-01-20',
        imageUrl: 'https://example.com/image2.jpg',
        category: 'Home & Kitchen',
        subcategory: 'Kitchen Tools',
        asin1: 'B0FBP4YFXJ',
        asin2: '',
        asin3: '',
        status: 'Active',
        listingLink: 'https://amazon.in/dp/B0FBP4YFXJ'
      },
      { 
        sellerId: 'SEL001', 
        storeName: 'CARETRY BEAUTY', 
        listingId: '0514FOCM4JE', 
        itemName: 'CARETRY BEAUTY Silicone Baking Mat Roti mat Silicone mat for Kitchen Chapati matAtta Kneader',
        itemDescription: 'Non-stick silicone mat for baking and kneading dough',
        sellerSku: 'SKU-CB-003',
        price: '₹349',
        quantity: 100,
        openDate: '2024-01-22',
        imageUrl: 'https://example.com/image3.jpg',
        category: 'Home & Kitchen',
        subcategory: 'Baking Accessories',
        asin1: 'B0FBNZNYGW',
        asin2: '',
        asin3: '',
        status: 'Active',
        listingLink: 'https://amazon.in/dp/B0FBNZNYGW'
      },
      { 
        sellerId: 'SEL001', 
        storeName: 'CARETRY BEAUTY', 
        listingId: '0623F43FNQN', 
        itemName: 'CARETRY BEAUTY Solid Perfume Set | Floral Gorgeous Garden and Vanilla Gourmand Bliss',
        itemDescription: 'Luxurious solid perfume set with floral and vanilla fragrances',
        sellerSku: 'SKU-CB-004',
        price: '₹599',
        quantity: 30,
        openDate: '2024-02-01',
        imageUrl: 'https://example.com/image4.jpg',
        category: 'Beauty',
        subcategory: 'Fragrances',
        asin1: 'B0FF537YB1',
        asin2: '',
        asin3: '',
        status: 'Active',
        listingLink: 'https://amazon.in/dp/B0FF537YB1'
      },
      { 
        sellerId: 'SEL001', 
        storeName: 'CARETRY BEAUTY', 
        listingId: '0513FKRGCD', 
        itemName: 'CARETRY BEAUTY 360° Rotatable Adjustable Triangle Cleaning Mop with Stainless Steel Long Handle',
        itemDescription: 'Adjustable cleaning mop with 360-degree rotation and stainless steel handle',
        sellerSku: 'SKU-CB-005',
        price: '₹799',
        quantity: 45,
        openDate: '2024-01-18',
        imageUrl: 'https://example.com/image5.jpg',
        category: 'Home & Kitchen',
        subcategory: 'Cleaning Tools',
        asin1: 'B0FBJFM2DK',
        asin2: '',
        asin3: '',
        status: 'Active',
        listingLink: 'https://amazon.in/dp/B0FBJFM2DK'
      },
      { 
        sellerId: 'SEL001', 
        storeName: 'CARETRY BEAUTY', 
        listingId: '0623F4824P9', 
        itemName: 'CARETRY BEAUTY Floral Gorgeous Garden Solid Perfume | Floral Alcohol Free Solid Perfume',
        itemDescription: 'Alcohol-free floral solid perfume with long-lasting fragrance',
        sellerSku: 'SKU-CB-006',
        price: '₹399',
        quantity: 60,
        openDate: '2024-02-05',
        imageUrl: 'https://example.com/image6.jpg',
        category: 'Beauty',
        subcategory: 'Fragrances',
        asin1: 'B0FF525RH3',
        asin2: '',
        asin3: '',
        status: 'Active',
        listingLink: 'https://amazon.in/dp/B0FF525RH3'
      },
      { 
        sellerId: 'SEL001', 
        storeName: 'CARETRY BEAUTY', 
        listingId: '0623F4ATA5', 
        itemName: 'CARETRY BEAUTY Solid Perfume | Floral Garden and Rose Bloom | Alcohol-Free Balm Fragrance',
        itemDescription: 'Rose and floral garden perfume balm, alcohol-free formula',
        sellerSku: 'SKU-CB-007',
        price: '₹449',
        quantity: 55,
        openDate: '2024-02-08',
        imageUrl: 'https://example.com/image7.jpg',
        category: 'Beauty',
        subcategory: 'Fragrances',
        asin1: 'B0FF56MWW7',
        asin2: '',
        asin3: '',
        status: 'Active',
        listingLink: 'https://amazon.in/dp/B0FF56MWW7'
      },
      { 
        sellerId: 'SEL001', 
        storeName: 'CARETRY BEAUTY', 
        listingId: '0514FOCB90Z', 
        itemName: 'CARETRY BEAUTY 2 in 1 Olive Oil Sprayer and Dispenser Bottle for Kitchen, Glass Bottle with Pump',
        itemDescription: 'Glass oil sprayer and dispenser with pump mechanism',
        sellerSku: 'SKU-CB-008',
        price: '₹549',
        quantity: 65,
        openDate: '2024-01-25',
        imageUrl: 'https://example.com/image8.jpg',
        category: 'Home & Kitchen',
        subcategory: 'Kitchen Tools',
        asin1: 'B0FBP2DWCL',
        asin2: '',
        asin3: '',
        status: 'Active',
        listingLink: 'https://amazon.in/dp/B0FBP2DWCL'
      }
    ],
    'AOYA PRINTS': [
      { 
        sellerId: 'SEL002', 
        storeName: 'AOYA PRINTS', 
        listingId: 'LIST001', 
        itemName: 'AOYA PRINTS Premium Canvas Wall Art',
        itemDescription: 'High-quality canvas prints for home decoration',
        sellerSku: 'SKU-AP-001',
        price: '₹1299',
        quantity: 25,
        openDate: '2024-01-10',
        imageUrl: 'https://example.com/image9.jpg',
        category: 'Home Decor',
        subcategory: 'Wall Art',
        asin1: 'ASIN001',
        asin2: '',
        asin3: '',
        status: 'Active',
        listingLink: 'https://amazon.in/dp/ASIN001'
      },
      { 
        sellerId: 'SEL002', 
        storeName: 'AOYA PRINTS', 
        listingId: 'LIST002', 
        itemName: 'AOYA PRINTS Modern Abstract Art Print',
        itemDescription: 'Contemporary abstract art for modern homes',
        sellerSku: 'SKU-AP-002',
        price: '₹999',
        quantity: 40,
        openDate: '2024-01-12',
        imageUrl: 'https://example.com/image10.jpg',
        category: 'Home Decor',
        subcategory: 'Wall Art',
        asin1: 'ASIN002',
        asin2: '',
        asin3: '',
        status: 'Active',
        listingLink: 'https://amazon.in/dp/ASIN002'
      }
    ],
    'Chrys Naturals Pvt Ltd': [
      { 
        sellerId: 'SEL003', 
        storeName: 'Chrys Naturals Pvt Ltd', 
        listingId: 'LIST003', 
        itemName: 'Chrys Naturals Organic Face Serum',
        itemDescription: 'Natural and organic face serum for glowing skin',
        sellerSku: 'SKU-CN-001',
        price: '₹749',
        quantity: 80,
        openDate: '2024-01-08',
        imageUrl: 'https://example.com/image11.jpg',
        category: 'Beauty',
        subcategory: 'Skin Care',
        asin1: 'ASIN003',
        asin2: '',
        asin3: '',
        status: 'Active',
        listingLink: 'https://amazon.in/dp/ASIN003'
      }
    ],
    'A-R are-provider': [
      { 
        sellerId: 'SEL004', 
        storeName: 'A-R are-provider', 
        listingId: 'LIST004', 
        itemName: 'A-R Professional Tool Kit',
        itemDescription: 'Complete professional tool kit for home and office',
        sellerSku: 'SKU-AR-001',
        price: '₹1599',
        quantity: 20,
        openDate: '2024-01-05',
        imageUrl: 'https://example.com/image12.jpg',
        category: 'Tools',
        subcategory: 'Tool Kits',
        asin1: 'ASIN004',
        asin2: '',
        asin3: '',
        status: 'Active',
        listingLink: 'https://amazon.in/dp/ASIN004'
      }
    ]
  };

  const workTypes = [
    { id: 'infographics', name: 'Infographics', icon: '📊', description: 'Create product infographics' },
    { id: 'a-plus', name: 'A++', icon: '⭐', description: 'A+ Content creation' },
    { id: 'brand-store', name: 'Brand Store', icon: '🏪', description: 'Brand store images' },
    { id: 'a-plus-special', name: 'A++ Special', icon: '🎯', description: 'Special A++ content' }
  ];

  const handleSort = (key) => {
    let direction = 'asc';
    if (sortConfig.key === key && sortConfig.direction === 'asc') {
      direction = 'desc';
    }
    setSortConfig({ key, direction });
    setShowSortMenu(false);
  };

  const sortOptions = [
    { key: 'storeName', label: 'Store Name' },
    { key: 'asin1', label: 'ASIN' },
    { key: 'listingId', label: 'Listing ID' },
    { key: 'status', label: 'Status' },
    { key: 'claimedStatus', label: 'Claimed By' },
    { key: 'lastClaim', label: 'Last Claim (IST)' }
  ];

  const getFilteredAndSortedData = () => {
    let filtered = currentFullData;

    // Apply search filter
    if (searchQuery) {
      filtered = filtered.filter(item => 
        item.storeName.toLowerCase().includes(searchQuery.toLowerCase()) ||
        item.asin1.toLowerCase().includes(searchQuery.toLowerCase()) ||
        item.listingId.toLowerCase().includes(searchQuery.toLowerCase()) ||
        item.itemName.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (claimsDataByAsin[item.asin1]?.claimedBy || '').toLowerCase().includes(searchQuery.toLowerCase())
      );
    }

    // Apply sorting
    if (sortConfig.key) {
      filtered.sort((a, b) => {
        let aValue = a[sortConfig.key];
        let bValue = b[sortConfig.key];

        // Handle claim data sorting
        if (sortConfig.key === 'claimedStatus') {
          aValue = claimsDataByAsin[a.asin1]?.claimedStatus || 'Unclaimed';
          bValue = claimsDataByAsin[b.asin1]?.claimedStatus || 'Unclaimed';
        } else if (sortConfig.key === 'lastClaim') {
          aValue = claimsDataByAsin[a.asin1]?.lastClaim || '-';
          bValue = claimsDataByAsin[b.asin1]?.lastClaim || '-';
        }

        if (aValue < bValue) {
          return sortConfig.direction === 'asc' ? -1 : 1;
        }
        if (aValue > bValue) {
          return sortConfig.direction === 'asc' ? 1 : -1;
        }
        return 0;
      });
    }

    return filtered;
  };

  const handleDownloadData = () => {
    if (!selectedSeller) return;

    const fullData = fullListingDataBySellerName[selectedSeller] || [];
    
    // Create CSV content
    const headers = ['Seller ID', 'Store Name', 'Listing ID', 'Item Name', 'Item Description', 'Seller SKU', 
                     'Price', 'Quantity', 'Open Date', 'Image URL', 'Category', 'Subcategory', 
                     'ASIN1', 'ASIN2', 'ASIN3', 'Status', 'Listing Link'];
    
    const csvContent = [
      headers.join(','),
      ...fullData.map(row => [
        row.sellerId,
        `"${row.storeName}"`,
        row.listingId,
        `"${row.itemName}"`,
        `"${row.itemDescription}"`,
        row.sellerSku,
        row.price,
        row.quantity,
        row.openDate,
        row.imageUrl,
        row.category,
        row.subcategory,
        row.asin1,
        row.asin2,
        row.asin3,
        row.status,
        row.listingLink
      ].join(','))
    ].join('\n');

    // Create and download file
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    link.setAttribute('href', url);
    link.setAttribute('download', `${selectedSeller}_Full_Data_${new Date().toISOString().split('T')[0]}.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const handleNewListing = () => {
    alert('New Listing functionality - to be implemented');
  };

  const handleSellerChange = (e) => {
    setSelectedSeller(e.target.value);
    setSelectedAsins([]);
    // Don't auto-scroll - let user scroll naturally to see new content
  };

  const handleAsinToggle = (asin) => {
    if (selectedAsins.includes(asin)) {
      setSelectedAsins(selectedAsins.filter(a => a !== asin));
    } else {
      setSelectedAsins([...selectedAsins, asin]);
    }
  };

  const handleProceed = () => {
    if (!selectedSeller || selectedAsins.length === 0 || !selectedWorkType) {
      alert('Please select seller, at least one ASIN, and work type');
      return;
    }

    navigate('/mainpage', {
      state: {
        email,
        seller: selectedSeller,
        asins: selectedAsins,
        workType: selectedWorkType
      }
    });
  };

  return (
    <div style={{
      ...styles.container,
      background: isDarkMode 
        ? 'linear-gradient(135deg, #0f0a1a 0%, #1a0f2e 100%)'
        : 'linear-gradient(135deg, #ffffff 0%, #fafbfc 100%)',
      color: isDarkMode ? '#e0e0e0' : '#0f172a'
    }}>
      {/* Header */}
      <div style={{
        ...styles.header,
        background: isDarkMode ? 'rgba(10, 8, 20, 0.95)' : 'rgba(255, 255, 255, 0.95)',
        borderBottom: isDarkMode ? '2px solid rgba(0, 255, 200, 0.2)' : '2px solid rgba(14, 165, 233, 0.15)',
        boxShadow: isDarkMode ? '0 4px 20px rgba(0, 0, 0, 0.5)' : '0 2px 8px rgba(0, 0, 0, 0.06)'
      }}>
        <div style={styles.headerLeft}>
          <h1 style={styles.headerTitle}>Listro Imagen</h1>
          <p style={{
            ...styles.tagline,
            color: isDarkMode ? '#888' : '#334155'
          }}>Seller & ASIN Allocation</p>
        </div>
        <div style={{
          ...styles.userSection,
          visibility: 'visible',
          opacity: 1
        }}>
          {email ? (
            <p style={{
              ...styles.userInfo,
              color: isDarkMode ? '#ddd' : '#334155',
              fontSize: '0.9rem'
            }}>
              Logged in as <span style={{
                ...styles.emailText,
                color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                fontWeight: '700'
              }}>{email}</span>
            </p>
          ) : (
            <p style={{
              ...styles.userInfo,
              color: isDarkMode ? '#ddd' : '#334155',
              fontSize: '0.9rem'
            }}>Not logged in</p>
          )}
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

      <div style={styles.content}>
        {/* Loading Indicator */}
        {loading && (
          <div style={{
            textAlign: 'center',
            padding: '40px',
            fontSize: '1.2rem',
            color: isDarkMode ? '#00ffc8' : '#0ea5e9'
          }}>
            ⏳ Loading data...
          </div>
        )}

        {/* Error Message */}
        {error && (
          <div style={{
            background: isDarkMode ? 'rgba(255, 0, 0, 0.1)' : 'rgba(239, 68, 68, 0.1)',
            border: isDarkMode ? '1px solid rgba(255, 0, 0, 0.3)' : '1px solid rgba(239, 68, 68, 0.3)',
            borderRadius: '8px',
            padding: '16px',
            marginBottom: '24px',
            color: isDarkMode ? '#ff6b6b' : '#dc2626'
          }}>
            ⚠️ {error}
          </div>
        )}

        {/* Step 1: Select Seller */}
        <div style={{
          ...styles.section,
          background: isDarkMode ? 'rgba(10, 8, 20, 0.5)' : 'rgba(255, 255, 255, 0.6)',
          border: isDarkMode ? '1px solid rgba(0, 255, 200, 0.15)' : '1px solid rgba(15, 23, 42, 0.12)',
          boxShadow: isDarkMode ? '0 4px 15px rgba(0, 0, 0, 0.3)' : '0 2px 8px rgba(0, 0, 0, 0.06)'
        }}>
          <h2 style={{
            ...styles.sectionTitle,
            color: isDarkMode ? '#00ffc8' : '#0ea5e9',
            borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.15)'
          }}>Step 1: Select Your Seller</h2>
          <select
            value={selectedSeller}
            onChange={handleSellerChange}
            style={{
              ...styles.dropdown,
              background: isDarkMode ? 'rgba(0, 0, 0, 0.5)' : 'rgba(255, 255, 255, 0.9)',
              borderColor: isDarkMode ? 'rgba(0, 255, 200, 0.3)' : 'rgba(14, 165, 233, 0.3)',
              color: isDarkMode ? '#e0e0e0' : '#0f172a'
            }}
          >
            <option value="">Select your allocated seller...</option>
            {sellers.map(seller => (
              <option key={seller.id} value={seller.name}>
                {seller.name} ({seller.totalAsins} ASINs)
              </option>
            ))}
          </select>
        </div>

        {/* Step 2: Select ASINs */}
        {selectedSeller && (
          <>
            {/* Full Listing Data Table */}
            <div style={{
              ...styles.section,
              background: isDarkMode ? 'rgba(10, 8, 20, 0.5)' : 'rgba(255, 255, 255, 0.6)',
              border: isDarkMode ? '1px solid rgba(0, 255, 200, 0.15)' : '1px solid rgba(15, 23, 42, 0.12)',
              boxShadow: isDarkMode ? '0 4px 15px rgba(0, 0, 0, 0.3)' : '0 2px 8px rgba(0, 0, 0, 0.06)',
              borderRadius: '12px',
              padding: '24px',
              marginBottom: '24px',
              marginTop: '0'
            }}>
              <h2 style={{
                ...styles.sectionTitle,
                color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.15)'
              }}>
                Full Listing Data for {selectedSeller}
                <span style={{
                  ...styles.selectedCount,
                  color: isDarkMode ? '#00b4ff' : '#0ea5e9'
                }}>{fullListingData.length} Total Listings</span>
              </h2>
              <div style={{
                ...styles.tableContainer,
                border: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.15)'
              }}>
                <table style={styles.table}>
                  <thead>
                    <tr>
                      {['Seller ID', 'Store Name', 'Listing ID', 'Item Name', 'Item Description', 'Seller SKU', 'Price', 'Quantity', 'Open Date', 'Image URL', 'Category', 'Subcategory', 'ASIN1', 'ASIN2', 'ASIN3', 'Status', 'Listing Link'].map((header, i) => (
                        <th key={i} style={{
                          ...styles.th,
                          background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(14, 165, 233, 0.08)',
                          color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
                        }}>{header}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {fullListingData.map((item, idx) => (
                      <tr
                        key={item.listingId}
                        style={{
                          ...styles.tr,
                          backgroundColor: idx % 2 === 0 
                            ? (isDarkMode ? 'rgba(0, 0, 0, 0.2)' : 'rgba(248, 250, 252, 0.8)')
                            : (isDarkMode ? 'rgba(0, 0, 0, 0.1)' : 'rgba(255, 255, 255, 0.5)')
                        }}
                      >
                        <td style={{
                          ...styles.td,
                          color: isDarkMode ? '#e0e0e0' : '#0f172a',
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>{item.sellerId}</td>
                        <td style={{
                          ...styles.td,
                          color: isDarkMode ? '#e0e0e0' : '#0f172a',
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>{item.storeName}</td>
                        <td style={{
                          ...styles.td,
                          color: isDarkMode ? '#e0e0e0' : '#0f172a',
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>{item.listingId}</td>
                        <td style={{
                          ...styles.tdWrap,
                          color: isDarkMode ? '#e0e0e0' : '#0f172a',
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>{item.itemName}</td>
                        <td style={{
                          ...styles.tdWrap,
                          color: isDarkMode ? '#e0e0e0' : '#0f172a',
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>{item.itemDescription}</td>
                        <td style={{
                          ...styles.td,
                          color: isDarkMode ? '#e0e0e0' : '#0f172a',
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>{item.sellerSku}</td>
                        <td style={{
                          ...styles.td,
                          color: isDarkMode ? '#e0e0e0' : '#0f172a',
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>{item.price}</td>
                        <td style={{
                          ...styles.td,
                          color: isDarkMode ? '#e0e0e0' : '#0f172a',
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>{item.quantity}</td>
                        <td style={{
                          ...styles.td,
                          color: isDarkMode ? '#e0e0e0' : '#0f172a',
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>{item.openDate}</td>
                        <td style={{
                          ...styles.tdLink,
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>
                          <a href={item.imageUrl} target="_blank" rel="noopener noreferrer" style={{
                            ...styles.link,
                            color: isDarkMode ? '#00b4ff' : '#0ea5e9'
                          }}>View</a>
                        </td>
                        <td style={{
                          ...styles.td,
                          color: isDarkMode ? '#e0e0e0' : '#0f172a',
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>{item.category}</td>
                        <td style={{
                          ...styles.td,
                          color: isDarkMode ? '#e0e0e0' : '#0f172a',
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>{item.subcategory}</td>
                        <td style={{
                          ...styles.td,
                          color: isDarkMode ? '#e0e0e0' : '#0f172a',
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>{item.asin1}</td>
                        <td style={{
                          ...styles.td,
                          color: isDarkMode ? '#e0e0e0' : '#0f172a',
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>{item.asin2 || '-'}</td>
                        <td style={{
                          ...styles.td,
                          color: isDarkMode ? '#e0e0e0' : '#0f172a',
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>{item.asin3 || '-'}</td>
                        <td style={{
                          ...styles.td,
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>
                          <span style={{
                            ...styles.statusBadge,
                            background: isDarkMode ? 'rgba(0, 255, 100, 0.2)' : 'rgba(34, 197, 94, 0.15)',
                            color: isDarkMode ? '#00ff88' : '#16a34a'
                          }}>{item.status}</span>
                        </td>
                        <td style={{
                          ...styles.tdLink,
                          borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                        }}>
                          <a href={item.listingLink} target="_blank" rel="noopener noreferrer" style={{
                            ...styles.link,
                            color: isDarkMode ? '#00b4ff' : '#0ea5e9'
                          }}>View</a>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              
              {/* Download Button */}
              <div style={styles.downloadSection}>
                <button
                  style={styles.downloadButton}
                  onClick={handleDownloadData}
                  onMouseOver={(e) => {
                    e.target.style.background = 'linear-gradient(90deg, #00e5b8 0%, #00a0e0 100%)';
                    e.target.style.transform = 'translateY(-2px)';
                  }}
                  onMouseOut={(e) => {
                    e.target.style.background = 'linear-gradient(90deg, #00ffc8 0%, #00b4ff 100%)';
                    e.target.style.transform = 'translateY(0)';
                  }}
                >
                  📥 Download Full Data Sheet
                </button>
              </div>
            </div>

            {/* Select Listings to Optimize Table */}
            <div style={{
              ...styles.section,
              background: isDarkMode ? 'rgba(10, 8, 20, 0.5)' : 'rgba(255, 255, 255, 0.6)',
              border: isDarkMode ? '1px solid rgba(0, 255, 200, 0.15)' : '1px solid rgba(15, 23, 42, 0.12)',
              boxShadow: isDarkMode ? '0 4px 15px rgba(0, 0, 0, 0.3)' : '0 2px 8px rgba(0, 0, 0, 0.06)'
            }}>
              <h2 style={{
                ...styles.sectionTitle,
                color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.15)'
              }}>
                Select Listings to Optimize
                <span style={{
                  ...styles.selectedCount,
                  color: isDarkMode ? '#00b4ff' : '#0ea5e9'
                }}>Selected: {selectedAsins.length} of {getFilteredAndSortedData().length}</span>
              </h2>
              
              {/* Search and Sort Bar */}
              <div style={styles.searchSortContainer}>
                <input
                  type="text"
                  placeholder="Search by ASIN, Listing ID, Store Name, Item Name or Claimed By..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  style={{
                    ...styles.searchInput,
                    background: isDarkMode ? 'rgba(0, 0, 0, 0.5)' : 'rgba(255, 255, 255, 0.9)',
                    borderColor: isDarkMode ? 'rgba(0, 255, 200, 0.3)' : 'rgba(14, 165, 233, 0.3)',
                    color: isDarkMode ? '#e0e0e0' : '#0f172a'
                  }}
                />
                <div style={{ position: 'relative' }}>
                  <button
                    style={{
                      ...styles.sortButton,
                      background: isDarkMode ? 'rgba(0, 255, 200, 0.15)' : 'rgba(14, 165, 233, 0.15)',
                      borderColor: isDarkMode ? 'rgba(0, 255, 200, 0.4)' : 'rgba(14, 165, 233, 0.4)',
                      color: isDarkMode ? '#00ffc8' : '#0ea5e9'
                    }}
                    onClick={() => setShowSortMenu(!showSortMenu)}
                    onMouseOver={(e) => {
                      e.target.style.background = isDarkMode ? 'rgba(0, 255, 200, 0.25)' : 'rgba(14, 165, 233, 0.25)';
                      e.target.style.borderColor = isDarkMode ? 'rgba(0, 255, 200, 0.6)' : 'rgba(14, 165, 233, 0.6)';
                    }}
                    onMouseOut={(e) => {
                      e.target.style.background = isDarkMode ? 'rgba(0, 255, 200, 0.15)' : 'rgba(14, 165, 233, 0.15)';
                      e.target.style.borderColor = isDarkMode ? 'rgba(0, 255, 200, 0.4)' : 'rgba(14, 165, 233, 0.4)';
                    }}
                  >
                    <span>🔽</span> Sort
                  </button>
                  {showSortMenu && (
                    <div style={{
                      ...styles.sortDropdown,
                      background: isDarkMode ? 'rgba(10, 8, 20, 0.98)' : 'rgba(255, 255, 255, 0.98)',
                      border: isDarkMode ? '2px solid rgba(0, 255, 200, 0.3)' : '2px solid rgba(14, 165, 233, 0.3)'
                    }}>
                      {sortOptions.map(option => (
                        <div
                          key={option.key}
                          style={{
                            ...styles.sortOption,
                            color: isDarkMode ? '#e0e0e0' : '#0f172a',
                            backgroundColor: sortConfig.key === option.key 
                              ? (isDarkMode ? 'rgba(0, 255, 200, 0.2)' : 'rgba(14, 165, 233, 0.2)')
                              : 'transparent'
                          }}
                          onClick={() => handleSort(option.key)}
                          onMouseOver={(e) => {
                            if (sortConfig.key !== option.key) {
                              e.target.style.backgroundColor = isDarkMode ? 'rgba(0, 255, 200, 0.1)' : 'rgba(14, 165, 233, 0.1)';
                            }
                          }}
                          onMouseOut={(e) => {
                            if (sortConfig.key !== option.key) {
                              e.target.style.backgroundColor = 'transparent';
                            }
                          }}
                        >
                          {option.label}
                          {sortConfig.key === option.key && (
                            <span style={{ marginLeft: '8px' }}>
                              {sortConfig.direction === 'asc' ? '↑' : '↓'}
                            </span>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>

              <div style={{
                ...styles.tableContainer,
                border: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.15)'
              }}>
                <table style={styles.table}>
                  <thead>
                    <tr>
                      <th style={{
                        ...styles.th,
                        background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(14, 165, 233, 0.08)',
                        color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                        borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
                      }}>
                        <input
                          type="checkbox"
                          checked={selectedAsins.length === fullListingData.length && fullListingData.length > 0}
                          onChange={(e) => {
                            if (e.target.checked) {
                              setSelectedAsins(fullListingData.map(a => a.asin1));
                            } else {
                              setSelectedAsins([]);
                            }
                          }}
                        />
                      </th>
                      <th style={{
                        ...styles.th,
                        background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(14, 165, 233, 0.08)',
                        color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                        borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
                      }}>Store Name</th>
                      <th style={{
                        ...styles.th,
                        background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(14, 165, 233, 0.08)',
                        color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                        borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
                      }}>ASIN</th>
                      <th style={{
                        ...styles.th,
                        background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(14, 165, 233, 0.08)',
                        color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                        borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
                      }}>Listing ID</th>
                      <th style={{
                        ...styles.th,
                        background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(14, 165, 233, 0.08)',
                        color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                        borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
                      }}>Status</th>
                      <th style={{
                        ...styles.th,
                        background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(14, 165, 233, 0.08)',
                        color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                        borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
                      }}>Item Name</th>
                      <th style={{
                        ...styles.th,
                        background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(14, 165, 233, 0.08)',
                        color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                        borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
                      }}>Listing Link</th>
                      <th style={{
                        ...styles.th,
                        background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(14, 165, 233, 0.08)',
                        color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                        borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
                      }}>Claimed Status</th>
                      <th style={{
                        ...styles.th,
                        background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(14, 165, 233, 0.08)',
                        color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                        borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
                      }}>Claimed By</th>
                      <th style={{
                        ...styles.th,
                        background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(14, 165, 233, 0.08)',
                        color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                        borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
                      }}>Last Claim (IST)</th>
                      <th style={{
                        ...styles.th,
                        background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(14, 165, 233, 0.08)',
                        color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                        borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
                      }}>Start Time (IST)</th>
                      <th style={{
                        ...styles.th,
                        background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(14, 165, 233, 0.08)',
                        color: isDarkMode ? '#00ffc8' : '#0ea5e9',
                        borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
                      }}>End Time (IST)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {getFilteredAndSortedData().map((item, idx) => {
                      const claimInfo = claimsDataByAsin[item.asin1] || {
                        claimedStatus: 'Unclaimed',
                        claimedBy: '-',
                        lastClaim: '-',
                        startTime: '-',
                        endTime: '-'
                      };
                      
                      return (
                        <tr
                          key={item.asin1}
                          style={{
                            ...styles.tr,
                            backgroundColor: selectedAsins.includes(item.asin1) 
                              ? (isDarkMode ? 'rgba(0, 255, 200, 0.1)' : 'rgba(14, 165, 233, 0.1)')
                              : idx % 2 === 0 
                                ? (isDarkMode ? 'rgba(0, 0, 0, 0.2)' : 'rgba(248, 250, 252, 0.8)')
                                : (isDarkMode ? 'rgba(0, 0, 0, 0.1)' : 'rgba(255, 255, 255, 0.5)')
                          }}
                        >
                          <td style={styles.td}>
                            <input
                              type="checkbox"
                              checked={selectedAsins.includes(item.asin1)}
                              onChange={() => handleAsinToggle(item.asin1)}
                            />
                          </td>
                          <td style={{
                            ...styles.td,
                            color: isDarkMode ? '#e0e0e0' : '#0f172a',
                            borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                          }}>{item.storeName}</td>
                          <td style={{
                            ...styles.td,
                            color: isDarkMode ? '#e0e0e0' : '#0f172a',
                            borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                          }}>{item.asin1}</td>
                          <td style={{
                            ...styles.td,
                            color: isDarkMode ? '#e0e0e0' : '#0f172a',
                            borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                          }}>{item.listingId}</td>
                          <td style={{
                            ...styles.td,
                            borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                          }}>
                            <span style={{
                              ...styles.statusBadge,
                              background: isDarkMode ? 'rgba(0, 255, 100, 0.2)' : 'rgba(34, 197, 94, 0.15)',
                              color: isDarkMode ? '#00ff88' : '#16a34a'
                            }}>{item.status}</span>
                          </td>
                          <td style={{
                            ...styles.tdWrap,
                            color: isDarkMode ? '#e0e0e0' : '#0f172a',
                            borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                          }}>{item.itemName}</td>
                          <td style={{
                            ...styles.tdLink,
                            borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                          }}>
                            <a href={item.listingLink} target="_blank" rel="noopener noreferrer" style={{
                              ...styles.link,
                              color: isDarkMode ? '#00b4ff' : '#0ea5e9'
                            }}>View</a>
                          </td>
                          <td style={{
                            ...styles.td,
                            borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                          }}>
                            <span style={{
                              ...(claimInfo.claimedStatus === 'Claimed' ? styles.claimedBadge : styles.unclaimedBadge),
                              background: claimInfo.claimedStatus === 'Claimed' 
                                ? (isDarkMode ? 'rgba(255, 200, 0, 0.2)' : 'rgba(234, 179, 8, 0.15)')
                                : (isDarkMode ? 'rgba(0, 255, 100, 0.2)' : 'rgba(34, 197, 94, 0.15)'),
                              color: claimInfo.claimedStatus === 'Claimed'
                                ? (isDarkMode ? '#ffcc00' : '#ca8a04')
                                : (isDarkMode ? '#00ff88' : '#16a34a')
                            }}>
                              {claimInfo.claimedStatus}
                            </span>
                          </td>
                          <td style={{
                            ...styles.td,
                            color: isDarkMode ? '#e0e0e0' : '#0f172a',
                            borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                          }}>{claimInfo.claimedBy}</td>
                          <td style={{
                            ...styles.td,
                            color: isDarkMode ? '#e0e0e0' : '#0f172a',
                            borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                          }}>{claimInfo.lastClaim}</td>
                          <td style={{
                            ...styles.td,
                            color: isDarkMode ? '#e0e0e0' : '#0f172a',
                            borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                          }}>{claimInfo.startTime}</td>
                          <td style={{
                            ...styles.td,
                            color: isDarkMode ? '#e0e0e0' : '#0f172a',
                            borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.1)'
                          }}>{claimInfo.endTime}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>

            </div>
          </>
        )}

        {/* Step 3: Select Work Type */}
        {selectedAsins.length > 0 && (
          <div style={{
            ...styles.section,
            background: isDarkMode ? 'rgba(10, 8, 20, 0.5)' : 'rgba(255, 255, 255, 0.6)',
            border: isDarkMode ? '1px solid rgba(0, 255, 200, 0.15)' : '1px solid rgba(15, 23, 42, 0.12)',
            boxShadow: isDarkMode ? '0 4px 15px rgba(0, 0, 0, 0.3)' : '0 2px 8px rgba(0, 0, 0, 0.06)'
          }}>
            <h2 style={{
              ...styles.sectionTitle,
              color: isDarkMode ? '#00ffc8' : '#0ea5e9',
              borderBottom: isDarkMode ? '1px solid rgba(0, 255, 200, 0.1)' : '1px solid rgba(14, 165, 233, 0.15)'
            }}>Step 3: What do you want to do today?</h2>
            <div style={styles.workTypeGrid}>
              {workTypes.map(type => (
                <div
                  key={type.id}
                  style={{
                    ...styles.workTypeCard,
                    background: selectedWorkType === type.id 
                      ? (isDarkMode ? 'rgba(0, 255, 200, 0.15)' : 'rgba(14, 165, 233, 0.15)')
                      : (isDarkMode ? 'rgba(0, 0, 0, 0.3)' : 'rgba(255, 255, 255, 0.5)'),
                    borderColor: selectedWorkType === type.id 
                      ? (isDarkMode ? '#00ffc8' : '#0ea5e9')
                      : (isDarkMode ? 'rgba(0, 255, 200, 0.3)' : 'rgba(14, 165, 233, 0.3)')
                  }}
                  onClick={() => setSelectedWorkType(type.id)}
                >
                  <div style={styles.workTypeIcon}>{type.icon}</div>
                  <h3 style={{
                    ...styles.workTypeName,
                    color: isDarkMode ? '#00ffc8' : '#0ea5e9'
                  }}>{type.name}</h3>
                  <p style={{
                    ...styles.workTypeDesc,
                    color: isDarkMode ? '#888' : '#64748b'
                  }}>{type.description}</p>
                  {selectedWorkType === type.id && (
                    <div style={{
                      ...styles.selectedCheck,
                      background: isDarkMode ? '#00ffc8' : '#0ea5e9'
                    }}>✓</div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Let's Start Button */}
        {selectedWorkType && selectedAsins.length > 0 && (
          <div style={styles.proceedSection}>
            <button
              style={styles.proceedButton}
              onClick={handleProceed}
              onMouseOver={(e) => e.target.style.boxShadow = '0 0 40px rgba(0, 255, 255, 0.8)'}
              onMouseOut={(e) => e.target.style.boxShadow = '0 0 25px rgba(0, 255, 200, 0.6)'}
            >
              🚀 Let's Start
            </button>
          </div>
        )}

        {/* How It Works Section */}
        <div style={{
          ...styles.howItWorksSection,
          background: isDarkMode ? 'rgba(10, 8, 20, 0.5)' : 'rgba(255, 255, 255, 0.6)',
          border: isDarkMode ? '1px solid rgba(0, 255, 200, 0.15)' : '1px solid rgba(15, 23, 42, 0.12)',
          boxShadow: isDarkMode ? '0 4px 15px rgba(0, 0, 0, 0.3)' : '0 2px 8px rgba(0, 0, 0, 0.06)'
        }}>
          <h2 style={{
            ...styles.howItWorksTitle,
            color: isDarkMode ? '#00ffc8' : '#0ea5e9'
          }}>How It Works?</h2>
          <div style={styles.stepsGrid}>
            <div style={{
              ...styles.stepCard,
              background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(255, 255, 255, 0.5)',
              border: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
            }}>
              <div style={styles.stepNumber}>1</div>
              <h3 style={{
                ...styles.stepTitle,
                color: isDarkMode ? '#00ffc8' : '#0ea5e9'
              }}>Select Your Seller</h3>
              <p style={{
                ...styles.stepDescription,
                color: isDarkMode ? '#b0b0b0' : '#64748b'
              }}>
                Choose the seller account you want to work with from your allocated sellers list.
              </p>
            </div>
            <div style={{
              ...styles.stepCard,
              background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(255, 255, 255, 0.5)',
              border: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
            }}>
              <div style={styles.stepNumber}>2</div>
              <h3 style={{
                ...styles.stepTitle,
                color: isDarkMode ? '#00ffc8' : '#0ea5e9'
              }}>Review Full Data</h3>
              <p style={{
                ...styles.stepDescription,
                color: isDarkMode ? '#b0b0b0' : '#64748b'
              }}>
                View the complete listing information of the Selected Seller.
              </p>
            </div>
            <div style={{
              ...styles.stepCard,
              background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(255, 255, 255, 0.5)',
              border: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
            }}>
              <div style={styles.stepNumber}>3</div>
              <h3 style={{
                ...styles.stepTitle,
                color: isDarkMode ? '#00ffc8' : '#0ea5e9'
              }}>Select & Claim Listings</h3>
              <p style={{
                ...styles.stepDescription,
                color: isDarkMode ? '#b0b0b0' : '#64748b'
              }}>
                Choose specific listings that you have to work on and claim them to prevent duplicate work.
              </p>
            </div>
            <div style={{
              ...styles.stepCard,
              background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(255, 255, 255, 0.5)',
              border: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
            }}>
              <div style={styles.stepNumber}>4</div>
              <h3 style={{
                ...styles.stepTitle,
                color: isDarkMode ? '#00ffc8' : '#0ea5e9'
              }}>Choose Work Type</h3>
              <p style={{
                ...styles.stepDescription,
                color: isDarkMode ? '#b0b0b0' : '#64748b'
              }}>
                Select whether you want to create Infographics, A+ Content, Brand Store images, or Special A++ content.
              </p>
            </div>
            <div style={{
              ...styles.stepCard,
              background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(255, 255, 255, 0.5)',
              border: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
            }}>
              <div style={styles.stepNumber}>5</div>
              <h3 style={{
                ...styles.stepTitle,
                color: isDarkMode ? '#00ffc8' : '#0ea5e9'
              }}>Generate Images</h3>
              <p style={{
                ...styles.stepDescription,
                color: isDarkMode ? '#b0b0b0' : '#64748b'
              }}>
                Proceed to the image generation interface where you will be creating stunning visuals.
              </p>
            </div>
            <div style={{
              ...styles.stepCard,
              background: isDarkMode ? 'rgba(0, 0, 0, 0.4)' : 'rgba(255, 255, 255, 0.5)',
              border: isDarkMode ? '1px solid rgba(0, 255, 200, 0.2)' : '1px solid rgba(14, 165, 233, 0.2)'
            }}>
              <div style={styles.stepNumber}>6</div>
              <h3 style={{
                ...styles.stepTitle,
                color: isDarkMode ? '#00ffc8' : '#0ea5e9'
              }}>Review & Export</h3>
              <p style={{
                ...styles.stepDescription,
                color: isDarkMode ? '#b0b0b0' : '#64748b'
              }}>
                Review generated images, make adjustments if needed, and export final assets.
              </p>
            </div>
          </div>
        </div>
      </div>

      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
        html, body {
          margin: 0;
          padding: 0;
          overflow-x: hidden;
          overflow-y: auto;
          height: auto;
          min-height: 100vh;
        }

        * {
          margin: 0;
          padding: 0;
          box-sizing: border-box;
        }

        ::-webkit-scrollbar {
          width: 6px;
          height: 6px;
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
      `}</style>
    </div>
  );
}

const styles = {
  container: {
    width: '100%',
    minHeight: '100vh',
    background: 'linear-gradient(135deg, #0f0a1a 0%, #1a0f2e 100%)',
    color: '#e0e0e0',
    fontFamily: '"Inter", sans-serif',
    position: 'relative'
  },
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    background: 'rgba(10, 8, 20, 0.95)',
    backdropFilter: 'blur(12px)',
    padding: '16px 32px',
    borderBottom: '2px solid rgba(0, 255, 200, 0.2)',
    position: 'sticky',
    top: 0,
    zIndex: 100,
    boxShadow: '0 4px 20px rgba(0, 0, 0, 0.5)'
  },
  headerLeft: {
    display: 'flex',
    flexDirection: 'column',
    gap: '4px'
  },
  headerTitle: {
    fontSize: '1.75rem',
    fontWeight: '700',
    background: 'linear-gradient(90deg, #00ffc8 0%, #00b4ff 100%)',
    WebkitBackgroundClip: 'text',
    WebkitTextFillColor: 'transparent',
    margin: 0,
    letterSpacing: '-0.5px'
  },
  tagline: {
    fontSize: '0.7rem',
    color: '#888',
    margin: 0,
    fontWeight: '400',
    letterSpacing: '0.5px'
  },
  userSection: {
    display: 'flex',
    alignItems: 'center'
  },
  userInfo: {
    fontSize: '0.85rem',
    color: '#888',
    margin: 0
  },
  emailText: {
    color: '#00ffc8',
    fontWeight: '600'
  },
  content: {
    padding: '24px 32px 40px 32px',
    maxWidth: '1400px',
    margin: '0 auto',
    minHeight: 'calc(100vh - 80px)'
  },
  section: {
    background: 'rgba(10, 8, 20, 0.5)',
    border: '1px solid rgba(0, 255, 200, 0.15)',
    borderRadius: '12px',
    padding: '24px',
    marginBottom: '24px',
    marginTop: '0',
    boxShadow: '0 4px 15px rgba(0, 0, 0, 0.3)'
  },
  sectionTitle: {
    fontSize: '1.2rem',
    fontWeight: '700',
    color: '#00ffc8',
    marginBottom: '20px',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingBottom: '12px',
    borderBottom: '1px solid rgba(0, 255, 200, 0.1)'
  },
  selectedCount: {
    fontSize: '0.9rem',
    color: '#00b4ff',
    fontWeight: '500'
  },
  dropdown: {
    width: '100%',
    background: 'rgba(0, 0, 0, 0.5)',
    border: '2px solid rgba(0, 255, 200, 0.3)',
    color: '#e0e0e0',
    padding: '12px 16px',
    borderRadius: '8px',
    fontSize: '0.95rem',
    fontFamily: '"Inter", sans-serif',
    cursor: 'pointer',
    outline: 'none',
    transition: 'all 0.2s ease'
  },
  searchSortContainer: {
    display: 'flex',
    gap: '12px',
    marginBottom: '16px',
    alignItems: 'center'
  },
  searchInput: {
    flex: 1,
    background: 'rgba(0, 0, 0, 0.5)',
    border: '2px solid rgba(0, 255, 200, 0.3)',
    color: '#e0e0e0',
    padding: '10px 16px',
    borderRadius: '8px',
    fontSize: '0.9rem',
    fontFamily: '"Inter", sans-serif',
    outline: 'none',
    transition: 'all 0.2s ease'
  },
  sortButton: {
    background: 'rgba(0, 255, 200, 0.15)',
    border: '2px solid rgba(0, 255, 200, 0.4)',
    color: '#00ffc8',
    padding: '10px 24px',
    borderRadius: '8px',
    fontSize: '0.9rem',
    fontWeight: '600',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    whiteSpace: 'nowrap'
  },
  sortDropdown: {
    position: 'absolute',
    top: '100%',
    right: 0,
    marginTop: '8px',
    minWidth: '200px',
    borderRadius: '8px',
    boxShadow: '0 8px 24px rgba(0, 0, 0, 0.4)',
    zIndex: 1000,
    overflow: 'hidden'
  },
  sortOption: {
    padding: '12px 16px',
    cursor: 'pointer',
    fontSize: '0.9rem',
    fontWeight: '500',
    transition: 'all 0.2s ease',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between'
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
  tableContainer: {
    overflowX: 'auto',
    overflowY: 'auto',
    borderRadius: '8px',
    border: '1px solid rgba(0, 255, 200, 0.2)',
    maxWidth: '100%',
    maxHeight: '500px',
    WebkitOverflowScrolling: 'touch',
    marginTop: '12px',
    background: 'transparent'
  },
  table: {
    width: '100%',
    borderCollapse: 'collapse',
    fontSize: '0.85rem'
  },
  th: {
    background: 'rgba(0, 0, 0, 0.4)',
    color: '#00ffc8',
    padding: '12px',
    textAlign: 'left',
    fontWeight: '600',
    borderBottom: '1px solid rgba(0, 255, 200, 0.2)',
    fontSize: '0.75rem',
    textTransform: 'uppercase',
    letterSpacing: '0.5px'
  },
  tr: {
    transition: 'all 0.2s ease',
    cursor: 'pointer'
  },
  td: {
    padding: '12px',
    borderBottom: '1px solid rgba(0, 255, 200, 0.1)',
    color: '#e0e0e0'
  },
  tdWrap: {
    padding: '12px',
    borderBottom: '1px solid rgba(0, 255, 200, 0.1)',
    color: '#e0e0e0',
    maxWidth: '300px',
    whiteSpace: 'normal',
    wordWrap: 'break-word'
  },
  tdLink: {
    padding: '12px',
    borderBottom: '1px solid rgba(0, 255, 200, 0.1)',
    color: '#e0e0e0',
    textAlign: 'center'
  },
  link: {
    color: '#00b4ff',
    textDecoration: 'none',
    fontWeight: '500',
    cursor: 'pointer',
    transition: 'color 0.2s ease'
  },
  statusBadge: {
    background: 'rgba(0, 255, 100, 0.2)',
    color: '#00ff88',
    padding: '4px 8px',
    borderRadius: '4px',
    fontSize: '0.75rem',
    fontWeight: '500'
  },
  claimedBadge: {
    background: 'rgba(255, 200, 0, 0.2)',
    color: '#ffcc00',
    padding: '4px 8px',
    borderRadius: '4px',
    fontSize: '0.75rem',
    fontWeight: '500'
  },
  unclaimedBadge: {
    background: 'rgba(0, 255, 100, 0.2)',
    color: '#00ff88',
    padding: '4px 8px',
    borderRadius: '4px',
    fontSize: '0.75rem',
    fontWeight: '500'
  },
  downloadSection: {
    display: 'flex',
    justifyContent: 'center',
    marginTop: '24px',
    paddingTop: '24px',
    borderTop: '1px solid rgba(0, 255, 200, 0.1)'
  },
  downloadButton: {
    background: 'linear-gradient(90deg, #00ffc8 0%, #00b4ff 100%)',
    color: '#000',
    border: 'none',
    padding: '12px 32px',
    fontSize: '1rem',
    fontWeight: '600',
    borderRadius: '8px',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    boxShadow: '0 4px 15px rgba(0, 255, 200, 0.3)',
    letterSpacing: '0.3px'
  },
  actionButtonsSection: {
    display: 'flex',
    justifyContent: 'center',
    gap: '16px',
    marginTop: '20px',
    paddingTop: '20px',
    borderTop: '1px solid rgba(0, 255, 200, 0.1)'
  },
  primaryButton: {
    background: 'linear-gradient(90deg, #00ffc8 0%, #00b4ff 100%)',
    color: '#000',
    border: 'none',
    padding: '14px 36px',
    fontSize: '1rem',
    fontWeight: '700',
    borderRadius: '8px',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    boxShadow: '0 4px 20px rgba(0, 255, 200, 0.4)',
    letterSpacing: '0.3px'
  },
  secondaryButton: {
    background: 'rgba(0, 0, 0, 0.3)',
    color: '#00ffc8',
    border: '2px solid rgba(0, 255, 200, 0.5)',
    padding: '14px 36px',
    fontSize: '1rem',
    fontWeight: '600',
    borderRadius: '8px',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    letterSpacing: '0.3px'
  },
  workTypeGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
    gap: '16px'
  },
  workTypeCard: {
    position: 'relative',
    background: 'rgba(0, 0, 0, 0.3)',
    border: '2px solid rgba(0, 255, 200, 0.3)',
    borderRadius: '10px',
    padding: '24px',
    textAlign: 'center',
    cursor: 'pointer',
    transition: 'all 0.3s ease'
  },
  workTypeIcon: {
    fontSize: '3rem',
    marginBottom: '12px'
  },
  workTypeName: {
    fontSize: '1.1rem',
    fontWeight: '700',
    color: '#00ffc8',
    marginBottom: '8px'
  },
  workTypeDesc: {
    fontSize: '0.8rem',
    color: '#888',
    margin: 0
  },
  selectedCheck: {
    position: 'absolute',
    top: '10px',
    right: '10px',
    background: '#00ffc8',
    color: '#000',
    width: '24px',
    height: '24px',
    borderRadius: '50%',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    fontSize: '1rem',
    fontWeight: '700'
  },
  proceedSection: {
    display: 'flex',
    justifyContent: 'center',
    marginTop: '32px',
    marginBottom: '24px'
  },
  proceedButton: {
    background: 'linear-gradient(90deg, #00ffc8 0%, #00b4ff 100%)',
    color: '#000',
    border: 'none',
    padding: '16px 48px',
    fontSize: '1.1rem',
    fontWeight: '700',
    borderRadius: '8px',
    cursor: 'pointer',
    transition: 'all 0.3s ease',
    boxShadow: '0 0 25px rgba(0, 255, 200, 0.6)',
    letterSpacing: '0.5px'
  },
  howItWorksSection: {
    background: 'rgba(10, 8, 20, 0.5)',
    border: '1px solid rgba(0, 255, 200, 0.15)',
    borderRadius: '10px',
    padding: '24px',
    marginTop: '32px',
    marginBottom: '40px'
  },
  howItWorksTitle: {
    fontSize: '1.5rem',
    fontWeight: '700',
    color: '#00ffc8',
    textAlign: 'center',
    marginBottom: '24px',
    letterSpacing: '-0.5px'
  },
  stepsGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
    gap: '20px'
  },
  stepCard: {
    background: 'rgba(0, 0, 0, 0.4)',
    border: '1px solid rgba(0, 255, 200, 0.2)',
    borderRadius: '10px',
    padding: '20px',
    transition: 'all 0.3s ease',
    cursor: 'default'
  },
  stepNumber: {
    width: '48px',
    height: '48px',
    background: 'linear-gradient(135deg, #00ffc8 0%, #00b4ff 100%)',
    color: '#000',
    borderRadius: '50%',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    fontSize: '1.5rem',
    fontWeight: '700',
    marginBottom: '16px'
  },
  stepTitle: {
    fontSize: '1.1rem',
    fontWeight: '700',
    color: '#00ffc8',
    marginBottom: '12px'
  },
  stepDescription: {
    fontSize: '0.9rem',
    color: '#b0b0b0',
    lineHeight: '1.6',
    margin: 0
  }
};

export default SellerAllocationPage;
