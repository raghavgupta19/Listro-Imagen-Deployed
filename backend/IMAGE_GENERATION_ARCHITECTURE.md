# Listro Imagen - Image Generation Backend Architecture

## 🏗️ Architecture Overview

This is a **scalable, modular Python backend** for AI-powered product infographic generation.

```
backend/
├── core/                    # Core engines and utilities
│   ├── ai_engine.py        # AI model integration
│   ├── prompt_builder.py   # Prompt construction
│   ├── overlay_engine.py   # Text/graphics overlay
│   └── utils.py            # Image processing utilities
│
├── infographic_types/       # 5 infographic generators
│   ├── use_cases.py        # Infographic-1: Use Cases/Benefits
│   ├── key_ingredients.py  # Infographic-2: Key Ingredients/USP
│   ├── relevance_stats.py  # Infographic-3: Relevance/Statistics
│   ├── marketing_quotes.py # Infographic-4: Marketing Quotes
│   └── comparison.py       # Infographic-5: Comparison
│
├── categories/             # Category-specific handlers
│   ├── default.py         # Default fallback
│   ├── beauty.py          # Beauty & Personal Care
│   ├── electronics.py     # Electronics & Tech
│   ├── fashion.py         # Fashion & Apparel
│   ├── home_kitchen.py    # Home & Kitchen
│   └── sports.py          # Sports & Fitness
│
├── routes/                # API routes
│   ├── generate_router.py # Image generation endpoints
│   └── auth_router.py     # Authentication
│
└── main.py               # Flask application entry point
```

## 🚀 Key Features

### 1. **Modular Infographic Types**
Each infographic type has its own handler with:
- Custom prompt generation
- Type-specific overlays
- Layout templates

### 2. **Intelligent Category Detection**
Automatically detects product category from attributes:
- Beauty products → Luxurious, soft lighting
- Electronics → Sleek, modern aesthetic
- Fashion → Lifestyle, trendy style
- Home & Kitchen → Warm, practical setting
- Sports → Dynamic, energetic mood

### 3. **Scalable Architecture**
- Easy to add new infographic types
- Easy to add new categories
- Separation of concerns
- Reusable components

### 4. **AI Engine Abstraction**
Supports multiple AI providers:
- OpenAI DALL-E
- Stability AI
- Midjourney
- Others (pluggable)

## 📡 API Endpoints

### Generate Single Infographic
```bash
POST /api/generate/:type
```

**Types:** `use_cases`, `key_ingredients`, `relevance_stats`, `marketing_quotes`, `comparison`

**Request Body:**
```json
{
  "attributes": {
    "subcategory": "Kitchen Tools",
    "product": "Chef Knife",
    "quote": "Precision in every cut",
    "use_case": "Professional cooking",
    "benefits": "Sharp, durable, ergonomic",
    "key_ingredients": "High-carbon steel",
    "relevance_stats": "95% chef recommended"
  },
  "theme": {
    "gender": "male",
    "environment": "modern-kitchen",
    "background_effect": "soft-light",
    "action": "chopping",
    "font_type": "poppins",
    "font_color": "#000000"
  },
  "image_specs": {
    "dimensions": "1000x1000",
    "max_size": "10 MB",
    "dpi": "300 DPI"
  },
  "input_images": ["base64..."],
  "inspirational_images": ["base64..."],
  "inspirational_tags": "modern, clean, professional"
}
```

**Response:**
```json
{
  "success": true,
  "image": "base64_encoded_image",
  "metadata": {
    "type": "use_cases",
    "category": "HomeKitchenCategory",
    "dimensions": "1000x1000",
    "prompt_used": "..."
  }
}
```

### Generate Batch (All 5 Variations)
```bash
POST /api/generate/batch
```

## 🛠️ Setup & Installation

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment
Create `.env` file:
```env
FLASK_ENV=development
IMAGE_GEN_PORT=5001
OPENAI_API_KEY=your_key_here
```

### 3. Run the Server
```bash
python main.py
```

Server runs on `http://localhost:5001`

## 🔧 How It Works

### Flow Diagram
```
Request → Route Handler
    ↓
Detect Category (beauty, electronics, etc.)
    ↓
Select Infographic Handler (use_cases, key_ingredients, etc.)
    ↓
Build Base Prompt
    ↓
Enhance with Category-Specific Elements
    ↓
AI Engine Generates Base Image
    ↓
Overlay Engine Adds Text/Graphics
    ↓
Return Final Image
```

### Example: Generating "Use Cases" for a Face Wash

1. **Category Detection:** Detects "Beauty" from "face wash"
2. **Prompt Building:**
   - Base: "Product infographic showing face wash in use case: daily skincare"
   - Category Enhancement: "+ luxurious beauty product photography, soft diffused lighting"
   - Theme: "+ in bathroom vanity with soft-light background"
3. **AI Generation:** Generates base image
4. **Overlays:** Adds use case text, benefits list, icons
5. **Result:** Beautiful infographic ready for Amazon listing

## 🎯 Adding New Features

### Add New Infographic Type
1. Create `backend/infographic_types/your_type.py`
2. Implement `generate_prompt()` and `add_overlays()`
3. Register in `generate_router.py`

### Add New Category
1. Create `backend/categories/your_category.py`
2. Define keywords and styling hints
3. Add to `CATEGORY_HANDLERS` in `generate_router.py`

## 🔗 Integration with Frontend

Frontend makes API calls:
```javascript
// In frontend/src/api/imageGenerationApi.js
const generateInfographic = async (type, data) => {
  const response = await fetch(`http://localhost:5001/api/generate/${type}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  });
  return response.json();
};
```

## 📊 Current Status

✅ **Completed:**
- Full architecture setup
- All 5 infographic type handlers
- 6 category handlers (including default)
- API routes structure
- Core engines framework

🚧 **Next Steps:**
- Implement AI engine with actual API integration
- Implement overlay engine with PIL
- Add text overlay positioning logic
- Integrate with frontend
- Add image optimization
- Add caching layer

## 🤝 Architecture Benefits

1. **Modularity:** Each component is independent
2. **Scalability:** Easy to add new types/categories
3. **Maintainability:** Clear separation of concerns
4. **Testability:** Each module can be tested independently
5. **Flexibility:** Support multiple AI providers
6. **Performance:** Can add caching, queuing, etc.

---

**Ready to implement the AI generation logic!** 🎨
