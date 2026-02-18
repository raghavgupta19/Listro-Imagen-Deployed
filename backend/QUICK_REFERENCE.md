# 🎨 Overlay System - Quick Reference

## 🚀 One-Line Import

```python
from utils import apply_infographic_overlay
```

## 📝 Basic Usage

```python
result = apply_infographic_overlay(
    base_image,      # PIL Image
    'use_cases',     # Type
    overlay_data,    # Data dict
    theme           # Colors
)
```

## 🎯 5 Infographic Types

### 1. Use Cases / Benefits
```python
data = {
    'heading': 'Benefits',
    'use_cases': ['Item 1', 'Item 2'],
    'icons': ['sparkle', 'leaf']
}
```

### 2. Key Ingredients
```python
data = {
    'heading': 'Ingredients',
    'ingredients': ['Vitamin C', 'Retinol'],
    'icons': ['sun', 'sparkle']
}
```

### 3. Statistics
```python
data = {
    'stats': [
        {'value': '92%', 'label': 'Satisfaction'},
        {'value': '10M+', 'label': 'Sold'}
    ]
}
```

### 4. Quote
```python
data = {
    'quote': 'Transform your skin',
    'author': 'Dr. Smith'
}
```

### 5. Comparison
```python
data = {
    'left': {'title': 'Before', 'points': ['...']},
    'right': {'title': 'After', 'points': ['...']}
}
```

## 🎨 Theme

```python
theme = {
    'accent_color': (255, 107, 107),  # RGB
    'text_color': (255, 255, 255)
}
```

## 🔧 Optional: Layout Hints

```python
image_specs = {
    'preferred_zone': 'right'  # left/right/top/bottom
}
```

## 🎭 Optional: Effects

```python
effects = {
    'gradient': True,
    'blur': True,
    'vignette': True,
    'particles': False
}
```

## 📦 Available Icons

```
leaf, drop, sparkle, sun, shield,
clock, checkmark, heart, recycle
```

## 🔗 Full Docs

- **Usage:** `OVERLAY_SYSTEM_README.md`
- **Setup:** `INSTALLATION_GUIDE.md`
- **Architecture:** `ARCHITECTURE.md`
- **Demo:** `python3 demo_overlay_system.py`

## ⚡ Complete Example

```python
from utils import apply_infographic_overlay
from PIL import Image

# Load image
base = Image.open('product.jpg')

# Define overlay
data = {
    'heading': 'Top Benefits',
    'use_cases': [
        'Natural ingredients',
        'Clinically tested',
        'Fast results'
    ],
    'icons': ['leaf', 'shield', 'sparkle']
}

theme = {
    'accent_color': (76, 175, 80),
    'text_color': (255, 255, 255)
}

# Apply
result = apply_infographic_overlay(
    base, 'use_cases', data, theme
)

# Save
result.save('output.jpg', quality=95)
```

## 🆘 Troubleshooting

```bash
# Check installation
python3 verify_installation.py

# Run demo
python3 demo_overlay_system.py

# Install dependencies
pip3 install opencv-python numpy cairosvg
```

## 📏 Design Specs

- Heading: 32-48px (Montserrat Bold)
- Body: 20-24px (Montserrat Regular)
- Padding: 40px default
- Shadows: 2-3px offset
- Border radius: 15-20px

---

**Quick start: Run `python3 demo_overlay_system.py`**
