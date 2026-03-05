# Quick Start Guide: HTML/Playwright Overlay System

## Installation (5 minutes)

```bash
cd /home/ashutoshsingh/listro-imagen/backend

# Option 1: Use automated script
./install_html_overlay.sh

# Option 2: Manual install
pip install Jinja2==3.1.2 playwright==1.40.0
playwright install chromium
```

## Enable the Feature

Add to `backend/.env`:
```
USE_HTML_OVERLAY=true
```

## Test Installation

```bash
cd /home/ashutoshsingh/listro-imagen/backend
python test_html_overlay.py
```

Expected output: All 11 tests should pass ✅

## Verify It's Working

Start your Flask app and check logs for:
```
🎭 HTML Overlay Mode: ENABLED ✨
🚀 Using HTML/Playwright rendering approach
```

## Quick Architecture

```
AI Image (Gemini) → Zone Detection (OpenCV) → HTML Generation (Jinja2) 
→ Browser Render (Playwright) → High-Res PNG
```

## Key Files

| File | Purpose |
|------|---------|
| `generate_infographic.py` | Main orchestration & zone detection |
| `templates/infographic_template.html` | HTML/CSS template |
| `html_overlay_wrapper.py` | Integration bridge to existing API |
| `config.py` | Feature flag configuration |
| `ai/image_generator.py` | Modified to support both approaches |

## Example Usage in Code

```python
from generate_infographic import generate_infographic

generate_infographic(
    image_path="background.png",
    product_data={
        'headline': "Key Benefits",
        'bullets': [
            {'text': 'Feature 1', 'icon_svg_path': ''},
            {'text': 'Feature 2', 'icon_svg_path': ''},
        ],
        'theme_color': '#e98ea1',
        'font_family': "'Montserrat', sans-serif"
    },
    output_html="output.html",
    output_png="output.png",
    viewport=(2000, 2000)
)
```

## API Usage (No Changes Required!)

Your existing API calls work exactly the same:

```javascript
POST /generate
{
  "overlay_type": "key_ingredients",
  "overlay_data": {
    "headline": "Benefits",
    "bullets": [...]
  }
}
```

The system automatically uses HTML rendering if enabled.

## Performance

- Zone Detection: ~0.3s
- HTML Generation: ~0.1s  
- Playwright Render: ~2-3s
- **Total: ~2.5-3.5s per image**

## Troubleshooting

**Playwright fails to install:**
```bash
python -m playwright install --with-deps chromium
```

**Feature not working:**
```bash
# Check logs for errors
# Verify .env has USE_HTML_OVERLAY=true
# Restart Flask app
```

**Slow performance:**
- Reduce viewport size
- Use system fonts instead of web fonts

**Fallback to old system:**
```bash
USE_HTML_OVERLAY=false
```

## Benefits vs Legacy PIL

✅ Better typography (web fonts, anti-aliasing)  
✅ Flexible layouts (CSS Grid/Flexbox)  
✅ Perfect SVG icon scaling  
✅ Glassmorphism effects  
✅ Easier to customize (just edit HTML/CSS)

⚠️ Slightly slower (~2s vs <1s)  
⚠️ Requires Playwright/Chromium (~200MB)

## Next Steps

1. ✅ Install dependencies
2. ✅ Run test script
3. ✅ Enable feature flag
4. ✅ Restart Flask app
5. ✅ Test with real API call
6. ✅ Monitor performance
7. ✅ Customize template if needed

## Support

- Full docs: `backend/HTML_OVERLAY_README.md`
- Test script: `backend/test_html_overlay.py`
- Installation: `backend/install_html_overlay.sh`

---

**Ready to go!** 🚀 Your infographics will now use beautiful HTML/CSS rendering.
