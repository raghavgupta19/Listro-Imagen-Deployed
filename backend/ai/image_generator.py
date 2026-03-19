"""
Image Generator for Listro Imagen
---------------------------------
Handles:
1. Passing prompts + reference images to Gemini
2. Applying advanced overlays via HTML/Playwright rendering
3. Returning final Base64 JPEG
"""

import base64
import logging
import numpy as np
import cv2
from typing import List
from datetime import datetime

from ai.model_client import get_gemini_client
from ai.prompt_builder import build_prompt
from ai.vision_layout_analyzer import get_ai_layout_hint, get_comprehensive_layout_suggestion
from utils.gcs_manager import upload_image_to_gcs
from utils.bigquery_logger import insert_imagen_data

logger = logging.getLogger(__name__)

# Import HTML overlay wrapper
try:
    from html_overlay_wrapper import apply_html_overlay, convert_overlay_data_to_html_format
    HTML_OVERLAY_AVAILABLE = True
    logger.info("✅ HTML OVERLAY MODULE SUCCESSFULLY IMPORTED - Playwright rendering ENABLED")
except ImportError as e:
    HTML_OVERLAY_AVAILABLE = False
    logger.error(f"❌ HTML overlay wrapper not available - this is REQUIRED. Error: {e}")
    raise RuntimeError("HTML overlay wrapper is required and not available") from e

# Import config for feature flag - HTML overlay is NOW MANDATORY
try:
    from config import USE_HTML_OVERLAY
    logger.info(f"✅ CONFIG LOADED - USE_HTML_OVERLAY={USE_HTML_OVERLAY}")
except ImportError:
    USE_HTML_OVERLAY = True  # Force enabled since PIL is removed
    logger.warning("❌ Config not loaded - forcing USE_HTML_OVERLAY=True (PIL removed)")


# ------------------------------
# MINI IMAGE DETECTION AND REMOVAL
# ------------------------------
def remove_mini_product_images(img_cv: np.ndarray, corner_threshold=0.30) -> np.ndarray:
    """
    Detect and remove small floating product images (like thumbnails in corners).
    Uses edge detection and contour analysis to find suspicious rectangular regions.
    
    Args:
        img_cv: OpenCV numpy array to process
        corner_threshold: Portion of image dimensions considered as "corner" area (0.30 = 30%)
    
    Returns:
        OpenCV numpy array with mini images removed (inpainted with surrounding background)
    """
    logger.info("🔍 Scanning for mini floating product images...")
    
    # Convert to grayscale
    gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
    
    h, w = gray.shape
    corner_size_w = int(w * corner_threshold)
    corner_size_h = int(h * corner_threshold)
    
    # Define corner AND edge regions to scan (more comprehensive)
    scan_regions = [
        ("top-left corner", (0, 0, corner_size_w, corner_size_h)),
        ("top-right corner", (w - corner_size_w, 0, w, corner_size_h)),
        ("bottom-left corner", (0, h - corner_size_h, corner_size_w, h)),
        ("bottom-right corner", (w - corner_size_w, h - corner_size_h, w, h)),
        ("top-left edge", (0, 0, int(w * 0.15), int(h * 0.20))),
        ("top-right edge", (int(w * 0.85), 0, w, int(h * 0.20)))
    ]
    
    mask = np.zeros(gray.shape, dtype=np.uint8)
    found_mini_images = 0
    
    for region_name, (x1, y1, x2, y2) in scan_regions:
        # Extract region
        region_roi = gray[y1:y2, x1:x2]
        region_w = x2 - x1
        region_h = y2 - y1
        
        if region_w <= 0 or region_h <= 0:
            continue
        
        # Apply edge detection with more sensitive thresholds
        edges = cv2.Canny(region_roi, 30, 100)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            region_area = region_w * region_h
            
            # Check if contour is suspiciously product-like:
            # - Medium size (3-45% of scan region area) - increased upper bound
            # - Rectangular-ish shape
            if region_area * 0.03 < area < region_area * 0.45:
                x, y, rw, rh = cv2.boundingRect(contour)
                aspect_ratio = rw / rh if rh > 0 else 0
                
                # Rectangular or square shapes (aspect ratio between 0.4 and 2.5)
                # More lenient range to catch various product shapes
                if 0.4 <= aspect_ratio <= 2.5:
                    # Convert coordinates back to full image space
                    abs_x = x1 + x
                    abs_y = y1 + y
                    
                    # Additional check: is it distinct from background?
                    roi = gray[abs_y:abs_y+rh, abs_x:abs_x+rw]
                    if roi.size > 0:
                        roi_std = np.std(roi)
                        
                        # If it has texture/detail (not just plain background)
                        if roi_std > 15:  # Has some detail/texture
                            # Mark this region in mask for inpainting
                            mask[abs_y:abs_y+rh, abs_x:abs_x+rw] = 255
                            found_mini_images += 1
                            logger.warning(f"⚠️  Detected suspicious mini image in {region_name}: {rw}x{rh}px at ({abs_x}, {abs_y}), std={roi_std:.1f}")
    
    if found_mini_images > 0:
        logger.info(f"🔨 Removing {found_mini_images} mini floating product image(s)...")
        
        # Inpaint the detected regions with surrounding background
        # Use larger radius for better blending
        result = cv2.inpaint(img_cv, mask, 10, cv2.INPAINT_TELEA)
        
        # Return OpenCV format
        return result
    else:
        logger.info("✅ No mini floating images detected - image is clean")
        return img_cv


# ------------------------------
# PRODUCT POSITION DETECTION FOR OPTIMAL TEXT PLACEMENT
# ------------------------------
def detect_product_position(img_cv: np.ndarray) -> str:
    """
    Analyze the image to detect where the main product is positioned.
    Returns the best text placement position (left/right/top/bottom) to avoid overlap.

    Args:
        img_cv: OpenCV image array (BGR format)

    Returns:
        str: Best position for text ('left', 'right', 'top', 'bottom')
    """
    if img_cv is None or img_cv.size == 0:
        return 'right'  # Default fallback

    height, width = img_cv.shape[:2]
    center_x, center_y = width // 2, height // 2

    # Convert to grayscale for analysis
    gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)

    # Apply Gaussian blur to reduce noise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # Use Canny edge detection to find product edges
    edges = cv2.Canny(blurred, 50, 150)

    # Find contours of the product
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if not contours:
        return 'right'  # No clear product found, use default

    # Find the largest contour (likely the main product)
    main_contour = max(contours, key=cv2.contourArea)

    # Get bounding box of the main product
    x, y, w, h = cv2.boundingRect(main_contour)

    # Calculate product center
    product_center_x = x + w // 2
    product_center_y = y + h // 2

    # Determine which side has more space
    # Calculate distances from product center to image edges
    dist_to_left = product_center_x
    dist_to_right = width - (product_center_x + w//2)
    dist_to_top = product_center_y
    dist_to_bottom = height - (product_center_y + h//2)

    # Find the side with maximum space
    distances = {
        'left': dist_to_left,
        'right': dist_to_right,
        'top': dist_to_top,
        'bottom': dist_to_bottom
    }

    best_position = max(distances, key=distances.get)

    # Additional logic: prefer horizontal placement unless vertical has significantly more space
    horizontal_space = max(dist_to_left, dist_to_right)
    vertical_space = max(dist_to_top, dist_to_bottom)

    # If horizontal space is at least 70% of vertical space, prefer horizontal
    if horizontal_space >= vertical_space * 0.7:
        if dist_to_left > dist_to_right:
            best_position = 'left'
        else:
            best_position = 'right'
    else:
        # Vertical has significantly more space
        if dist_to_top > dist_to_bottom:
            best_position = 'top'
        else:
            best_position = 'bottom'

    logger.info(f"📍 Product detected at ({product_center_x}, {product_center_y}) in {width}x{height} image")
    logger.info(f"📐 Product bounding box: {w}x{h}px at ({x}, {y})")
    logger.info(f"🎯 Best text position: {best_position.upper()} (spaces: L={dist_to_left}, R={dist_to_right}, T={dist_to_top}, B={dist_to_bottom})")

    return best_position


# ------------------------------
# JPEG BYTE CONSTRAINTS
# ------------------------------
# PIL overlay functions removed - using Playwright-only for text overlays
# All text rendering is now done via HTML/Playwright in apply_html_overlay()


# ------------------------------
# MAIN GENERATOR
# ------------------------------
def generate_infographic(
    infographic_type: int,
    image_specs: dict,
    attributes: dict,
    theme: str,
    background_effect: str,
    action: str,
    font_type: str,
    inspirational_tags: list,
    input_images: List[bytes],
    inspirational_images: List[bytes],
    overlay_text: str = "",        # use cases / usp / stats / quote
    overlay_type: str = None,      # NEW: overlay type for overlay engine
    overlay_data: dict = None,     # NEW: structured overlay data
    prompt: str = "",              # NEW: optional custom prompt from frontend
):
    """
    Generates any of the 5 infographics.
    Now integrates the advanced overlay engine.
    """

    gemini = get_gemini_client()

    # ── ROTATION & POSITIONING LOGIC ──
    def get_variation_id():
        counter_file = '/tmp/infographic_variation_counter.txt'
        try:
            with open(counter_file, 'r') as f:
                prev = int(f.read().strip())
        except (FileNotFoundError, ValueError):
            prev = -1
        variation_id = (prev + 1) % 5
        with open(counter_file, 'w') as f:
            f.write(str(variation_id))
        return variation_id

    variation_id = get_variation_id()
    logger.info(f"🔄 Rotation counter: {variation_id}")
    
    # Selection of template and positioning based on infographic type
    selected_template = ""
    suggested_position = "right" # Default fallback
    
    if overlay_type in ['marketing_quotes', 'marketing_quote']:
        # Use consolidated template with font variants for variety
        selected_template = 'marketing_quote_template.html'
        font_variants = ['montserrat', 'inter', 'playfair', 'lora', 'montserrat']
        positions = ['bottom', 'left', 'top', 'right', 'left']
        selected_font_variant = font_variants[variation_id]
        suggested_position = positions[variation_id]
        logger.info(f"🎭 Rotation: Quote Variation {variation_id+1} -> {selected_template} (Font: {selected_font_variant}, Pos: {suggested_position})")
    elif overlay_type in ['use_cases', 'use_case']:
        # Use consolidated template with font variants for variety
        selected_template = 'infographic_template.html'
        font_variants = ['montserrat', 'poppins', 'montserrat', 'poppins', 'montserrat']
        positions = ['right', 'left', 'bottom', 'top', 'right']
        selected_font_variant = font_variants[variation_id]
        suggested_position = positions[variation_id]
        logger.info(f"📊 Rotation: Use Case Variation {variation_id+1} -> {selected_template} (Font: {selected_font_variant}, Pos: {suggested_position})")
    else:
        # For other types, use standard default positioning
        selected_template = 'infographic_template.html'
        selected_font_variant = 'montserrat'
        suggested_position = "right"

    # Build prompt - ALWAYS use prompt_builder for detailed rules enforcement
    # Frontend's custom prompt is too simple and bypasses critical rules
    if prompt and len(prompt) > 1000:
        # Only use custom prompt if it's detailed (> 1000 chars)
        logger.info(f"📝 Using custom detailed prompt from frontend (length: {len(prompt)} chars)")
        final_prompt = prompt
    else:
        if prompt:
            logger.warning(f"⚠️  Frontend sent simple prompt ({len(prompt)} chars) - IGNORING to enforce detailed rules")
        logger.info(f"🔧 Building prompt from parameters using prompt_builder for FULL RULE ENFORCEMENT")
        final_prompt = build_prompt(
            infographic_type=infographic_type,
            image_specs=image_specs,
            attributes=attributes,
            theme=theme,
            background_effect=background_effect,
            action=action,
            font_type=font_type,
            inspirational_tags=inspirational_tags,
            position=suggested_position  # Pass the dynamic position
        )

    logger.info(f"🧠 Generating infographic type {infographic_type}")
    logger.info(f"💬 Final prompt length: {len(final_prompt)} characters")
    logger.info("="*80)
    logger.info("FULL PROMPT BEING SENT TO GEMINI:")
    logger.info("="*80)
    logger.info(final_prompt)
    logger.info("="*80)

    # Build content parts
    content = [final_prompt]

    # Add product input images (pass raw bytes, not PIL Images)
    num_input_images = min(len(input_images), 2)
    for i, raw in enumerate(input_images[:2]):
        logger.info(f"🖼️  Added input image {i+1}: {len(raw)} bytes")
        image_part = {
            "mime_type": "image/jpeg", # Assuming JPEG for uploads
            "data": raw
        }
        content.append(image_part)

    # Add inspirational images (pass raw bytes, not PIL Images)
    num_inspiration_images = min(len(inspirational_images), 2)
    for i, raw in enumerate(inspirational_images[:2]):
        logger.info(f"✨ Added inspiration image {i+1}: {len(raw)} bytes")
        image_part = {
            "mime_type": "image/jpeg",
            "data": raw
        }
        content.append(image_part)
    
    logger.info(f"🎬 Calling Gemini with {len(content)} content parts ({num_input_images} input images, {num_inspiration_images} inspiration images)")

    # Generation config to reinforce quality and constraints
    generation_config = {
        "temperature": 0.7,  # Lower temperature for more predictable outputs
        "max_output_tokens": 8192,
        "top_p": 0.9,  # Nucleus sampling for better quality control
    }
    
    # Add EXTRA reinforcement prompt to prevent text generation AND floating images AND human elements
    aggressive_enforcement = """

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚨🚨🚨 ABSOLUTE FINAL ENFORCEMENT - READ THIS BEFORE GENERATING 🚨🚨🚨
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

THIS IMAGE WILL BE 100% REJECTED IF IT CONTAINS:

❌ FLOATING PRODUCT IMAGES - Examples of FORBIDDEN content:
   • Small watch image in corner (like a product thumbnail)
   • Inset product photo overlaid on main image
   • Multiple product views (side by side, collage style)
   • Product "icon" or "feature image" floating anywhere
   • ANY separate product image that isn't the main hero product
   
❌ ADDITIONAL ITEMS IN BACKGROUND - Examples of FORBIDDEN content:
   • Props, ingredients, or decorative elements (leaves, flowers, stones)
   • Other products, bottles, containers, or manufactured items
   • Accessories, tools, devices, or companion items
   • Any objects other than the main product
   • Background should be COMPLETELY CLEAN and EMPTY
   
❌ HUMAN BODY PARTS - If gender is NOT selected:
   • Hand wearing watch → ABSOLUTELY FORBIDDEN
   • Arm with watch on wrist → ABSOLUTELY FORBIDDEN
   • Fingers touching or holding product → ABSOLUTELY FORBIDDEN
   • Any human skin, body parts, or anatomy → ABSOLUTELY FORBIDDEN
   • Person modeling the product → ABSOLUTELY FORBIDDEN

❌ TEXT ELEMENTS:
   • "Infused with...", "Contains...", "Made with..." → FORBIDDEN
   • ANY words, letters, numbers anywhere → FORBIDDEN

✅ WHAT TO GENERATE INSTEAD:
   • Complete, clean background scene across entire image
   • ONE product naturally positioned with ample clean space (2.5x product area)
   • NO small thumbnail images of the product
   • NO additional items, props, or objects in background
   • NO hands, arms, or human body parts visible (if gender not selected)
   • Clean, minimal, professional product photography
   • Background is completely empty except for the main product

🚨 CRITICAL: If you're thinking about adding:
- A small product image in the corner → STOP! This is FORBIDDEN
- Props or decorative elements → STOP! Background must be CLEAN and EMPTY
- A hand wearing/holding the watch → STOP! This is FORBIDDEN (if gender not selected)

These are STRICTLY FORBIDDEN and will result in 100% rejection.

NOW GENERATE A CLEAN PRODUCT PHOTOGRAPH WITH EMPTY BACKGROUND FOLLOWING THESE RULES.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    
    # Prepend aggressive enforcement to first prompt element
    if isinstance(content[0], str):
        content[0] = content[0] + aggressive_enforcement
    
    logger.info("🚨 Added AGGRESSIVE enforcement reminder to prompt (floating images + human elements)")

    # Call Gemini with generation config
    response = gemini.generate_content(
        content,
        generation_config=generation_config
    )

    ai_image_bytes = None

    for cand in response.candidates:
        for part in cand.content.parts:
            if hasattr(part, "inline_data") and part.inline_data.data:
                ai_image_bytes = part.inline_data.data
                break

    if not ai_image_bytes:
        logger.error("❌ No image returned by Gemini model")
        raise RuntimeError("No image returned by the model.")

    logger.info(f"✅ Gemini returned image data: {len(ai_image_bytes)} bytes")
    
    # Load image using cv2 (no PIL)
    base_img = cv2.imdecode(np.frombuffer(ai_image_bytes, np.uint8), cv2.IMREAD_COLOR)
    if base_img is None:
        logger.error("❌ Failed to decode Gemini image")
        raise RuntimeError("Failed to decode image from Gemini.")
    logger.info(f"📐 Gemini base image dimensions: {base_img.shape[1]}x{base_img.shape[0]} pixels (cv2 array)")
    
    # POST-PROCESSING: Remove any mini floating product images that Gemini added
    base_img = remove_mini_product_images(base_img, corner_threshold=0.25)
    
    # NOTE: We do NOT resize images to prevent blur.
    # Gemini generates at its native resolution and we keep it.
    logger.info(f"ℹ️  No resizing will be applied - keeping Gemini's native output")
    
    # Store reference to first product image for HTML overlay (40/60 layout)
    product_img = None
    if input_images and len(input_images) > 0:
        try:
            product_img = cv2.imdecode(np.frombuffer(input_images[0], np.uint8), cv2.IMREAD_COLOR)
            if product_img is not None:
                logger.info(f"📦 Product image loaded: {product_img.shape[1]}x{product_img.shape[0]} (cv2 array)")
        except Exception as e:
            logger.warning(f"⚠️  Could not load product image: {e}")

    # Upgrade legacy text inputs or frontend attributes into structured overlay_data
    # so that the new modular overlay engine (HTML/PIL layouts + templates) is always used.
    
    # Map numeric infographic type -> logical overlay type
    type_map = {
        1: "use_cases",
        2: "key_ingredients",
        3: "relevance_stats",
        4: "marketing_quotes",
        5: "comparison",
    }
    
    inferred_type = type_map.get(infographic_type)
    if inferred_type:
        overlay_type = overlay_type or inferred_type
        
        try:
            # If overlay_data is missing or empty of content, try to build it from attributes
            is_empty_data = not overlay_data or (
                not overlay_data.get('bullets') and 
                not overlay_data.get('use_cases') and 
                not overlay_data.get('quote') and
                not overlay_data.get('ingredients') and
                not overlay_data.get('stats')
            )
            
            if is_empty_data:
                overlay_data = overlay_data or {}
                
                if inferred_type in ("use_cases", "key_ingredients", "comparison"):
                    # Extract from attributes based on type, handle camelCase (React) and snake_case
                    raw_text = ""
                    if inferred_type == "use_cases":
                        raw_text = attributes.get("useCaseBenefits") or attributes.get("use_cases") or attributes.get("benefits") or overlay_text
                    elif inferred_type == "key_ingredients":
                        raw_text = attributes.get("keyIngredients") or attributes.get("key_ingredients") or overlay_text
                    elif inferred_type == "comparison":
                        raw_text = attributes.get("useCaseBenefits") or attributes.get("comparison") or overlay_text
                        
                    if raw_text:
                        if isinstance(raw_text, str):
                            lines = [x.strip() for x in raw_text.split("\n") if x.strip()]
                            # If first line looks like a title (short), use as heading
                            if lines and len(lines[0]) < 40:
                                overlay_data["heading"] = lines[0]
                                overlay_data["bullets"] = lines[1:] if len(lines) > 1 else []
                            else:
                                overlay_data["bullets"] = lines
                        elif isinstance(raw_text, list):
                            overlay_data["bullets"] = raw_text
                            
                elif inferred_type == "relevance_stats":
                    raw_stats = attributes.get("relevanceStats") or attributes.get("relevance_stats") or attributes.get("statistics") or overlay_text
                    if raw_stats:
                        if isinstance(raw_stats, str):
                            lines = [x.strip() for x in raw_stats.split("\n") if x.strip()]
                            overlay_data["heading"] = lines[0] if lines and len(lines[0]) < 30 else "PROVEN RESULTS"
                            stats_lines = lines[1:] if len(lines) > 1 else lines
                            overlay_data["stats"] = [{"value": l, "label": ""} for l in stats_lines]
                        else:
                            overlay_data["stats"] = raw_stats
                            
                elif inferred_type == "marketing_quotes":
                    quote_text = attributes.get("quote") or overlay_text
                    if quote_text:
                        overlay_data["quote"] = quote_text

                logger.info(
                    f"🔄 Upgraded attribute/legacy inputs into structured overlay_data "
                    f"(type={overlay_type}, keys={list(overlay_data.keys()) if isinstance(overlay_data, dict) else 'n/a'})"
                )
        except Exception as e:
            logger.warning(f"⚠️  Failed to upgrade attributes/legacy text to structured data: {e}")

    # Apply overlay using new modular overlay engine whenever we have type + data
    if overlay_type and overlay_data:
        logger.info(f"🎨 Applying MODULAR overlay engine - Type: {overlay_type}")
        logger.info(f"🎨 Overlay data keys: {list(overlay_data.keys())}")
        
        # Check if HTML overlay should be used
        # Playwright/HTML overlay is MANDATORY (PIL removed)
        logger.info(f"🎭 HTML/Playwright Overlay Mode: ENABLED (PIL removed)")
        
        # NEW APPROACH: HTML/Playwright rendering
        logger.info("🚀 Using HTML/Playwright rendering approach")
        
        # Convert overlay data to standardized format
        html_data = convert_overlay_data_to_html_format(overlay_type, overlay_data)
        
        # Extract theme color from attributes
        theme_color = attributes.get('theme_color', '#e98ea1')
        # Only use font_color as theme accent if it's an explicit non-empty hex
        font_color_val = attributes.get('font_color', '')
        if font_color_val and isinstance(font_color_val, str) and font_color_val.startswith('#') and len(font_color_val) >= 4:
            theme_color = font_color_val
        
        # Add selected template and position to overlay data
        html_data['template_name'] = selected_template
        html_data['font_variant'] = selected_font_variant
        
        # Verify layout with Gemini Vision, fallback to suggested_position
        vision_hint = get_ai_layout_hint(ai_image_bytes)
        final_position = vision_hint if vision_hint else suggested_position
        logger.info(f"🎯 Final verified position for text overlay: {final_position.upper()}")
        html_data['position'] = final_position

        final_img = apply_html_overlay(
            base_image=base_img,
            product_image=product_img,
            overlay_data=html_data,
            theme_color=theme_color,
            font_family=f"'{font_type or 'Montserrat'}', sans-serif"
        )
        if final_img is None:
            logger.error("❌ CRITICAL: HTML overlay failed and PIL is no longer available")
            raise RuntimeError("HTML overlay rendering failed - no fallback available (PIL removed)")
    elif overlay_text:
        # Fallback overlay is NO LONGER AVAILABLE - PIL removed
        logger.error(f"❌ Legacy overlay text provided but PIL is no longer available")
        logger.error(f"   Please use structured overlay_data instead of overlay_text")
        raise RuntimeError("Legacy overlay_text is not supported (PIL removed) - use overlay_data with overlay_type instead")
    else:
        # No overlay
        logger.info(f"ℹ️  No overlay requested - using base image as-is")
        final_img = base_img

    # Encoding: convert cv2 array (BGR) to JPEG bytes
    logger.info(f"🔄 Encoding final image to ultra-high quality JPEG...")
    logger.info(f"📐 Final image dimensions: {final_img.shape[1]}x{final_img.shape[0]} pixels")
    
    # Encode to JPEG with high quality using cv2
    success, jpeg_bytes = cv2.imencode('.jpg', final_img, [cv2.IMWRITE_JPEG_QUALITY, 100])
    if not success:
        logger.error("❌ Failed to encode image to JPEG")
        raise RuntimeError("Image encoding failed")
    
    b64 = base64.b64encode(jpeg_bytes.tobytes()).decode("utf-8")
    output_size = len(b64) * 3 / 4  # Approximate size in bytes
    logger.info(f"✅ Final ultra-HQ JPEG encoded: ~{int(output_size/1024)} KB (quality=100, base64: {len(b64)} chars)")

    # ── Upload to Google Cloud Storage ────────────────────────────────
    # Generate filename with infographic info and timestamp
    infographic_type_names = {
        1: "use_cases",
        2: "ingredients",
        3: "statistics",
        4: "quote",
        5: "comparison"
    }
    type_name = infographic_type_names.get(infographic_type, "unknown")
    product = attributes.get("product", "product").replace(" ", "_")[:30]
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    image_filename = f"infographic_{type_name}_{product}_{timestamp}.jpg"
    
    # Upload to GCS with subfolder structure (using bytes directly)
    gcs_url = upload_image_to_gcs(
        image_bytes=jpeg_bytes.tobytes(),
        image_name=image_filename,
        subfolder=f"infographics/{type_name}"
    )
    
    if gcs_url:
        logger.info(f"☁️  Image saved to GCS: {gcs_url}")
    else:
        logger.warning("⚠️  Failed to upload to GCS, but returning image to client")

    # ── Log to BigQuery ────────────────────────────────────────
    email = attributes.get("email", "unknown@example.com")
    seller_name = attributes.get("seller", "")
    sku = attributes.get("asin", "")
    
    insert_imagen_data(
        email=email,
        seller_name=seller_name,
        sku=sku,
        gcs_link=gcs_url if gcs_url else "Failed to upload",
        status="Unapproved",
        timestamp=datetime.utcnow()
    )

    return {
        "success": True,
        "image": b64,
        "gcs_url": gcs_url
    }


# ═════════════════════════════════════════════════════════════════════════════
# 3-STEP VISION-GUIDED PIPELINE (Senior Dev Pattern: New function, no breaking changes)
# ═════════════════════════════════════════════════════════════════════════════
def generate_infographic_with_vision_layout(
    infographic_type: int,
    image_specs: dict,
    attributes: dict,
    theme: str = "",
    background_effect: str = "",
    action: str = "",
    font_type: str = "",
    inspirational_tags: List[str] = None,
    input_images: List[bytes] = None,
    inspirational_images: List[bytes] = None,
    overlay_text: str = "",
    overlay_type: str = None,
    overlay_data: dict = None,
    prompt: str = ""
) -> dict:
    """
    VISION-GUIDED 3-STEP PIPELINE (SENIOR DEV PATTERN)
    
    Step 1: Generate CLEAN background image (no text overlaid by model)
    Step 2: Analyze with Gemini Vision to suggest optimal text position + color
    Step 3: Render final image with text overlay using Vision suggestions
    Step 4: Return ONLY final image (no intermediate images shown)
    
    This is a new function that doesn't modify existing code paths.
    Use this for maximum UI quality and clarity.
    
    Args: Same as generate_infographic()
    
    Returns:
        Same as generate_infographic(): {success, image, gcs_url}
    """
    logger.info("="*90)
    logger.info("🚀===🚀 VISION-GUIDED 3-STEP PIPELINE 🚀===🚀")
    logger.info("="*90)
    logger.info("📋 This pipeline generates clean backgrounds and uses Vision AI for layout optimization")
    logger.info("="*90)
    
    # Ensure list arguments are initialized
    inspirational_tags = inspirational_tags or []
    input_images = input_images or []
    inspirational_images = inspirational_images or []
    overlay_data = overlay_data or {}
    
    # Map infographic type to template
    if not overlay_type:
        type_map = {1: "use_cases", 2: "key_ingredients", 3: "relevance_stats", 4: "marketing_quotes", 5: "comparison"}
        overlay_type = type_map.get(infographic_type, "use_cases")
    
    gemini = get_gemini_client()
    
    # ─────────────────────────────────────────────────────────────────────────────────
    # STEP 1: Generate CLEAN image (NO text overlay instructions to the model)
    # ─────────────────────────────────────────────────────────────────────────────────
    logger.info("\n" + "─"*90)
    logger.info("STEP 1️⃣ : GENERATING CLEAN BACKGROUND IMAGE (no text, product-focused)")
    logger.info("─"*90)
    
    # -- ROTATION & POSITIONING LOGIC --
    # Use a file-based counter to guarantee a DIFFERENT template each call
    counter_file = '/tmp/infographic_variation_counter.txt'
    try:
        with open(counter_file, 'r') as f:
            prev = int(f.read().strip())
    except (FileNotFoundError, ValueError):
        prev = -1
    variation_id = (prev + 1) % 5
    with open(counter_file, 'w') as f:
        f.write(str(variation_id))
    logger.info(f"🔄 3-Step Pipeline Rotation counter: {variation_id}")
    
    # Selection of suggested position for variety
    positions = ['bottom', 'left', 'top', 'right', 'left']
    suggested_position = positions[variation_id]

    if prompt and len(prompt) > 1000:
        logger.info(f"📝 Using custom detailed prompt (length: {len(prompt)} chars)")
        base_prompt = prompt
    else:
        logger.info(f"🔧 Building clean background prompt with suggested position: {suggested_position}")
        base_prompt = build_prompt(
            infographic_type=infographic_type,
            image_specs=image_specs,
            attributes=attributes,
            theme=theme,
            background_effect=background_effect,
            action=action,
            font_type=font_type,
            inspirational_tags=inspirational_tags,
            position=suggested_position  # Tell Gemini where we WANT to put text
        )
    
    # Add explicit instruction to generate clean background without text
    clean_bg_instruction = """

════════════════════════════════════════════════════════════════════════════════════
🎯 IMPORTANT: This is STEP 1 of a 3-step process.
Your task is to generate a CLEAN PRODUCT IMAGE ONLY:
- Generate the product with professional background/lighting
- NO TEXT, NO LABELS, NO WRITING of any kind
- Clean, minimal, professional product photography
- Focus on making the image visually appealing and well-composed
- The text overlay will be added AFTER this step by a separate system

Generate a high-quality, clean product image suitable for overlay text.
════════════════════════════════════════════════════════════════════════════════════
"""
    
    full_prompt = base_prompt + clean_bg_instruction
    
    logger.info(f"💬 Final prompt length: {len(full_prompt)} characters")
    
    # Build content for Gemini
    content = [full_prompt]
    
    # Add product images
    for i, raw in enumerate(input_images[:2]):
        logger.info(f"   🖼️  Added input image {i+1}: {len(raw)} bytes")
        content.append({"mime_type": "image/jpeg", "data": raw})
    
    # Add inspirational images
    for i, raw in enumerate(inspirational_images[:2]):
        logger.info(f"   ✨ Added inspiration image {i+1}: {len(raw)} bytes")
        content.append({"mime_type": "image/jpeg", "data": raw})
    
    logger.info(f"📤 Calling Gemini (STEP 1)...")
    
    generation_config = {"temperature": 0.7, "max_output_tokens": 8192, "top_p": 0.9}
    response = gemini.generate_content(content, generation_config=generation_config)
    
    ai_image_bytes = None
    for cand in response.candidates:
        for part in cand.content.parts:
            if hasattr(part, "inline_data") and part.inline_data.data:
                ai_image_bytes = part.inline_data.data
                break
    
    if not ai_image_bytes:
        logger.error("❌ STEP 1 failed: No image returned by Gemini")
        raise RuntimeError("No image returned by the model (STEP 1).")
    
    logger.info(f"✅ STEP 1 complete: Generated clean image ({len(ai_image_bytes)} bytes)")
    
    # Decode image
    base_img = cv2.imdecode(np.frombuffer(ai_image_bytes, np.uint8), cv2.IMREAD_COLOR)
    if base_img is None:
        logger.error("❌ STEP 1: Failed to decode image")
        raise RuntimeError("Failed to decode image from Gemini (STEP 1).")
    logger.info(f"📐 Image dimensions: {base_img.shape[1]}x{base_img.shape[0]} pixels")
    
    # Remove mini floating images if any
    base_img = remove_mini_product_images(base_img, corner_threshold=0.25)
    
    # ─────────────────────────────────────────────────────────────────────────────────
    # STEP 2: Analyze with Vision to suggest layout + color
    # ─────────────────────────────────────────────────────────────────────────────────
    logger.info("\n" + "─"*90)
    logger.info("STEP 2️⃣ : ANALYZING IMAGE FOR OPTIMAL TEXT LAYOUT & COLOR")
    logger.info("─"*90)
    logger.info("   Calling Gemini Vision to analyze the clean image...")
    
    layout_suggestion = get_comprehensive_layout_suggestion(ai_image_bytes)
    
    logger.info(f"✅ STEP 2 [Vision Analysis] Complete:")
    logger.info(f"   📍 AI SUGGESTED POSITION : {layout_suggestion.get('position', 'NONE').upper()}")
    logger.info(f"   🎨 AI SUGGESTED COLOR    : {layout_suggestion.get('text_color', 'NONE')}")
    logger.info(f"   📊 AI CONFIDENCE SCORE   : {layout_suggestion.get('confidence', 0.0):.1%}")
    logger.info(f"   💭 AI REASONING          : {layout_suggestion.get('reasoning', 'N/A')}")
    
    # ─────────────────────────────────────────────────────────────────────────────────
    # STEP 3: Apply HTML overlay with Vision-suggested layout
    # ─────────────────────────────────────────────────────────────────────────────────
    logger.info("\n" + "─"*90)
    logger.info("STEP 3️⃣ : RENDERING FINAL IMAGE WITH TEXT OVERLAY")
    logger.info("─"*90)
    
    # Prepare overlay data
    html_data = convert_overlay_data_to_html_format(overlay_type, overlay_data)
    
    # Extract theme color
    theme_color = attributes.get('theme_color', '#e98ea1')
    font_color_val = attributes.get('font_color', '')
    if font_color_val and isinstance(font_color_val, str) and font_color_val.startswith('#') and len(font_color_val) >= 4:
        theme_color = font_color_val
    
    # Selection of template and font based on the earlier variation_id
    logger.info(f"🎭 Using rotation variation {variation_id+1} for template elements")
    
    # Use consolidated templates with font variants for variety
    if overlay_type in ['marketing_quotes', 'marketing_quote']:
        selected_template = 'marketing_quote_template.html'
        font_variants = ['montserrat', 'inter', 'playfair', 'lora', 'montserrat']
        positions_list = ['right', 'left', 'bottom', 'top', 'bottom']
    elif overlay_type in ['use_cases', 'use_case']:
        selected_template = 'infographic_template.html'
        font_variants = ['montserrat', 'poppins', 'montserrat', 'poppins', 'montserrat']
        positions_list = ['right', 'left', 'bottom', 'top', 'right']
    else:
        selected_template = 'infographic_template.html'
        font_variants = ['montserrat']
        positions_list = ['right']
    
    selected_font_variant = font_variants[variation_id] if variation_id < len(font_variants) else font_variants[0]
    fallback_position = positions_list[variation_id] if variation_id < len(positions_list) else positions_list[0]

    # Smart position selection: detect product placement and choose optimal text position
    try:
        detected_product_position = detect_product_position(base_img)
        logger.info(f"🎯 Product position analysis: {detected_product_position.upper()}")

        # Map product position to optimal text placement
        # If product is on the right, put text on left, etc.
        position_mapping = {
            'right': 'left',    # Product on right → text on left
            'left': 'right',    # Product on left → text on right
            'top': 'bottom',    # Product on top → text on bottom
            'bottom': 'top'     # Product on bottom → text on top
        }

        optimal_position = position_mapping.get(detected_product_position, fallback_position)
        logger.info(f"📍 Optimal text position based on product: {optimal_position.upper()}")

        # Use optimal position as our final position (still allows rotation variety)
        final_position = optimal_position

    except Exception as e:
        logger.warning(f"⚠️  Product position detection failed: {e} - using fallback rotation")
        final_position = fallback_position

    # Use Vision suggestion only when confident; otherwise keep our smart positioning
    vision_position = layout_suggestion.get('position')
    vision_confidence = float(layout_suggestion.get('confidence', 0) or 0)
    if vision_position and vision_confidence >= 0.80:
        final_position = vision_position
        logger.info(f"   🧭 DECISION: Using AI-suggested position '{vision_position.upper()}' (Confidence {vision_confidence:.2f} >= 0.80)")
    else:
        if vision_position:
            logger.info(f"   🧭 DECISION: Ignoring AI position '{vision_position.upper()}' (Confidence {vision_confidence:.2f} too low); falling back to product-aware position '{final_position.upper()}'")
        else:
            logger.info(f"   🧭 DECISION: No AI position returned; using product-aware position '{final_position.upper()}'")

    # Use Vision text color if suggested, otherwise use default white
    final_text_color = layout_suggestion.get('text_color', '#ffffff')

    # Pass through layout data only when confident (avoids rigid fixed placement)
    if layout_suggestion.get('confidence', 0) and float(layout_suggestion.get('confidence', 0) or 0) >= 0.75:
        html_data['layout'] = layout_suggestion
        logger.info("   🧭 Layout zone from Vision will be applied (high confidence)")
    else:
        html_data['layout'] = None
        logger.info("   🧭 Layout zone ignored (low confidence) — using product-aware positioning")
    html_data['position'] = final_position
    html_data['text_color'] = final_text_color
    html_data['theme_color'] = theme_color
    html_data['font_variant'] = selected_font_variant
    
    logger.info(f"   🎭 Template: {selected_template}")
    logger.info(f"   📍 Position: {final_position.upper()}")
    logger.info(f"   🎨 Text color: {final_text_color}")
    logger.info(f"   🎯 Theme color: {theme_color}")
    
    # Load product image if available
    product_img = None
    if input_images and len(input_images) > 0:
        try:
            product_img = cv2.imdecode(np.frombuffer(input_images[0], np.uint8), cv2.IMREAD_COLOR)
            if product_img is not None:
                logger.info(f"   📦 Loaded product reference image: {product_img.shape[1]}x{product_img.shape[0]}")
        except Exception as e:
            logger.warning(f"   ⚠️  Could not load product image: {e}")
    
    # Apply overlay
    logger.info(f"   🎨 Applying HTML overlay...")
    final_img = apply_html_overlay(
        base_image=base_img,
        product_image=product_img,
        overlay_data=html_data,
        theme_color=theme_color,
        font_family=f"'{font_type or 'Montserrat'}', sans-serif"
    )
    
    if final_img is None:
        logger.error("❌ STEP 3 failed: HTML overlay rendering failed")
        raise RuntimeError("HTML overlay rendering failed (STEP 3).")
    
    logger.info(f"✅ STEP 3 complete: Overlay applied successfully")
    
    # ─────────────────────────────────────────────────────────────────────────────────
    # STEP 4: Encode and return FINAL image only
    # ─────────────────────────────────────────────────────────────────────────────────
    logger.info("\n" + "─"*90)
    logger.info("STEP 4️⃣ : ENCODING FINAL IMAGE & RETURNING")
    logger.info("─"*90)
    
    logger.info(f"📐 Final image dimensions: {final_img.shape[1]}x{final_img.shape[0]} pixels")
    logger.info(f"🔄 Encoding to ultra-high quality JPEG...")
    
    success, jpeg_bytes = cv2.imencode('.jpg', final_img, [cv2.IMWRITE_JPEG_QUALITY, 100])
    if not success:
        logger.error("❌ Failed to encode final image to JPEG")
        raise RuntimeError("Image encoding failed.")
    
    b64 = base64.b64encode(jpeg_bytes.tobytes()).decode("utf-8")
    output_size = len(b64) * 3 / 4
    logger.info(f"✅ Encoded: ~{int(output_size/1024)} KB (quality=100)")
    
    # GCS upload
    type_names = {1: "use_cases", 2: "ingredients", 3: "statistics", 4: "quote", 5: "comparison"}
    type_name = type_names.get(infographic_type, "unknown")
    product = attributes.get("product", "product").replace(" ", "_")[:30]
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    image_filename = f"infographic_{type_name}_{product}_{timestamp}.jpg"
    
    gcs_url = upload_image_to_gcs(
        image_bytes=jpeg_bytes.tobytes(),
        image_name=image_filename,
        subfolder=f"infographics/{type_name}"
    )
    
    if gcs_url:
        logger.info(f"☁️  Uploaded to GCS: {gcs_url}")
    
    # BigQuery logging
    insert_imagen_data(
        email=attributes.get("email", "unknown@example.com"),
        seller_name=attributes.get("seller", ""),
        sku=attributes.get("asin", ""),
        gcs_link=gcs_url if gcs_url else "Failed to upload",
        status="Unapproved",
        timestamp=datetime.utcnow()
    )
    
    logger.info("="*90)
    logger.info("✅ VISION-GUIDED PIPELINE COMPLETE - RETURNING FINAL IMAGE ONLY")
    logger.info("="*90)
    
    return {
        "success": True,
        "image": b64,
        "gcs_url": gcs_url,
        "pipeline": "vision_guided_3step",
        "layout_suggestion": {
            "position": layout_suggestion.get('position'),
            "text_color": layout_suggestion.get('text_color'),
            "template": selected_template
        }
    }

