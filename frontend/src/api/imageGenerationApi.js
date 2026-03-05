const API_BASE_URL = import.meta.env.VITE_PYTHON_API_URL || 'https://listro-imagen-py-backend-648176215467.asia-south1.run.app';

/**
 * Simple headers for public API
 */
function getHeaders() {
  return { 'Content-Type': 'application/json' };
}

/**
 * Generate infographic image
 * @param {Object} params - Generation parameters
 * @param {number} params.infographic_type - Type (1-5)
 * @param {string} params.overlay_text - Text to overlay on image
 * @param {string} params.overlay_type - Overlay type (use_case, ingredients, relevance, marketing, comparison)
 * @param {Object} params.overlay_data - Structured overlay data
 * @param {string} params.prompt - Natural language prompt describing the scene
 * @param {Object} params.image_specs - Image specifications (dimensions, size, dpi)
 * @param {Object} params.attributes - Product attributes
 * @param {string} params.theme - Theme description
 * @param {string} params.background_effect - Background effect style
 * @param {string} params.action - Action/scene description
 * @param {string} params.font_type - Font type preference
 * @param {Array<string>} params.inspirational_tags - Tags for inspiration
 * @param {Array<File>} params.input_images - Input image files
 * @param {Array<File>} params.inspirational_images - Inspirational image files
 * @returns {Promise<Object>} - Response with success status and base64 image
 */
export async function generateInfographic({
  infographic_type,
  overlay_text = '',
  overlay_type = null,
  overlay_data = {},
  prompt = '',
  image_specs = {},
  attributes = {},
  theme = '',
  background_effect = '',
  action = '',
  font_type = '',
  inspirational_tags = [],
  input_images = [],
  inspirational_images = []
}) {
  try {
    // ===== CONSOLE LOGGING FOR DEBUG =====
    console.log('🚀 ==========================================================');
    console.log('🚀 SENDING IMAGE GENERATION REQUEST');
    console.log('📊 Infographic Type:', infographic_type);
    console.log('🎨 Overlay Type:', overlay_type);
    console.log('📝 Overlay Data:', overlay_data);
    console.log('💬 Prompt:', prompt.substring(0, 200) + (prompt.length > 200 ? '...' : ''));
    
    // Log dimensions and specs
    console.log('📐 Image Dimensions:', image_specs.dimensions);
    console.log('📏 Image Size:', image_specs.size);
    console.log('🖨️  DPI:', image_specs.dpi);
    
    // Log images
    console.log('🖼️  Input Images:', input_images.map(f => `${f.name} (${(f.size/1024).toFixed(1)}KB)`));
    console.log('✨ Inspirational Images:', inspirational_images.map(f => `${f.name} (${(f.size/1024).toFixed(1)}KB)`));
    
    // Log other fields
    console.log('🎭 Theme:', theme);
    console.log('🌈 Background Effect:', background_effect);
    console.log('🏃 Action:', action);
    console.log('🔤 Font Type:', font_type);
    console.log('🚀 ==========================================================');
    
    const formData = new FormData();
    
    // Add required fields
    formData.append('infographic_type', infographic_type);
    
    // Add overlay text (for backward compatibility)
    if (overlay_text) {
      formData.append('overlay_text', overlay_text);
    }
    
    // Add overlay engine fields
    if (overlay_type) {
      formData.append('overlay_type', overlay_type);
    }
    if (overlay_data && Object.keys(overlay_data).length > 0) {
      formData.append('overlay_data', JSON.stringify(overlay_data));
    }
    
    // Add prompt (used by Gemini for generation)
    if (prompt) {
      formData.append('prompt', prompt);
    }
    
    // Add JSON stringified complex fields
    formData.append('image_specs', JSON.stringify(image_specs));
    formData.append('attributes', JSON.stringify(attributes));
    formData.append('inspirational_tags', JSON.stringify(inspirational_tags));
    
    // Add simple string fields
    formData.append('theme', theme);
    formData.append('background_effect', background_effect);
    formData.append('action', action);
    formData.append('font_type', font_type);
    
    // Add input images
    input_images.forEach((file) => {
      formData.append('input_images', file);
    });
    
    // Add inspirational images
    inspirational_images.forEach((file) => {
      formData.append('inspirational_images', file);
    });
    
    const response = await fetch(`${API_BASE_URL}/api/generate`, {
      method: 'POST',
      body: formData,
    });
    
    const data = await response.json();
    
    if (data.success) {
      console.log('✅ Generation successful!');
      console.log('📦 Response image size:', (data.image.length * 3 / 4 / 1024).toFixed(1), 'KB');
      console.log('🚀 ==========================================================');
      return { 
        success: true, 
        image: data.image, // base64 string
        message: data.message 
      };
    } else {
      console.error('❌ Generation failed:', data.error);
      console.log('🚀 ==========================================================');
      return { 
        success: false, 
        error: data.error || 'Generation failed' 
      };
    }
  } catch (error) {
    console.error('❌ Error generating infographic:', error);
    console.log('🚀 ==========================================================');
    return { 
      success: false, 
      error: error.message || 'Failed to generate infographic' 
    };
  }
}

/**
 * Health check for Python backend
 */
export async function checkPythonBackendHealth() {
  try {
    const response = await fetch(`${API_BASE_URL}/health`);
    const data = await response.json();
    return { success: true, status: data.status };
  } catch (error) {
    console.error('Error checking Python backend health:', error);
    return { success: false, error: 'Python backend is not responding' };
  }
}
