/**
 * Image-Only Generation API
 * -------------------------
 * Calls /api/generate-image-only on the Python backend.
 * Returns a clean product image with NO text overlay — ready for Photoshop.
 *
 * Completely separate from the infographic overlay pipeline so each can
 * evolve independently.
 */

const API_BASE_URL = import.meta.env.VITE_PYTHON_API_URL || 'https://listro-imagen-py-backend-648176215467.asia-south1.run.app';

/**
 * Simple headers for public API
 */
function getHeaders() {
  return { 'Content-Type': 'application/json' };
}

/**
 * Generate a clean product image (no overlay, no text).
 *
 * @param {Object}   params
 * @param {number}   params.image_number          - Slot number 1-5
 * @param {Object}   params.image_specs           - { dimensions, size, dpi }
 * @param {Object}   params.attributes            - { subcategory, product }
 * @param {string}   params.theme                 - Theme description string
 * @param {string}   params.background_effect     - Background effect
 * @param {string}   params.action                - Scene / action
 * @param {string[]} params.inspirational_tags    - Array of tag strings
 * @param {File[]}   params.input_images          - Product reference images
 * @param {File[]}   params.inspirational_images  - Style-reference images
 * @returns {Promise<{ success: boolean, image?: string, error?: string }>}
 */
export async function generateImageOnly({
  image_number = 1,
  image_specs = {},
  attributes = {},
  theme = '',
  background_effect = '',
  action = '',
  inspirational_tags = [],
  input_images = [],
  inspirational_images = [],
}) {
  try {
    console.log('🖼️  ============================================');
    console.log('🖼️  IMAGE-ONLY GENERATION REQUEST');
    console.log('   Image slot       :', image_number);
    console.log('   Product          :', attributes.product || '—');
    console.log('   Subcategory      :', attributes.subcategory || '—');
    console.log('   Background effect:', background_effect);
    console.log('   Input images     :', input_images.map(f => f.name));
    console.log('   Inspiration imgs :', inspirational_images.map(f => f.name));
    console.log('🖼️  ============================================');

    const formData = new FormData();

    formData.append('image_number', image_number);
    formData.append('image_specs', JSON.stringify(image_specs));
    formData.append('attributes', JSON.stringify(attributes));
    formData.append('inspirational_tags', JSON.stringify(inspirational_tags));
    formData.append('theme', theme);
    formData.append('background_effect', background_effect);
    formData.append('action', action);

    input_images.forEach(file => formData.append('input_images', file));
    inspirational_images.forEach(file => formData.append('inspirational_images', file));

    // Don't set Content-Type header for FormData - browser will set it automatically with boundary
    console.log('🔵 Fetching:', `${API_BASE_URL}/api/generate-image-only`);
    const response = await fetch(`${API_BASE_URL}/api/generate-image-only`, {
      method: 'POST',
      body: formData,
    });

    console.log('🔵 Response received - Status:', response.status, 'Content-Type:', response.headers.get('content-type'));
    
    // Check response status
    if (!response.ok) {
      console.error('❌ Response not OK:', response.status, response.statusText);
      // Read the entire response body first, then try to parse as JSON
      const errorText = await response.text();
      try {
        const errorData = JSON.parse(errorText);
        return { success: false, error: errorData.error || `HTTP ${response.status}` };
      } catch (e) {
        console.error('❌ Response body (not JSON):', errorText);
        return { success: false, error: `HTTP ${response.status}: ${errorText}` };
      }
    }

    console.log('🔵 Parsing JSON response...');
    const data = await response.json();
    console.log('🔵 Parsed data:', data);

    if (data.success) {
      console.log('✅ Image-only generation successful!');
      console.log('   Size:', (data.image.length * 3 / 4 / 1024).toFixed(1), 'KB');
      console.log('   GCS URL:', data.gcs_url);
      return { success: true, image: data.image, gcs_url: data.gcs_url, message: data.message };
    } else {
      console.error('❌ Image-only generation failed:', data.error);
      return { success: false, error: data.error || 'Generation failed' };
    }
  } catch (error) {
    console.error('❌ Image-only API error:', error);
    return { success: false, error: error.message || 'Network error' };
  }
}

/**
 * Approve an image by updating its status in BigQuery
 *
 * @param {string} email - Email of user
 * @param {string} gcsLink - GCS URL of the image
 * @returns {Promise<{ success: boolean, message?: string, error?: string }>}
 */
export async function approveImage(email, gcsLink) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/approve-image`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        email,
        gcs_link: gcsLink,
        status: 'Approved',
      }),
    });

    if (!response.ok) {
      console.error('❌ Approve response not OK:', response.status);
      const errorText = await response.text();
      throw new Error(errorText || `HTTP ${response.status}`);
    }

    const data = await response.json();
    return { success: true, message: data.message };
  } catch (error) {
    console.error('❌ Approve image error:', error);
    return { success: false, error: error.message || 'Network error' };
  }
}

/**
 * Download a base64 image as a JPEG file.
 *
 * @param {string} base64Image - base64-encoded image data
 * @param {string} filename    - filename without extension
 */
export function downloadImage(base64Image, filename = 'product-image') {
  const link = document.createElement('a');
  link.href = `data:image/jpeg;base64,${base64Image}`;
  link.download = `${filename}.jpg`;
  document.body.appendChild(link);
  document.body.click();
  document.body.removeChild(link);
}
