# 🔍 INFOGRAPHIC TEXT RENDERING DIAGNOSIS & FIX

**Status:** ✅ Root cause identified - Missing Playwright installation

---

## 🎯 THE PROBLEM YOU'RE FACING

Your images are rendering **WITHOUT TEXT** even though:
- ✅ USE_HTML_OVERLAY=true is set in config
- ✅ The HTML template system is implemented
- ✅ You see "Using HTML/Playwright rendering approach" in logs

But text doesn't appear on the final images.

---

## 🚨 ROOT CAUSE (VERIFIED)

### Issue #1: Playwright Not Installed ⛔ **THIS IS THE CRITICAL ONE**

When you start the backend, Python tries to import from `generate_infographic.py`:
```python
from playwright.async_api import async_playwright  # Line 25
```

**Result:** Import fails → `HTML_OVERLAY_AVAILABLE = False`

Even though `USE_HTML_OVERLAY=true` in config, the system falls back to PIL rendering because Playwright is missing.

**Evidence:**
```bash
$ python -c "import playwright"
ModuleNotFoundError: No module named 'playwright'
```

### Issue #2: Missing Backend Dependencies

Your `.venv` exists but has **NO packages installed**. The README requires:
```bash
cd backend
pip install -r requirements.txt
python -m playwright install chromium
```

**Packages needed:** PIL, numpy, cv2, playwright, jinja2, etc.

### Issue #3: `.env` File Config

Your `backend/.env` is missing the HTML overlay flag:
```env
# Current .env
PORT=7000
GOOGLE_SHEET_ID=...
# Missing: USE_HTML_OVERLAY=true
```

---

## 📊 HOW THE HTML OVERLAY SYSTEM WORKS (Flow Chart)

```
User Request
    ↓
[ai/image_generator.py] Checks:
    ├─ Line 39: Import USE_HTML_OVERLAY from config ✅
    ├─ Line 31: Try import apply_html_overlay from html_overlay_wrapper
    │   └─ Line 25 in generate_infographic.py: from playwright.async_api import async_playwright
    │       └─ ❌ FAILS HERE if playwright not installed
    │       └─ Sets HTML_OVERLAY_AVAILABLE = False
    │
    ├─ Line 747: use_html = USE_HTML_OVERLAY AND HTML_OVERLAY_AVAILABLE
    │   └─ If BOTH true → Use HTML/Playwright rendering ✨
    │   └─ If either false → Fall back to PIL overlay (no text)
    │
    ├─ If HTML rendering:
    │   ├─ html_overlay_wrapper.py calls generate_infographic()
    │   ├─ generate_infographic.py Line 393: asyncio.run(render_html_to_png())
    │   ├─ Playwright launches Chromium browser
    │   ├─ Browser loads HTML template with text
    │   ├─ Browser renders to PNG screenshot
    │   └─ Returns PNG with text overlay
    │
    └─ If PIL fallback:
        └─ ⚠️ Returns image with NO text (what you're seeing)
```

---

## ✅ SOLUTION: LOCAL SETUP FOR TESTING

### Step 1: Activate Virtual Environment

```bash
cd /home/raghavgupta/Listro-Imagen-Deployed
source backend/.venv/bin/activate
```

### Step 2: Install All Dependencies

```bash
cd backend
pip install -r requirements.txt
```

**This installs:**
- playwright==1.40.0 ← The critical missing piece
- Pillow, numpy, opencv, jinja2, etc.

### Step 3: Install Playwright Browsers

```bash
python -m playwright install chromium
```

This downloads the Chromium binary that Playwright uses. **CRITICAL - without this, Playwright can't launch the browser.**

Expected output:
```
Downloading Chromium 123.0.6312.86 (linux)...
████████████████████████████████████ 100%
Chromium 123.0.6312.86 (linux) downloaded to /home/user/.cache/ms-playwright/chromium-1234/chrome-linux
```

### Step 4: Update `.env` File

Edit `backend/.env`:
```env
PORT=7000
GOOGLE_SHEET_ID=1tpM-uO3dG-YmvK2uHBYiZaIXsrkEhJP1pxZC-WRoguo
USE_HTML_OVERLAY=true
```

### Step 5: Test the Setup

```bash
cd backend
python -c "
print('Testing setup...')
print('1. Testing config:')
from config import USE_HTML_OVERLAY
print(f'   ✅ USE_HTML_OVERLAY = {USE_HTML_OVERLAY}')

print('2. Testing imports:')
import numpy, cv2, jinja2, playwright
print(f'   ✅ numpy: {numpy.__version__}')
print(f'   ✅ cv2: {cv2.__version__}')
print(f'   ✅ jinja2: {jinja2.__version__}')
print(f'   ✅ playwright: {playwright.__version__}')

print('3. Testing HTML overlay availability:')
from ai.image_generator import HTML_OVERLAY_AVAILABLE
print(f'   ✅ HTML_OVERLAY_AVAILABLE = {HTML_OVERLAY_AVAILABLE}')

print('\n🎉 All dependencies installed correctly!')
"
```

Expected output:
```
Testing setup...
1. Testing config:
   ✅ USE_HTML_OVERLAY = True
2. Testing imports:
   ✅ numpy: 1.24.3
   ✅ cv2: 4.8.1
   ✅ jinja2: 3.1.2
   ✅ playwright: 1.40.0
3. Testing HTML overlay availability:
   ✅ HTML_OVERLAY_AVAILABLE = True

🎉 All dependencies installed correctly!
```

### Step 6: Run Backend Locally

```bash
cd backend
python app.py
```

Look for these lines in the startup logs:
```
✅ HTML OVERLAY MODULE SUCCESSFULLY IMPORTED - Playwright rendering ENABLED
✅ CONFIG LOADED - USE_HTML_OVERLAY=True
Starting backend on http://localhost:7001 (USE_HTML_OVERLAY=true)
```

### Step 7: Test Image Generation

Send a POST request to your local backend:
```bash
curl -X POST http://localhost:7001/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "infographic_type": "use_cases",
    "headline": "Test Headline",
    "bullets": ["Point 1", "Point 2", "Point 3"]
  }'
```

Check the logs for:
```
🚀 Using HTML/Playwright rendering approach
🎬 Rendering HTML to PNG using Playwright
✅ HTML overlay applied successfully
```

---

## 🧪 DIAGNOSTIC TEST SCRIPT

Run this to verify the HTML overlay is working:

```bash
cd backend
python test_html_overlay.py
```

It tests:
1. Playwright installation
2. Browser launch capability
3. HTML rendering pipeline
4. Output PNG generation

---

## ⚠️ PRODUCTION vs. LOCAL

| Factor | Local Development | Production (Cloud Run) |
|--------|-------------------|------------------------|
| `USE_HTML_OVERLAY` | `true` | `false` |
| Playwright installed | ✅ Yes (required) | ❌ No (not installed) |
| Rendering mode | HTML/Playwright ✨ | PIL fallback |
| Text on images | ✅ Yes (with proper text) | ⚠️ No text (PIL can't render complex layouts) |

Production doesn't use HTML overlay because:
- Dockerfile.python Line 40: `ENV USE_HTML_OVERLAY=false`
- Playwright requires ~200MB+ binaries
- Cloud Run has container size limits
- deploy.sh Line 132: Sets `USE_HTML_OVERLAY=false` on Cloud Run

**This is intentional** - the production system uses PIL rendering which creates images without text. To get text on production images, you'd need to either:
1. Install Playwright in production (increases Docker image size)
2. Migrate to a different rendering service
3. Pre-render overlays at build time

---

## 🔧 QUICK FIX SUMMARY

```bash
# 1. Activate virtual environment
source backend/.venv/bin/activate

# 2. Install missing dependencies
cd backend && pip install -r requirements.txt

# 3. Install Playwright browsers
python -m playwright install chromium

# 4. Verify setup
python -c "from ai.image_generator import HTML_OVERLAY_AVAILABLE; print(f'HTML_OVERLAY_AVAILABLE = {HTML_OVERLAY_AVAILABLE}')"

# 5. Run backend
python app.py
```

---

## 🎨 WHAT TEXT RENDERING LOOKS LIKE

When HTML overlay is **WORKING** ✨:
- Playwright browser launches
- HTML template renders with your text
- Browser takes screenshot
- Result: Clean PNG with formatted text, icons, colors

When it **FAILS** and falls back to PIL:
- No text appears
- Image looks like clean background only
- Log shows: "falling back to PIL overlay rendering"

---

## 📝 KEY FILES TO UNDERSTAND

| File | Purpose | Line Number |
|------|---------|-------------|
| `backend/config.py` | Reads `USE_HTML_OVERLAY` env var | Line 21 |
| `backend/.env` | Environment variables | Add `USE_HTML_OVERLAY=true` |
| `backend/ai/image_generator.py` | Decides HTML vs PIL | Line 747 |
| `backend/generate_infographic.py` | Playwright rendering | Lines 393-404 |
| `backend/html_overlay_wrapper.py` | HTML template wrapper | Line 137 (error handling) |
| `backend/templates/infographic_template.html` | HTML/CSS for text layout | — |

---

## ✨ NEXT STEPS

1. **Complete the fix above** (activate venv → install requirements → install browser)
2. **Test locally** to confirm text appears on images
3. **Check logs** for any "❌ HTML overlay generation failed" errors
4. **Once working locally**, commit your changes
5. **For production:** Decide if you want to enable Playwright (larger Docker image) or stick with PIL rendering

---

## 🆘 TROUBLESHOOTING

### Issue: "ModuleNotFoundError: No module named 'playwright'"
**Fix:** `python -m playwright install chromium`

### Issue: "HTMLoverlayavailable = False" despite USE_HTML_OVERLAY=True
**Fix:** Missing Playwright installation or import error. Check logs for import exceptions.

### Issue: Playwright browser fails to launch
**Fix:** Missing system dependencies. On Linux:
```bash
sudo apt-get install libglib2.0-0 libx11-6 libx11-xcb1 libxcb1 libxrandr2 libatk1.0-0 libgtk-3-0
```

### Issue: Text renders but looks wrong
**Check:**
- Template file: `backend/templates/infographic_template.html`
- CSS layout: Check `--text-zone` positioning
- Font loading: Montserrat font is loaded from Google Fonts

---

