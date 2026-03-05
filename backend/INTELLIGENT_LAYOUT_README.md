# Intelligent 40/60 Layout System - Implementation Summary

## 🎯 What's New

The infographic generation system now uses an **intelligent 40/60 layout**:
- **40%** - Product image (automatically positioned)
- **60%** - Text overlay with headline and bullets
- **Dynamic** text color and positioning based on image analysis

## 🧠 Intelligent Features

### 1. **Automatic Layout Detection**
The system analyzes each edge (left, right, top, bottom) and automatically chooses the best position for:
- Image placement (40% of canvas)
- Text overlay (60% of canvas)
- Horizontal or vertical orientation

### 2. **Smart Text Color Selection**
- Analyzes background brightness in the text zone
- Dark backgrounds → White text
- Light backgrounds → Dark text (#1a1a1a)
- Ensures optimal contrast and readability

### 3. **Dynamic Positioning**
The algorithm evaluates:
- Edge density (fewer edges = better for text)
- Color uniformity (consistent colors = better for text)
- Brightness distribution
- Horizontal layouts preferred (1.1x score bonus for readability)

## 📐 Layout Configurations

### Horizontal Layouts (Preferred)
- **Left Image**: Image 0-40%, Text 40-100%
- **Right Image**: Text 0-60%, Image 60-100%

### Vertical Layouts
- **Top Image**: Image 0-40% height, Text 40-100% height
- **Bottom Image**: Text 0-60% height, Image 60-100% height

## 🎨 Design Features

### Text Zone Styling
- Gradient background with backdrop blur
- Glassmorphism effects
- Colored accent bar (theme color)
- Border strip on the image edge

### Bullet Items
- Large, readable icons (56x56px)
- Gradient backgrounds with theme color
- Hover effects (translateX + shadow)
- Border-left accent with theme color
- Glassmorphic cards with transparency

### Typography
- **Headline**: 96px, font-weight 900, uppercase
- **Bullets**: 32px, font-weight 600
- Dynamic text shadows based on background
- Vertical layouts use slightly smaller fonts (80px/28px)

## 🔧 Technical Implementation

### Core Functions

#### `analyze_image_layout(image_path)`
```python
# Analyzes image and returns optimal layout configuration
layout = {
    'image_zone': {'x', 'y', 'width', 'height', 'position'},
    'text_zone': {'x', 'y', 'width', 'height'},
    'text_color': 'rgb(r,g,b)',
    'background_brightness': float,
    'is_dark_background': bool,
    'layout_orientation': 'horizontal' | 'vertical',
    'layout_score': float
}
```

#### Scoring Algorithm
```python
score = 1.0 - (edge_density * 0.5 + (std_intensity / 128) * 0.3)
if horizontal_layout:
    score *= 1.1  # Prefer horizontal for better readability
```

### Template System

The HTML template dynamically adjusts:
- Flexbox direction (row/column) based on orientation
- Zone ordering (image-first or text-first)
- Text colors and shadows
- Background gradients
- Font sizes for different orientations

## 🚀 Usage

The system is **fully automatic** - no manual configuration needed!

### From UI
1. Upload product image
2. Enter headline and bullets
3. Select overlay type
4. Click "Generate"
5. System automatically:
   - Analyzes image
   - Chooses best 40/60 layout
   - Selects optimal text color
   - Positions everything dynamically

### Programmatically
```python
from generate_infographic import generate_infographic

product_data = {
    'headline': 'Premium Quality',
    'bullets': [
        {'text': 'Feature 1', 'icon_svg_path': None},
        {'text': 'Feature 2', 'icon_svg_path': None},
    ],
    'theme_color': '#FF6B9D',
    'font_family': "'Montserrat', sans-serif"
}

generate_infographic(
    image_path='background.png',
    product_data=product_data,
    output_html='output.html',
    output_png='output.png'
)
```

## 📊 Layout Analysis Output

Example console output:
```
🧠 Intelligently analyzing image layout: product.png
   Position 'left': score=1.062, edges=0.000, brightness=105.6
   Position 'right': score=1.062, edges=0.000, brightness=105.6
   Position 'top': score=0.977, edges=0.000, brightness=115.5
   Position 'bottom': score=0.981, edges=0.000, brightness=95.5
✅ Best layout: left (horizontal)
   Image zone: 800x2000px at (0, 0)
   Text zone: 1200x2000px at (800, 0)
   Text color: rgb(255, 255, 255) (brightness: 105.6)
```

## 🎯 Benefits

1. **Consistent Layout**: Always 40% image, 60% text
2. **Intelligent**: Automatically adapts to any image
3. **Readable**: Smart color selection ensures text visibility
4. **Professional**: Modern glassmorphism design
5. **Responsive**: Adapts font sizes for orientation
6. **Zero Configuration**: Works automatically

## 🔄 Backward Compatibility

- Old `detect_safe_zones()` function still exists (deprecated)
- Feature flag `USE_HTML_OVERLAY=true` must be set in `.env`
- All existing API endpoints unchanged

## 🧪 Testing

Run the test script:
```bash
cd backend
python test_40_60_layout.py
```

Output files:
- `/tmp/test_infographic_40_60.html` - HTML preview
- `/tmp/test_infographic_40_60.png` - Final rendered image

## 📝 Notes

- Horizontal layouts preferred (better reading experience)
- System analyzes 4 possible positions per image
- Scoring considers edge density, uniformity, and brightness
- Text color chosen based on average brightness of text zone
- High contrast mode support via CSS media queries

## 🌐 Live Testing

1. Navigate to http://localhost:8000
2. Upload any product image
3. Add product details
4. Generate infographic
5. System will automatically apply intelligent 40/60 layout!

---

**Status**: ✅ Implemented and tested
**Servers**: Running on ports 7001 (backend) and 8000 (frontend)
**Last Updated**: 2026-02-19
