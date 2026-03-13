# Gold Standard Infographics: Strategy C Architecture

## Overview
The Listro Imagen platform has been upgraded to a "Gold Standard" architecture. Previously, the infographic generation pipeline relied on brittle OpenCV Canny edge detection and arbitrary pixel-math to inject text boxes. This resulted in cases where text was illegible, overlapping with the subject (human models/hands), or poorly formatted. 

To solve this, we implemented **Strategy C**: An AI-Guided Layout Engine using Gemini Vision, coupled with a pure CSS-Grid HTML rendering pipeline.

---

## Architectural Changes & The "Why"

### 1. Shift from Python OpenCV Math to CSS Grid
**The Flaw**: The old system used `backend/generate_infographic.py` to calculate raw pixels where the text should go based on the width of the product bounding box, and injected them directly into CSS (e.g., `left: {{ text_zone.x }}px`). This math broke down when models or complex actions (like splashing water) confused the OpenCV edge detector.
**The Fix**: We entirely ripped out the OpenCV coordinate scaling. Instead, the Jinja template wrapper `<body class="layout-{{ position }}">` intercepts the position (left, right, top, bottom) and uses modern CSS Grid (`grid-template-columns: 8% 1fr 8%`) to reliably place text inside a glassmorphic container, ensuring perfect responsiveness scaling on a 2000x2000 canvas. Font sizing now utilizes `clamp()` instead of arbitrary Python math limits.

### 2. Gemini Vision Layout Hinting
**The Flaw**: OpenCV edge detection has no semantic understanding. If a female model is holding a bottle, OpenCV might think the space above the bottle (covering her face) is a safe "empty" box. 
**The Fix**: `backend/ai/vision_layout_analyzer.py` introduces a secondary verification call to `gemini-1.5-flash`. After the primary image generation model creates the background, the frame is evaluated by Vision:
*"Analyze this professional product image. I need to place a large block of text overlay without covering the main product, faces, or critical action elements. Which quadrant contains the most clean, empty negative space for this text?"* 
It returns a verified absolute cardinal position (e.g. `RIGHT`).

### 3. Dynamic Rotation & Prompt Reversal
**The Flaw**: Users complained that consecutive clicks resulted in the exact same layout.
**The Fix**: `backend/ai/image_generator.py` rotates templates `1` through `5` iteratively. However, the text's position determines where the product MUST NOT be. The `build_prompt` logic was refactored: if the text goes on the "LEFT", the prompt is dynamically instructed to strictly position the user's product on the "RIGHT" and guarantee the "LEFT" is completely clean and empty. 

---

## The Request Flow

1. **Frontend Request**: The user clicks "Generate Infographic". Parameters like attributes (gender, action), theme, and specific string inputs trigger `/generate` route.
2. **Setup & Rotation**: `backend/ai/image_generator.py` increments a counter and selects an HTML template style. It assigns a `suggested_position` (e.g. `top`) based on the specific template logic.
3. **Prompt Building**: `backend/ai/prompt_builder.py` takes the `suggested_position` (text placement) and passes the inverse (`bottom`) to Gemini: *"Position the product strictly at the BOTTOM and leave the TOP completely empty"*.
4. **Generation**: `gemini-2.5-flash-image` generates a luxurious, high-res background based on these strict negative-space rules.
5. **AI Vision Verification**: `backend/ai/vision_layout_analyzer.py` takes the generated image output and confirms the safest quadrant for text overlay (ensuring Gemini indeed left it empty). This guarantees safety.
6. **Overlay Wrapper**: The API passes the verified position to `html_overlay_wrapper.py`, which normalizes the user's bullets and injects inline SVGs.
7. **HTML & Playwright**: `generate_infographic.py` renders the chosen Jinja2 `.html` file. CSS Grid correctly blocks off the text onto the verified coordinate. Playwright snaps a 2000x2000px high-resolution PNG, and returns it to the user.
