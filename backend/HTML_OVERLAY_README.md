# HTML/Playwright Infographic Generation System

## Overview

This new approach uses **HTML/CSS rendering with Playwright** instead of PIL for overlaying text and graphics on AI-generated images. This provides:

- ✨ **Superior Typography**: Web fonts, anti-aliasing, and proper text rendering
- 🎨 **Flexible Layouts**: CSS Grid/Flexbox for dynamic positioning
- 🖼️ **Better Graphics**: SVG icons with perfect scaling
- 🎯 **Smart Zone Detection**: OpenCV-based safe zone detection
- 📱 **Responsive Design**: Easy to adjust layouts for different image sizes

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     API Request (Flask)                      │
│              (/generate with overlay_data)                   │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                 AI Image Generation (Gemini)                 │
│              → Returns base background image                 │
└───────────────────────────┬─────────────────────────────────┘
                            │
                   ┌────────┴────────┐
                   │  Feature Flag   │
                   │ USE_HTML_OVERLAY│
                   └────────┬────────┘
                   ┌────────┴────────┐
                   │                 │
        ┌──────────▼────────┐  ┌────▼──────────┐
        │  HTML Rendering   │  │ Legacy PIL    │
        │   (NEW SYSTEM)    │  │  Rendering    │
        └────────┬──────────┘  └────┬──────────┘
                 │                  │
                 │                  │
        ┌────────▼──────────────────▼──────────┐
        │    generate_infographic.py            │
        │  ┌─────────────────────────────────┐  │
        │  │  1. detect_safe_zones()         │  │
        │  │     └─ OpenCV edge detection    │  │
        │  │     └─ Contrast analysis        │  │
        │  │                                 │  │
        │  │  2. generate_html()             │  │
        │  │     └─ Jinja2 templating        │  │
        │  │     └─ Embed background image   │  │
        │  │     └─ Inject text into zones   │  │
        │  │                                 │  │
        │  │  3. render_html_to_png()        │  │
        │  │     └─ Playwright headless      │  │
        │  │     └─ Chromium rendering       │  │
        │  └─────────────────────────────────┘  │
        └───────────────┬───────────────────────┘
                        │
                        ▼
        ┌──────────────────────────────┐
        │  High-Resolution PNG Output   │
        │   (with overlays applied)     │
        └──────────────────────────────┘
```

---

## Key Components

### 1. `generate_infographic.py`
Main orchestration module with three core functions:

#### `detect_safe_zones(image_path, num_zones=4)`
- Uses OpenCV to analyze image for text-safe regions
- Returns zones with coordinates, contrast scores, and recommended text colors
- Grid-based approach with edge density and intensity analysis

#### `generate_html(template_path, output_html_path, data)`
- Uses Jinja2 to render HTML template
- Embeds background image as base64 data URI
- Injects product data (headline, bullets, icons)

#### `render_html_to_png(html_path, output_png_path, viewport)`
- Launches Playwright with Chromium
- Renders HTML at specified viewport dimensions
- Captures high-resolution screenshot

### 2. `templates/infographic_template.html`
Responsive HTML template featuring:
- Background image with overlay zones
- Headline positioning in best safe zone
- Bullet points with icons distributed across zones
- Glassmorphism effects (backdrop-filter blur)
- Automatic text color selection based on background

### 3. `html_overlay_wrapper.py`
Integration bridge between existing API and new system:

#### `apply_html_overlay(base_image, overlay_data, theme_color, font_family)`
- Drop-in replacement for PIL overlay functions
- Converts PIL Image → temp file → HTML → PNG → PIL Image
- Maintains compatibility with existing API

#### `convert_overlay_data_to_html_format(overlay_type, overlay_data)`
- Normalizes different overlay data formats
- Extracts headlines, bullets, icons, and theme colors
- Supports multiple overlay types (key_ingredients, use_cases, etc.)

### 4. Integration in `ai/image_generator.py`
Modified to support both rendering approaches:
- Feature flag `USE_HTML_OVERLAY` controls which system is used
- Falls back to PIL overlay if HTML rendering unavailable
- Maintains backward compatibility

---

## Installation

### Option 1: Automated Script
```bash
cd /home/ashutoshsingh/listro-imagen/backend
./install_html_overlay.sh
```

### Option 2: Manual Installation
```bash
# Install Python dependencies
pip install Jinja2==3.1.2 playwright==1.40.0

# Install Playwright browsers
playwright install chromium
```

---

## Configuration

### Enable HTML Overlay
Add to `backend/.env`:
```bash
USE_HTML_OVERLAY=true
```

Or set environment variable:
```bash
export USE_HTML_OVERLAY=true
```

### Disable HTML Overlay (Use Legacy PIL)
```bash
USE_HTML_OVERLAY=false
```

---

## Usage

### API Usage (Unchanged)
The existing API endpoints remain the same. Simply send requests as before:

```javascript
POST /generate
{
  "infographic_type": 1,
  "overlay_type": "key_ingredients",
  "overlay_data": {
    "headline": "Key Benefits",
    "bullets": [
      {
        "text": "Resurfaces & controls sebum",
        "icon_svg_path": "backend/assets/icons/sebum.svg"
      },
      // ... more bullets
    ]
  },
  "theme_color": "#e98ea1",
  "font_type": "Montserrat"
  // ... other params
}
```

### Standalone Testing
Test the HTML rendering system directly:

```python
from generate_infographic import generate_infographic

product_data = {
    'headline': "Key Benefits",
    'bullets': [
        {
            'text': 'Resurfaces & controls sebum in oily, acne-prone skin.',
            'icon_svg_path': 'backend/assets/icons/sebum.svg'
        },
        # ... more bullets
    ],
    'theme_color': '#e98ea1',
    'font_family': "'Montserrat', sans-serif"
}

generate_infographic(
    image_path="ai_generated_background.png",
    product_data=product_data,
    output_html="output_infographic.html",
    output_png="final_infographic.png",
    viewport=(2000, 2000)
)
```

---

## Safe Zone Detection Algorithm

The zone detection works as follows:

1. **Load Image**: Read background image with OpenCV
2. **Preprocess**: Convert to grayscale, apply Gaussian blur
3. **Edge Detection**: Use Canny edge detector
4. **Grid Analysis**: Divide image into 3×3 grid (9 zones)
5. **Score Zones**:
   - Calculate edge density (fewer edges = better)
   - Calculate intensity variation (lower std = more uniform)
   - Combine into contrast score (0-1, higher = better)
6. **Text Color Selection**: Dark bg → white text, Light bg → black text
7. **Return Best Zones**: Sort by score, return top N zones

---

## HTML Template Features

### Glassmorphism Effect
```css
backdrop-filter: blur(5px);
background: rgba(255, 255, 255, 0.15);
border-radius: 20px;
box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
```

### Dynamic Zone Positioning
Zones are absolutely positioned using coordinates from zone detection:
```html
<div class="text-zone" style="
    left: {{ zone.x }}px;
    top: {{ zone.y }}px;
    width: {{ zone.width }}px;
    height: {{ zone.height }}px;
">
```

### Responsive Typography
Font sizes automatically adjust based on zone dimensions and viewport.

### SVG Icon Support
Icons are embedded inline for perfect scaling:
```html
<div class="bullet-icon">
    {{ bullet.icon_svg_content|safe }}
</div>
```

---

## Comparison: HTML vs PIL Overlay

| Feature | HTML/Playwright | PIL (Legacy) |
|---------|----------------|--------------|
| **Text Rendering** | Web fonts, subpixel anti-aliasing | Basic font rendering |
| **Layout Flexibility** | CSS Grid/Flexbox | Manual positioning |
| **Icon Support** | Native SVG scaling | Requires rasterization |
| **Text Wrapping** | Automatic CSS word-wrap | Manual calculation |
| **Effects** | CSS filters, shadows, blur | Limited PIL filters |
| **Performance** | ~2-3s per image | ~0.5-1s per image |
| **Dependencies** | Playwright, Chromium (~200MB) | PIL only |
| **Output Quality** | Excellent typography | Good but basic |

---

## Troubleshooting

### Playwright Installation Issues
```bash
# If playwright install fails, try:
python -m playwright install chromium

# Or with system dependencies:
python -m playwright install --with-deps chromium
```

### Font Loading Issues
Ensure Google Fonts are accessible or use local fonts by modifying the template:
```html
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700;800&display=swap" rel="stylesheet">
```

### Zone Detection Not Working
- Ensure OpenCV is properly installed: `pip install opencv-python`
- Check image path is correct
- Verify image is readable (not corrupted)

### HTML Not Rendering Properly
- Check browser logs in Playwright
- Verify template syntax with Jinja2
- Test HTML file manually in browser

---

## Performance Optimization

### Tips for Faster Rendering:
1. **Reduce Viewport Size**: Use smaller dimensions if high-res not needed
2. **Simplify HTML**: Remove complex CSS effects
3. **Cache Fonts**: Use system fonts instead of web fonts
4. **Parallel Processing**: Process multiple images concurrently

### Benchmarks (approximate):
- Zone Detection: ~0.3s
- HTML Generation: ~0.1s
- Playwright Rendering: ~2-3s
- **Total: ~2.5-3.5s per image**

---

## Future Enhancements

Potential improvements:
- [ ] GPU-accelerated zone detection
- [ ] ML-based text placement (using YOLO or Segment Anything)
- [ ] Multi-language font support
- [ ] Animation support for GIF/video outputs
- [ ] A/B testing different layouts
- [ ] Template marketplace with custom designs

---

## Rollback Plan

If issues occur, disable HTML overlay:
```bash
# In backend/.env
USE_HTML_OVERLAY=false
```

The system will automatically fall back to PIL-based overlay rendering.

---

## Testing Checklist

- [ ] Install dependencies successfully
- [ ] Playwright browsers installed
- [ ] Zone detection works on sample images
- [ ] HTML template renders correctly
- [ ] API integration produces expected output
- [ ] Performance is acceptable
- [ ] Fallback to PIL works if HTML disabled

---

## Support

For issues or questions:
1. Check logs for detailed error messages
2. Test standalone script (`generate_infographic.py`)
3. Verify all dependencies installed
4. Try disabling and re-enabling feature flag

---

## License & Credits

This implementation uses:
- **Playwright** for browser automation (Apache 2.0)
- **Jinja2** for templating (BSD-3-Clause)
- **OpenCV** for image processing (Apache 2.0)

Built for Listro Imagen e-commerce infographic generation system.
