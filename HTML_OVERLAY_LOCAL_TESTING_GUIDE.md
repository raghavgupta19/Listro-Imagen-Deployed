# 🚀 QUICK START: Testing HTML Overlay Locally

## ✅ Setup Complete!

Your local environment is now configured to render infographics WITH text overlays using HTML/Playwright.

---

## 🧪 Testing the Setup

### Test 1: Verify All Systems

```bash
cd backend
source .venv/bin/activate

python -c "
from config import USE_HTML_OVERLAY
from ai.image_generator import HTML_OVERLAY_AVAILABLE
print(f'✅ HTML_OVERLAY_AVAILABLE = {HTML_OVERLAY_AVAILABLE}')
print(f'✅ USE_HTML_OVERLAY config = {USE_HTML_OVERLAY}')
"
```

Expected output:
```
✅ HTML_OVERLAY_AVAILABLE = True
✅ USE_HTML_OVERLAY config = True
```

### Test 2: Run Backend Server

```bash
cd backend
source .venv/bin/activate
python app.py
```

Look for these startup messages:
```
✅ HTML OVERLAY MODULE SUCCESSFULLY IMPORTED - Playwright rendering ENABLED
✅ CONFIG LOADED - USE_HTML_OVERLAY=True
 * Running on http://0.0.0.0:7001
```

If you see ❌ instead of ✅, the HTML overlay is not enabled.

### Test 3: Generate an Image with Text

While the backend is running, in a new terminal:

```bash
# Test with a use_cases infographic
curl -X POST http://localhost:7001/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "infographic_type": "use_cases",
    "product": "Premium Skincare Cleanser",
    "headline": "Why Our Cleanser is Different",
    "bullets": [
      "Gentle on sensitive skin with probiotics",
      "Removes makeup and impurities in one step",
      "pH-balanced formula respects skin barrier",
      "Dermatologist-tested and approved"
    ]
  }' > response.json

cat response.json | jq '.image_url'
```

### Test 4: Check Backend Logs

When generating an image, you should see logs like:

```
🎭 HTML Overlay Mode: ENABLED ✨
🚀 Using HTML/Playwright rendering approach
🎬 Rendering HTML to PNG using Playwright
✅ HTML overlay applied - Final dimensions: (2000, 2000)
```

If you see `DISABLED (using PIL)` instead, the HTML overlay is NOT working.

---

## 📝 Understanding the Log Messages

### When HTML Overlay IS Working ✨

```log
🧠 Analyzing image layout — strict non-overlap split
🎭 Using template: infographic_template.html
💻 Using generate_infographic() with Playwright
🎬 Rendering HTML to PNG using Playwright
   Viewport: 2000x2000
✅ PNG saved to: /tmp/.../output.png
✅ HTML overlay applied - Final dimensions: (2000, 2000)
```

**Outcome:** Image has **TEXT with formatting, colors, icons**

### When HTML Overlay FAILS (Falls back to PIL)

```log
🎭 HTML Overlay Mode: DISABLED (using PIL)
🎨 Using legacy PIL-based overlay rendering
```

**Outcome:** Image has **NO TEXT** - looks like clean background only

---

## 🔍 Common Issues & Fixes

### Issue 1: "ModuleNotFoundError: No module named 'playwright'"

**Cause:** Playwright package not installed

**Fix:**
```bash
cd backend
source .venv/bin/activate
pip install playwright
python -m playwright install chromium
```

### Issue 2: "Playwright browser failed to launch"

**Cause:** Missing system libraries

**Fix (Linux):**
```bash
sudo apt-get install -y \
  libglib2.0-0 \
  libx11-6 \
  libx11-xcb1 \
  libxcb1 \
  libxrandr2 \
  libatk1.0-0 \
  libatk-bridge2.0-0 \
  libcups2 \
  libxkbcommon0 \
  libxcomposite1 \
  libxdamage1 \
  libxfixes3 \
  libxrandr2 \
  libpango-1.0-0 \
  libpangocairo-1.0-0 \
  libgdk-pixbuf-2.0-0 \
  libgtk-3-0
```

### Issue 3: "HTML_OVERLAY_AVAILABLE = False" despite USE_HTML_OVERLAY=True

**Cause:** An import error is preventing the HTML module from loading

**Debug:**
```bash
cd backend
source .venv/bin/activate
python -c "
try:
    from html_overlay_wrapper import apply_html_overlay
    print('✅ HTML overlay imported')
except ImportError as e:
    print(f'❌ Import failed: {e}')
    import traceback
    traceback.print_exc()
"
```

### Issue 4: Text renders but looks blurry/pixelated

**Cause:** Viewport size mismatch

**Check:** `backend/generate_infographic.py` line ~130
```python
viewport = (2000, 2000)  # Should match HTML canvas size
```

### Issue 5: Text appears in wrong position

**Cause:** CSS layout zone incorrect

**Check:** `backend/templates/infographic_template.html` CSS
- Ensure `.panel` has proper `left`, `top`, `width`, `height` values
- Check `layout_orientation` is set correctly (vertical or horizontal)

---

## 📊 Data Flow (Understanding What Happens)

### Step 1: You Send Request
```json
{
  "infographic_type": "use_cases",
  "headline": "Main Title",
  "bullets": ["Point 1", "Point 2"]
}
```

### Step 2: Backend Generates AI Image
```
Gemini AI generates background image with product
↓
PIL loads the generated image
```

### Step 3: Decide: HTML or PIL?
```
Check: USE_HTML_OVERLAY=true AND HTML_OVERLAY_AVAILABLE=true?
├─ YES → Use HTML/Playwright rendering ✨
│  └─ apply_html_overlay() called
│     └─ Jinja2 fills HTML template with your text
│     └─ Playwright launches browser
│     └─ Browser renders HTML to PNG
│     └─ PNG returned with TEXT overlaid
│
└─ NO → Use PIL rendering ⚠️
   └─ Returns image without text
```

### Step 4: Return Image to Frontend
```
Image saved to GCS
Metadata logged to BigQuery
Direct URL returned to frontend
Frontend displays image
```

---

## 🎯 Testing Specific Infographic Types

Each type has a different template and text layout:

### Use Cases
```bash
curl -X POST http://localhost:7001/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "infographic_type": "use_cases",
    "headline": "Perfect For",
    "bullets": ["Oily skin", "Acne-prone skin", "Texture concerns"]
  }'
```

### Key Ingredients
```bash
curl -X POST http://localhost:7001/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "infographic_type": "key_ingredients",
    "headline": "Active Ingredients",
    "bullets": ["Salicylic Acid 0.5%", "Glycolic Acid", "Green Tea Extract"]
  }'
```

### Relevance Stats
```bash
curl -X POST http://localhost:7001/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "infographic_type": "relevance_stats",
    "headline": "Effectiveness",
    "bullets": ["98% Cleansing Power", "Hypoallergenic Formula", "Cruelty-Free"]
  }'
```

### Marketing Quotes
```bash
curl -X POST http://localhost:7001/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "infographic_type": "marketing_quotes",
    "headline": "What Customers Say",
    "bullets": ["Best cleanser ever!", "My skin feels amazing", "Worth every penny"]
  }'
```

### Comparison
```bash
curl -X POST http://localhost:7001/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "infographic_type": "comparison",
    "headline": "Why Choose Us",
    "bullets": ["No harsh chemicals", "Affordable price", "Fast results", "Trusted brand"]
  }'
```

---

## 🛠️ Advanced Debugging

### Enable Verbose Logging

Edit `backend/app.py`:
```python
import logging
logging.basicConfig(level=logging.DEBUG)  # Change from INFO to DEBUG
```

This shows detailed logs for every step of HTML rendering.

### Check HTML File Generated

The HTML file is created in a temp directory and deleted after rendering. To keep it for inspection:

Edit `backend/html_overlay_wrapper.py` line ~45:
```python
# Before: with tempfile.TemporaryDirectory() as temp_dir:
# After (for debugging):
import tempfile
temp_dir = tempfile.mkdtemp(prefix="infographic_debug_")
print(f"DEBUG: HTML saved to {temp_dir}/infographic.html")
# Don't delete the temp dir

# Then you can view:
cat /tmp/infographic_debug_xxx/infographic.html
```

Open that HTML in a browser to see if it renders correctly.

### Monitor Playwright Browser

Add to `backend/generate_infographic.py` line ~393:
```python
browser = await p.chromium.launch(headless=True, args=['--disable-dev-shm-usage'])
# headless=False to see the browser window
```

---

## ✨ What Success Looks Like

✅ **Before Fix:**
- Image file downloaded
- NO text visible
- Log shows: "HTML overlay generation failed" or "DISABLED (using PIL)"

✅ **After Fix:**
- Image file downloaded
- TEXT clearly visible with proper formatting
- Log shows: "✅ HTML overlay applied - Final dimensions: (2000, 2000)"
- Headline appears in large font
- Bullets appear in smaller font with colors/icons
- Background visible behind frosted glass panel

---

## 📞 Quick Support Checklist

Before debugging further, verify:

- [ ] Backend is running with `python app.py`
- [ ] Startup logs show `HTML_OVERLAY_AVAILABLE = True`
- [ ] Logs show `USE_HTML_OVERLAY = True`
- [ ] Virtual environment is activated (`source .venv/bin/activate`)
- [ ] You ran `python -m playwright install chromium`
- [ ] `.env` file has `USE_HTML_OVERLAY=true` line
- [ ] No "ModuleNotFoundError" messages in startup logs
- [ ] No "browser failed to launch" errors

If all above are ✅ but text still doesn't appear, check the detailed error message in logs for specific issues.

---

