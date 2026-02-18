# Overlay System Architecture Diagram

## High-Level Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    USER REQUEST                                 │
│  "Generate product image with benefits overlay"                │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                  EXISTING BACKEND                               │
│  • Receive request with product data                            │
│  • Extract prompt for Gemini                                    │
│  • Extract overlay requirements                                 │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                  GEMINI AI (Image Generation)                   │
│  ⚠️ Prompt: "Generate premium product scene. NO TEXT."         │
│  → Returns: Clean product image (1024x1024)                     │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│            NEW: OVERLAY RENDERER SYSTEM                         │
│  Entry Point: utils/overlay_renderer.py                        │
│                                                                  │
│  Input:                                                         │
│    • base_image (PIL Image from Gemini)                        │
│    • overlay_type ('use_cases', 'statistics', etc.)            │
│    • overlay_data (heading, bullets, icons, etc.)              │
│    • theme (colors)                                            │
│    • image_specs (optional zone hints)                         │
│    • effects (blur, gradient, vignette)                        │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
         ┌───────────────────┴───────────────────┐
         │                                       │
         ▼                                       ▼
┌──────────────────┐                  ┌──────────────────┐
│  OPENCV EFFECTS  │                  │  ZONE DETECTION  │
│  (Pre-render)    │                  │                  │
├──────────────────┤                  ├──────────────────┤
│ • Gradient       │                  │ • Edge analysis  │
│ • Blur zone      │                  │ • Variance calc  │
│ • Vignette       │                  │ • Best zone      │
│ • Particles      │                  │ • Safe region    │
└────────┬─────────┘                  └────────┬─────────┘
         │                                     │
         └────────────┬────────────────────────┘
                      │
                      ▼
         ┌────────────────────────┐
         │ INFOGRAPHIC RENDERER   │
         │ (Type-specific logic)  │
         └────────────┬───────────┘
                      │
         ┌────────────┴────────────┐
         │                         │
         ▼                         ▼
┌─────────────────┐      ┌─────────────────┐
│ UseCasesRenderer│      │ StatisticsRenderer
│ KeyIngredients  │      │ QuoteRenderer   │
│ ComparisonRend. │      │                 │
└────────┬────────┘      └────────┬────────┘
         │                        │
         └───────────┬────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │   LAYOUT ENGINE       │
         │  (Dynamic positioning)│
         ├───────────────────────┤
         │ • arrange_heading_    │
         │   and_bullets()       │
         │ • arrange_stat_cards()│
         │ • arrange_quote()     │
         │ • arrange_comparison()│
         └────────────┬──────────┘
                      │
         ┌────────────┴────────────┐
         │                         │
         ▼                         ▼
┌──────────────────┐    ┌──────────────────┐
│ TYPOGRAPHY ENGINE│    │  ICON MANAGER    │
├──────────────────┤    ├──────────────────┤
│ • Load fonts     │    │ • Load SVG       │
│ • Wrap text      │    │ • Convert PNG    │
│ • Scale to fit   │    │ • Tint color     │
│ • Render heading │    │ • Badge style    │
│ • Render bullets │    │ • Cache icons    │
│ • Render quote   │    │                  │
│ • Render stats   │    │                  │
│ • Drop shadows   │    │                  │
└────────┬─────────┘    └────────┬─────────┘
         │                       │
         └──────────┬────────────┘
                    │
                    ▼
         ┌──────────────────────┐
         │  FINAL IMAGE         │
         │  (with overlay)      │
         │                      │
         │  ✓ Perfect text      │
         │  ✓ Professional look │
         │  ✓ Dynamic layout    │
         └──────────┬───────────┘
                    │
                    ▼
         ┌──────────────────────┐
         │  RETURN TO BACKEND   │
         │  • Save to disk      │
         │  • Return URL        │
         └──────────────────────┘
```

## Module Dependencies

```
overlay_renderer.py
    ├── imports cv2 (OpenCV)
    ├── imports numpy
    ├── imports PIL
    ├── imports infographic_types
    └── imports zone_detector

infographic_types.py
    ├── imports layout_engine
    └── imports zone_detector

layout_engine.py
    ├── imports typography
    └── imports icon_manager

typography.py
    ├── imports PIL (Image, ImageDraw, ImageFont)
    └── imports os (for font loading)

icon_manager.py
    ├── imports PIL
    ├── imports cairosvg (optional)
    └── imports os

zone_detector.py
    ├── imports cv2
    └── imports numpy
```

## Data Flow Example: Use Cases Type

```
1. User Request
   └─> overlay_data = {
         'heading': 'Top Benefits',
         'use_cases': ['Benefit 1', 'Benefit 2', 'Benefit 3'],
         'icons': ['sparkle', 'leaf', 'shield']
       }

2. Overlay Renderer Entry
   └─> Loads base_image (PIL Image)
   └─> Applies OpenCV effects (blur, gradient)

3. Zone Detection
   └─> Analyzes image → Returns (x1, y1, x2, y2)
   └─> Example: (512, 0, 1024, 1024) = right half

4. Infographic Type Router
   └─> Selects UseCasesRenderer
   └─> Passes zone_bounds + overlay_data

5. Layout Engine
   └─> arrange_heading_and_bullets()
   └─> Calculates positions:
         • Heading at (552, 40)
         • Bullet 1 at (552, 140)
         • Bullet 2 at (552, 200)
         • Bullet 3 at (552, 260)

6. Typography Engine
   └─> render_heading('Top Benefits', ...)
         • Load Montserrat Bold 42px
         • Wrap text if needed
         • Add shadow
         • Draw to image
   └─> render_bullets(['Benefit 1', ...], ...)
         • Load Montserrat Regular 22px
         • Wrap each bullet
         • Add shadow
         • Draw to image

7. Icon Manager
   └─> get_icon('sparkle', 32)
         • Load sparkle.svg
         • Convert to PNG
         • Resize to 32x32
         • Cache
   └─> Repeat for 'leaf', 'shield'
   └─> render_icon_with_badge()
         • Draw circular badge
         • Paste icon on badge
         • Position next to text

8. Final Composite
   └─> All elements rendered on image
   └─> Return final PIL Image

9. Backend Response
   └─> Save image
   └─> Return URL to frontend
```

## Component Responsibilities

### Core Rendering Pipeline

| Component | Responsibility | Key Methods |
|-----------|---------------|-------------|
| **overlay_renderer** | Orchestration & effects | `apply_infographic_overlay()` |
| **zone_detector** | Find best text placement | `detect_best_text_zone()` |
| **infographic_types** | Type-specific logic | `render()` for each type |
| **layout_engine** | Arrange elements | `arrange_heading_and_bullets()` |
| **typography** | Text rendering | `render_heading()`, `render_bullets()` |
| **icon_manager** | Icon handling | `get_icon()`, `render_icon_with_badge()` |

### Supporting Systems

| System | Purpose |
|--------|---------|
| **Font Cache** | Avoid reloading fonts |
| **Icon Cache** | Avoid reconverting SVGs |
| **Zone Analysis** | Edge + variance computation |
| **Auto-scaling** | Fit text in available space |

## Extension Points

### Adding New Infographic Type

```python
# 1. Create new renderer in infographic_types.py
class NewTypeRenderer(InfographicRenderer):
    def render(self, image, overlay_data, theme, image_specs):
        # Your custom logic
        pass

# 2. Register in INFOGRAPHIC_RENDERERS dict
INFOGRAPHIC_RENDERERS['new_type'] = NewTypeRenderer()

# 3. Use it
result = apply_infographic_overlay(
    image,
    'new_type',
    overlay_data,
    theme
)
```

### Adding Custom Icon

```bash
# 1. Add SVG to backend/assets/icons/
cp custom_icon.svg backend/assets/icons/

# 2. Register in icon_manager.py (optional)
icon_files = {
    'custom': 'custom_icon.svg'
}

# 3. Use it
overlay_data = {
    'icons': ['custom', 'leaf', 'sparkle']
}
```

### Custom Font

```bash
# 1. Add TTF to backend/assets/fonts/
cp CustomFont-Bold.ttf backend/assets/fonts/

# 2. Register in typography.py
font_paths = {
    'custom_bold': 'CustomFont-Bold.ttf'
}

# 3. Use in code
font = self._get_font('custom_bold', 48)
```

## Performance Characteristics

| Operation | Time Complexity | Notes |
|-----------|----------------|-------|
| Zone detection | O(n²) | n = image pixels, ~50-100ms |
| Font loading | O(1) cached | First load ~10ms, cached <1ms |
| Icon conversion | O(1) cached | SVG→PNG ~20ms, cached <1ms |
| Text rendering | O(m) | m = characters, ~5-10ms |
| Layout calculation | O(k) | k = elements, <5ms |
| OpenCV effects | O(n²) | ~30-50ms for blur/gradient |
| **Total Overlay** | **~150-200ms** | For typical 1024x1024 image |

## Memory Usage

| Component | Memory |
|-----------|--------|
| Font cache (8 fonts) | ~10 MB |
| Icon cache (9 icons) | ~2 MB |
| Image buffer (1024²) | ~3 MB |
| OpenCV operations | ~5-10 MB |
| **Total Peak** | **~20-25 MB** |

## Error Handling Strategy

```
apply_infographic_overlay()
    └─> try:
          Load image
          Apply effects
          Render overlay
        except:
          Log error
          Return original image  ← Graceful degradation
```

Each module has internal try-catch with fallbacks:
- Font not found → Use system default
- Icon not found → Use fallback circle
- Zone detection fails → Use default right zone
- Text too long → Auto-scale to minimum size

## Integration Points with Existing Backend

```python
# Current flow (before overlay system):
def generate_image(request):
    prompt = build_prompt(request.data)
    image = gemini.generate(prompt)
    save(image)
    return image_url

# New flow (with overlay system):
def generate_image(request):
    # 1. Generate clean base (NO TEXT in prompt)
    base_prompt = "Generate product scene. NO TEXT."
    base_image = gemini.generate(base_prompt)
    
    # 2. Apply overlay system
    overlay_config = request.data['overlay']
    final_image = apply_infographic_overlay(
        base_image,
        overlay_config['type'],
        overlay_config['data'],
        overlay_config['theme']
    )
    
    # 3. Save and return
    save(final_image)
    return image_url
```

---

**Architecture designed for:**
- ✓ Modularity (easy to extend)
- ✓ Performance (caching, minimal overhead)
- ✓ Reliability (error handling, fallbacks)
- ✓ Maintainability (clear separation of concerns)
- ✓ Production readiness (logging, monitoring hooks)
