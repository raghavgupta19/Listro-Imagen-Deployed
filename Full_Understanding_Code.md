# Full Understanding of Listro Imagen Code & Logic

This document provides a comprehensive explanation of the image generation logic in the Listro Imagen project, specifically focusing on the **Prism** (Image-Only) tool and its relationship with **Templates**.

---

## 1. What is "Prism"?
**Prism** is the project's internal name for the **Image-Only Generation** tool. 
- **Purpose**: To generate a premium, high-fidelity product image with a beautiful background but **NO text or infographic overlays**.
- **User Goal**: It provides a "clean" high-quality shot that designers can later use in tools like Photoshop or for marketing materials where they want to add their own custom text manually.

---

## 2. Core File: `backend/routes/generate_image_only.py`
This file handles the API requests for the Prism tool. Here is the step-by-step logic:

### A. Dedicated Pipeline
It uses a separate pipeline from the Infographic tool. This ensures that changes to the infographic logic never break the "Image Only" logic. It uses a specific high-quality model: `gemini-3-pro-image-preview`.

### B. Input Processing
- **Product Images**: Up to 6 product images can be uploaded. The script upsamples small images to ensure Gemini can see label text clearly.
- **Inspirational Images**: Up to 4 lifestyle/style reference images can be provided to guide the aesthetic (lighting, composition, mood).

### C. The "Sacred" Prompt
It calls `build_image_only_prompt` from `backend/ai/image_only_prompt_builder.py`. This prompt is the "brain" of the tool. It enforces:
- **Product Fidelity**: The product's shape, silhouette, and label text must be reproduced with "pixel-level accuracy."
- **No Text**: It explicitly forbids Gemini from adding any letters or numbers to the background.
- **Composition**: It adjusts the scene based on the target dimensions (e.g., placing products at the bottom for banner formats).

### D. Smart-Fit Logic (`_smart_fit`)
Gemini doesn't always return an image in the exact dimensions requested (e.g., 3000x600). The `_smart_fit` function:
1. Resizes the generated image to fit the target height/width without cropping the products.
2. Fills the remaining empty canvas areas with a **blurred, color-matched version** of the generated scene.
3. This creates a seamless "wide banner" or "tall portrait" effect where the product remains sharp and centered.

### E. Storage and Logging
- The final image is saved as a lossless PNG.
- It is uploaded to **Google Cloud Storage (GCS)** in the `main-images` folder.
- The generation metadata is logged to **BigQuery** for tracking.

---

## 3. How Logic is Linked to "Templates"
In this codebase, there is a clear distinction between how images are handled in **Prism** vs. **Infographics**:

### The Disconnect (Prism vs. Templates)
- **Prism (Image-Only)**: Does **NOT** use HTML templates. It is 100% AI-generated pixels. The "template" is effectively the AI's understanding of a premium product shot.
- **Infographic Tool**: Uses the files in `backend/templates/` (like `infographic_template.html`). It takes a base image and "stamps" text, logos, and icons on top using an HTML/CSS rendering engine (`overlay_engine.py`).

### The Link
The "Link" is procedural:
1. In the frontend (`ImageOnlyPage.jsx`), you are using the **Prism** UI.
2. Once you have a clean image from Prism, you might choose to use it as the "base image" for an infographic.
3. The system is designed so you can get the "Perfect Clean Shot" first (via Prism) and then later apply a **Template** (via Infographic node) if you want the automated overlay features.

---

## 4. Summary for Mentor Questions

| Question | Answer |
| :--- | :--- |
| **What is the `generate_image_only.py` file?** | It is the backend controller for the "Prism" tool that generates premium product-only shots using Gemini. |
| **How does it handle different canvas sizes?** | It uses `_smart_fit` which composites the AI output onto a larger canvas using blurred background extensions, ensuring products are never cropped. |
| **Where is the "Prism" prompt defined?** | In `backend/ai/image_only_prompt_builder.py`. It's a highly detailed prompt that treats product labels as "sacred." |
| **Does Prism use the HTML templates?** | No. Prism is for "clean" images. Templates are used in the main infographic pipeline to overlay text on top of images. |
| **How is product fidelity maintained?** | Through strict prompt enforcement and upsampling input images so the AI can "read" the labels accurately. |

---

## 5. The Shift: Pillow vs. HTML/CSS Templates

Your mentor mentioned a shift from **Pillow** to **HTML/CSS** for infographics. Here is how that plays out in the current code:

### A. Legacy Pillow Code (`backend/core/overlay_engine.py`)
Previously, the project used the Pillow library (`PIL`) to manually "draw" text onto images. 
- You will see files like `overlay_engine.py` still importing Pillow.
- **Status**: Much of this is now **Legacy**. The methods for adding text in these files are often stubs (`pass`) or being phased out because writing complex CSS-like layouts (wrapping text, adding shadows, icons) is very difficult in pure Python/Pillow.

### B. Current HTML/CSS Approach (`backend/generate_infographic.py`)
The project now uses a much more modern and flexible approach for infographics:
1. **Detection**: OpenCV determines where the product is (the "Safe Zones").
2. **Templating**: A Jinja2 HTML template (`backend/templates/infographic_template.html`) is filled with your headlines and product data.
3. **Rendering**: The system uses **Playwright** (a headless browser) to "take a screenshot" of that HTML page. This allows for beautiful typography, flexbox layouts, and SVG icons that Pillow cannot easily handle.

### C. Where Pillow is STILL used (and why it's still there)
Even though Pillow is no longer used for *text*, it is **highly active** in the **Prism (Image-Only)** tool (`backend/routes/generate_image_only.py`):
- **Image Resizing**: Ensuring the AI-generated image fits your target dimensions.
- **Gaussian Blurs**: Creating the smooth, professional background extensions in `_smart_fit`.
- **Alpha Blending**: Creating the soft "fade" masks that merge the product scene into the background.

**Summary**: Pillow is now your **Image Processing Engine** (resizing/blending), while HTML/CSS is your **Design/Typography Engine** (text/layouts).



ISSUES IDENTIFIED:

Changes Made
1. Merged "Use Case" and "Benefits" Attributes
Combined the two separate text areas into a single "Use Cases/ Benefits" field in the UI.
Updated the backend prompt construction to use this combined field for both the "Use Cases" and "Comparison" infographic types.
2. Fixed Missing Text in "Marketing Quotes"
Identified and fixed a naming mismatch: the frontend was sending marketing_quote, but the backend was expecting marketing_quotes.
Updated both frontend and backend to support both singular and plural forms.
Verified that the 
marketing_quote_template.html
 is now correctly selected and populated with the quote text.
3. Fixed Missing Text in "Statistics"
Identified a similar mismatch: the frontend was sending statistics, but the backend was expecting relevance_stats.
Added explicit mapping in the backend for statistics data, ensuring they are rendered correctly as feature pills on the image.
4. Fixed Stuck "Generating" Button and Missing Previews
Updated the frontend 
handleGenerate
 function to use functional state updates for both generatingStates and generatedPreviews.
This ensures that each button (0-4) resets its loading state and updates its image preview independently and reliably, even if other components update in the background.
5. Preserved Original Product Text
Modified the backend 
prompt_builder.py
 to remove the rule that was blurring/hiding product text.
Added explicit instructions for the AI to MAINTAIN original branding and labels while still preventing it from adding new gibberish text.
6. Fixed Theme/Action Detection
Added logic to the backend to scan the 
theme
 string for gender keywords (male, female, kids, family).
This correctly unlocks the "Subject Action" rules (like "using product") which were previously being blocked by an aggressive "No-Human" safety rule.ks the requested actions (like "using product").