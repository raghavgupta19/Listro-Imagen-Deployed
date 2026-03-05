# Frontend Integration Guide - GCS URLs

## Overview

All generated images are now automatically saved to Google Cloud Storage and returned with a public URL in the API response.

## API Response Changes

### Before
```json
{
  "success": true,
  "image": "base64_encoded_data...",
  "message": "Image generated successfully"
}
```

### After
```json
{
  "success": true,
  "image": "base64_encoded_data...",
  "gcs_url": "https://storage.googleapis.com/listro-image-store/Imagen_Images/...",
  "message": "Image generated successfully"
}
```

## Using the `gcs_url` in Frontend

### Option 1: Display Image from GCS (Recommended)
```javascript
// API response
const response = await generateImage(params);

if (response.success && response.gcs_url) {
  // Use the GCS URL directly (no base64 needed)
  const imgElement = document.getElementById('preview');
  imgElement.src = response.gcs_url;
  imgElement.alt = 'Generated image from GCS';
}
```

### Option 2: Keep Using Base64 (Current Implementation)
```javascript
// Your current code still works!
const response = await generateImage(params);

if (response.success && response.image) {
  // Continue using base64 as before
  const imgElement = document.getElementById('preview');
  imgElement.src = `data:image/jpeg;base64,${response.image}`;
}
```

### Option 3: Use GCS URL with Fallback
```javascript
// Show image from GCS, fallback to base64 if URL fails
const response = await generateImage(params);

if (response.success) {
  const imgElement = document.getElementById('preview');
  
  if (response.gcs_url) {
    imgElement.src = response.gcs_url;
    imgElement.onerror = () => {
      // Fallback to base64 if GCS URL fails
      imgElement.src = `data:image/jpeg;base64,${response.image}`;
    };
  } else {
    // No GCS URL, use base64
    imgElement.src = `data:image/jpeg;base64,${response.image}`;
  }
}
```

## Benefits of Using GCS URLs

### Performance
- **Faster Loading:** Direct download from Google Cloud CDN (globally distributed)
- **No Client-side Decoding:** Skip base64 decoding overhead
- **Bandwidth Efficient:** Images compressed by Google Cloud

### Storage
- **Archive Old Images:** Keep permanent records in GCS
- **Easy Sharing:** Public URLs can be shared directly
- **Organized:** Auto-organized by product and image type

### Features
- **Direct Download Link:** Users can save/download directly
- **Embed in Documents:** Copy-paste URL into emails, docs, etc.
- **Analytics:** Track image views via Cloud CDN metrics

## Endpoint Response Examples

### Infographic Generation
```javascript
POST /api/generate
Response:
{
  "success": true,
  "image": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUl...",
  "gcs_url": "https://storage.googleapis.com/listro-image-store/Imagen_Images/infographics/use_cases/infographic_use_cases_coffee_maker_20260226_143025.jpg",
  "message": "Image generated successfully"
}
```

### Image-Only Generation
```javascript
POST /api/generate-image-only
Response:
{
  "success": true,
  "image": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUl...",
  "gcs_url": "https://storage.googleapis.com/listro-image-store/Imagen_Images/main-images/main_image_coffee_maker_1_20260226_143025.png",
  "message": "Image 1 generated successfully (no overlay)"
}
```

## Error Handling

### If GCS Upload Fails
```javascript
const response = await generateImage(params);

if (response.success) {
  // Image is always returned (base64 guaranteed)
  // But gcs_url might be empty
  
  if (response.gcs_url) {
    console.log('✅ Image saved to GCS:', response.gcs_url);
    // Use GCS URL
  } else {
    console.warn('⚠️ GCS upload failed, using base64');
    // Use base64 as fallback
  }
}
```

## Implementation Tips

### 1. Store GCS URLs for Later Use
```javascript
// Save image metadata
const imageMetadata = {
  id: Date.now(),
  base64: response.image,
  gcsUrl: response.gcs_url,
  timestamp: new Date().toISOString(),
  product: productName
};

// Save to IndexedDB or send to backend
```

### 2. Create Download Links
```javascript
// Add download button
const downloadBtn = document.createElement('a');
downloadBtn.href = response.gcs_url;
downloadBtn.download = 'image.jpg';
downloadBtn.textContent = 'Download from GCS';
document.body.appendChild(downloadBtn);
```

### 3. Generate Thumbnails
```javascript
// GCS URL can be used with image URL parameters (if enabled)
const thumbnailUrl = `${response.gcs_url}=s256`; // Example with image manipulation
```

### 4. Analytics Tracking
```javascript
// Track image downloads
if (response.gcs_url) {
  // Log to analytics
  gtag('event', 'image_generated', {
    gcs_url: response.gcs_url,
    image_type: params.infographic_type,
    product: params.attributes.product
  });
}
```

## Updated API Documentation

### Generate Infographic
```
POST /api/generate
Content-Type: multipart/form-data

Response:
{
  "success": boolean,
  "image": string (base64),
  "gcs_url": string (optional, public URL),
  "message": string
}
```

### Generate Image-Only
```
POST /api/generate-image-only
Content-Type: multipart/form-data

Response:
{
  "success": boolean,
  "image": string (base64),
  "gcs_url": string (optional, public URL),
  "message": string
}
```

## Backward Compatibility

✅ **Fully backward compatible** - Your current code using the `image` (base64) field will continue to work without any changes.

The `gcs_url` is an **optional addition** - use it for performance improvements, but it's not required.

## No Frontend Changes Required

- ✅ Existing code continues to work
- ✅ GCS integration is transparent to frontend
- ✅ Both `image` and `gcs_url` are provided
- ✅ Choose which to use based on your needs

## Example: Modern Implementation

```javascript
// ImageOnlyPage.jsx or MainPageInfographics.jsx

async function handleGenerate(infographicIndex) {
  try {
    const response = await generateInfographic({
      infographic_type: infographicIndex + 1,
      // ... other params
    });

    if (response.success) {
      // Update preview
      const previewSrc = response.gcs_url || `data:image/jpeg;base64,${response.image}`;
      setGeneratedPreviews(prev => {
        const updated = [...prev];
        updated[infographicIndex] = previewSrc;
        return updated;
      });

      // Save GCS URL for later download
      if (response.gcs_url) {
        console.log('✅ Image saved to GCS:', response.gcs_url);
        // Could save to database or state
      }
    }
  } catch (error) {
    console.error('Generation error:', error);
  }
}
```

## Questions?

- **Backend Issues:** Check `backend/flask.log`
- **GCS Setup Issues:** See `GCS_SETUP_GUIDE.md`
- **API Issues:** Check network tab in browser DevTools

---

**Status:** Ready to use
**Breaking Changes:** None
**Rollback:** Can safely ignore `gcs_url` if needed
