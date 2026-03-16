# Infographics Template System

This document explains the architecture and functionality of the "Generate Image" system in the Infographics main page.

## 📁 Files Involved

The infographic generation process is a coordinated effort between the frontend and backend.

### Frontend
- [MainPageInfographics.jsx](file:///home/raghavgupta/Listro-Imagen-Deployed/frontend/src/pages/MainPageInfographics.jsx): The main UI component that captures user input (Product, Category, Use Cases, etc.) and manages the generation state.
- [imageGenerationApi.js](file:///home/raghavgupta/Listro-Imagen-Deployed/frontend/src/api/imageGenerationApi.js): The API client that sends the structured data and uploaded images to the Python backend.

### Backend
- [routes/generate.py](file:///home/raghavgupta/Listro-Imagen-Deployed/backend/routes/generate.py): The Flask router that receives the POST request and prepares the parameters.
- [ai/image_generator.py](file:///home/raghavgupta/Listro-Imagen-Deployed/backend/ai/image_generator.py): The core orchestrator that calls the Gemini model for background generation and then applies the overlays.
- [ai/prompt_builder.py](file:///home/raghavgupta/Listro-Imagen-Deployed/backend/ai/prompt_builder.py): Constructs the highly detailed "master" prompt for Gemini, ensuring the AI leaves safe zones for text.
- [html_overlay_wrapper.py](file:///home/raghavgupta/Listro-Imagen-Deployed/backend/html_overlay_wrapper.py): Bridges the AI output with the HTML template system, standardizing data for rendering.
- [generate_infographic.py](file:///home/raghavgupta/Listro-Imagen-Deployed/backend/generate_infographic.py): Performs intelligent image analysis (OpenCV) to find stable safe zones for text and extracts dominant colors from the product.
- [infographic_template.html](file:///home/raghavgupta/Listro-Imagen-Deployed/backend/templates/infographic_template.html): The primary HTML/CSS template for most infographic types.
- [marketing_quote_template.html](file:///home/raghavgupta/Listro-Imagen-Deployed/backend/templates/marketing_quote_template.html): A specialized template for impact-focused marketing quotes.

---

## 🎨 How Image Styling is Controlled

The system uses an **Intelligent Layout & Styling** approach rather than fixed overlays:

1.  **AI Safe Zones**: The `prompt_builder.py` instructs Gemini to leave a specific portion of the image (usually the Left 40% or Top 35%) empty/clean.
2.  **Computer Vision Analysis**: Once the AI generates the image, `generate_infographic.py` uses **OpenCV** to analyze the contrast and brightness. It detects where the product is and "snaps" the text panel to the most appropriate safe zone.
3.  **Color Extraction**: The system extract the most dominant and vibrant colors directly from the product image. These colors are used to style the text accents, bullet icons, and borders, ensuring the infographic looks native to the product.
4.  **HTML/CSS Engine**: Instead of simple image stamping, the system renders a full **2000x2000px HTML canvas**. This allows for:
    - High-quality typography (Google Fonts).
    - Perfect text wrapping and scaling.
    - Glassmorphism effects (frosted backgrounds).
    - Inline SVG icons that match the theme color.
5.  **Rendering**: **Playwright** (a headless browser) renders this HTML and takes a high-resolution screenshot to produce the final PNG/JPG.

---

## 🏗️ Template Inventory

The system now features **2 consolidated HTML templates** with dynamic font and styling variations. For "Marketing Quotes" and "Use Cases," the system automatically rotates through 5 unique variations using font variants and positioning to ensure every generation looks fresh.

### 🔄 Dynamic Rotation Variations

| Variation | Marketing Quotes Template | Use Cases Template | Primary Logic |
| :--- | :--- | :--- | :--- |
| **V1** | `marketing_quote_template.html` (Montserrat) | `infographic_template.html` (Montserrat) | Modern sans-serif, right positioning |
| **V2** | `marketing_quote_template.html` (Inter) | `infographic_template.html` (Poppins) | Clean typography, left positioning |
| **V3** | `marketing_quote_template.html` (Playfair) | `infographic_template.html` (Montserrat) | Serif elegance, bottom positioning |
| **V4** | `marketing_quote_template.html` (Lora) | `infographic_template.html` (Poppins) | Editorial style, left positioning |
| **V5** | `marketing_quote_template.html` (Montserrat) | `infographic_template.html` (Montserrat) | Default fallback, right positioning |

### 📋 Consolidated Templates
| Type | Physical Template Used | Focus | Variations |
| :--- | :--- | :--- | :--- |
| **Marketing Quotes** | `marketing_quote_template.html` | Inspirational quotes with styling variants | Font families + quote variants (bold_first, all_caps, mixed_color) |
| **Use Cases** | `infographic_template.html` | Feature lists with responsive bullet sizing | Font families (Montserrat/Poppins) + dynamic positioning |
| **Key Ingredients** | `infographic_template.html` | Highlighting specific product components with icons | Responsive layout with theme-aware styling |
| **Statistics** | `infographic_template.html` | Impactful data points (e.g., "95% Satisfaction") | Contrast-aware colors and positioning |
| **Comparison** | `infographic_template.html` | Side-by-side style lists of why the product is better | Grid-based responsive layout |

---

## 🛠️ How to Design New Templates

To add a new template or style, follow these steps:

### 1. Create the HTML Structure
Create a new file in `backend/templates/` (e.g., `new_feature_template.html`). Use **Vanilla CSS** for styling and **Jinja2** placeholders (like `{{ headline }}`) for dynamic data.

### 2. Update the Backend Wrapper
In `backend/html_overlay_wrapper.py`, update `convert_overlay_data_to_html_format` to handle your new `overlay_type` and structure the data correctly for your new template.

### 3. Register the Template
In `backend/generate_infographic.py`, modify the `generate_html` function to select your new template based on the `overlay_type`.

### 4. Add UI Control
In `frontend/src/pages/MainPageInfographics.jsx`:
- Add a new card or selection option for the user.
- Update the `handleGenerate` function to set the correct `overlayType` and `overlayData` structure for your new template.

### 5. Test
Use the "Generate" button to verify that Playwright renders your new HTML structure correctly over the AI-generated backgrounds.
