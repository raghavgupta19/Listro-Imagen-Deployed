"""
Image-Only Generation API Route
---------------------------------
POST /api/generate-image-only

Generates clean product images via Gemini with NO text overlay.
The image is ready for manual text placement in Photoshop / design tools.
Completely separate from the infographic overlay pipeline.

Uses its own dedicated prompt builder (ai/image_only_prompt_builder.py)
so changes to the infographic prompt logic NEVER affect this module.
"""

import io
import base64
import json
import logging
import os
from flask import Blueprint, request, jsonify
from datetime import datetime

from ai.image_only_prompt_builder import build_image_only_prompt
from utils.gcs_manager import upload_image_from_pil
from utils.bigquery_logger import insert_imagen_data
from utils.gemini_auth import ensure_gemini_configured

# ── Dedicated Gemini client for image-only pipeline ──────────────────────────
# Uses a higher-quality model than the infographic pipeline.
# Kept separate so upgrading this NEVER breaks the main pipeline.
import google.generativeai as _genai

_IMAGE_ONLY_MODEL_NAME = "gemini-3-pro-image-preview"
_image_only_model = None

def _get_image_only_model():
    global _image_only_model
    if _image_only_model is None:
        # Ensure Gemini is configured with proper credentials
        if not ensure_gemini_configured():
            raise RuntimeError("Failed to configure Gemini API")
        
        _image_only_model = _genai.GenerativeModel(_IMAGE_ONLY_MODEL_NAME)
        logger.info(f"✅ Image-only model ready: {_IMAGE_ONLY_MODEL_NAME}")
    return _image_only_model

generate_image_only_bp = Blueprint("generate_image_only", __name__)
logger = logging.getLogger(__name__)


def _read_uploaded_files(file_list):
    """Convert uploaded FileStorage objects to raw bytes."""
    output = []
    if not file_list:
        return output
    for f in file_list:
        try:
            output.append(f.read())
            f.seek(0)
        except Exception:
            continue
    return output


def _parse_dimensions(image_specs: dict):
    """
    Parse 'WxH' from image_specs['dimensions'].
    Returns (width, height) tuple or None.
    e.g. '3000x600' -> (3000, 600), '1000x1000' -> (1000, 1000)
    """
    import re
    dims_str = image_specs.get("dimensions", "").strip()
    if not dims_str or dims_str.lower() in ("", "custom", "select"):
        return None
    match = re.match(r"(\d+)\s*[xX×]\s*(\d+)", dims_str)
    if match:
        return int(match.group(1)), int(match.group(2))
    return None


def _closest_aspect_ratio(w: int, h: int) -> str:
    """
    Map target dimensions to the closest Gemini-supported aspect ratio string.
    Supported: '1:1', '4:3', '3:4', '16:9', '9:16'
    """
    ratio = w / h
    candidates = {
        "1:1":  1.0,
        "4:3":  4 / 3,
        "3:4":  3 / 4,
        "16:9": 16 / 9,
        "9:16": 9 / 16,
    }
    return min(candidates, key=lambda k: abs(candidates[k] - ratio))


def _make_color_wash(img, target_w: int, target_h: int, PILImage, ImageFilter):
    """
    Derive a smooth abstract colour-wash background from the image.
    Downsample 8× → upsample → 3× Gaussian blur → pure colour gradient,
    zero recognisable shapes.
    """
    thumb = img.resize((max(1, target_w // 8), max(1, target_h // 8)), PILImage.LANCZOS)
    bg = thumb.resize((target_w, target_h), PILImage.BILINEAR)
    for _ in range(3):
        bg = bg.filter(ImageFilter.GaussianBlur(radius=30))
    return bg


def _smart_fit(img, target_w: int, target_h: int, PILImage):
    """
    Fit Gemini output to exact target size with seamless gradient compositing.

    WIDE BANNER (W/H > 1.5)  e.g. 3000×600:
      1. FIT to height  → sharp, all products 100% visible, zero crop
      2. Background: mildly-blurred version of the full source scaled to target
         → retains actual scene colours (no colour-wash artifacts)
      3. Products pasted RIGHT-ALIGNED with a LEFT-EDGE GRADIENT FADE
         → The sharp image alpha-blends from transparent → opaque over ~200px
         → Background bleeds through the fade zone → seamless, no hard edge
         → Result looks like ONE cohesive image, not a composite

    PORTRAIT (W/H < 0.7):
      Same logic: FIT to width, TOP-EDGE gradient fade, products bottom-aligned.

    SQUARE / STANDARD:
      FIT + colour-wash padding.
    """
    from PIL import ImageFilter, ImageDraw

    src_w, src_h = img.size
    ratio = target_w / target_h

    if ratio > 1.5:
        # ── 1. Sharp: FIT to height ───────────────────────────────────────
        scale_h = target_h / src_h
        fit_w   = round(src_w * scale_h)
        fit_h   = target_h
        sharp   = img.resize((fit_w, fit_h), PILImage.LANCZOS)

        # ── 2. Background: full source, mild blur, scaled to target canvas ─
        #    Mild blur (not extreme) → keeps scene texture / colours intact
        #    Looks intentionally cinematic rather than a colour smear
        bg = img.resize((target_w, target_h), PILImage.LANCZOS)
        bg = bg.filter(ImageFilter.GaussianBlur(radius=18))
        bg = bg.filter(ImageFilter.GaussianBlur(radius=18))

        # ── 3. RIGHT-ALIGNED paste with LEFT gradient fade ────────────────
        margin  = max(10, int(target_h * 0.03))
        paste_x = max(0, target_w - fit_w - margin)

        # Gradient alpha mask: 0 (transparent) → 255 (opaque) over blend zone
        blend_px   = min(fit_w // 2, int(target_h * 0.6))
        sharp_rgba = sharp.convert("RGBA")
        alpha_mask = PILImage.new("L", (fit_w, fit_h), 255)
        draw       = ImageDraw.Draw(alpha_mask)
        for x in range(blend_px):
            # ease-in curve: slow at start, fast at end → natural fade
            a = int(255 * (x / blend_px) ** 0.65)
            draw.line([(x, 0), (x, fit_h)], fill=a)
        sharp_rgba.putalpha(alpha_mask)

        bg_rgba = bg.convert("RGBA")
        bg_rgba.paste(sharp_rgba, (paste_x, 0), sharp_rgba)

        logger.info(
            f"   wide-banner: sharp {fit_w}×{fit_h} at x={paste_x}, "
            f"blend={blend_px}px fade → {target_w}×{target_h}"
        )
        return bg_rgba.convert("RGB")

    elif ratio < 0.7:
        # ── 1. Sharp: FIT to width ────────────────────────────────────────
        scale_w = target_w / src_w
        fit_w   = target_w
        fit_h   = round(src_h * scale_w)
        sharp   = img.resize((fit_w, fit_h), PILImage.LANCZOS)

        # ── 2. Background ─────────────────────────────────────────────────
        bg = img.resize((target_w, target_h), PILImage.LANCZOS)
        bg = bg.filter(ImageFilter.GaussianBlur(radius=18))
        bg = bg.filter(ImageFilter.GaussianBlur(radius=18))

        # ── 3. BOTTOM-ALIGNED paste with TOP gradient fade ────────────────
        margin     = max(10, int(target_w * 0.03))
        paste_y    = max(0, target_h - fit_h - margin)
        blend_px   = min(fit_h // 2, int(target_w * 0.4))
        sharp_rgba = sharp.convert("RGBA")
        alpha_mask = PILImage.new("L", (fit_w, fit_h), 255)
        draw       = ImageDraw.Draw(alpha_mask)
        for y in range(blend_px):
            a = int(255 * (y / blend_px) ** 0.65)
            draw.line([(0, y), (fit_w, y)], fill=a)
        sharp_rgba.putalpha(alpha_mask)

        bg_rgba = bg.convert("RGBA")
        bg_rgba.paste(sharp_rgba, (0, paste_y), sharp_rgba)

        logger.info(
            f"   portrait: sharp {fit_w}×{fit_h} at y={paste_y}, "
            f"blend={blend_px}px fade → {target_w}×{target_h}"
        )
        return bg_rgba.convert("RGB")

    else:
        # ── SQUARE / STANDARD: FIT + colour-wash padding ──────────────────
        from PIL import ImageFilter as _IF
        scale = min(target_w / src_w, target_h / src_h)
        fit_w = round(src_w * scale)
        fit_h = round(src_h * scale)
        sharp = img.resize((fit_w, fit_h), PILImage.LANCZOS)

        if fit_w == target_w and fit_h == target_h:
            return sharp

        bg      = _make_color_wash(img, target_w, target_h, PILImage, _IF)
        paste_x = (target_w - fit_w) // 2
        paste_y = (target_h - fit_h) // 2
        bg.paste(sharp, (paste_x, paste_y))

        logger.info(f"   square/std FIT: {fit_w}×{fit_h} centered on {target_w}×{target_h}")
        return bg


@generate_image_only_bp.route("/api/generate-image-only", methods=["POST"])
def generate_image_only():
    """
    Generate a clean product image with NO overlay/text.
    Uses a dedicated prompt builder (image_only_prompt_builder) — completely
    isolated from the infographic pipeline.

    FormData fields:
        image_number        (int, 1-5)
        image_specs         (JSON string: {dimensions, size, dpi})
        attributes          (JSON string: {subcategory, product})
        theme               (string: "Gender: female, Environment: outdoor")
        background_effect   (string)
        action              (string)
        inspirational_tags  (JSON array string)
        input_images        (file uploads)
        inspirational_images (file uploads)

    Response:
        { success: true, image: "<base64>", message: "..." }
    """
    try:
        data = request.form.to_dict(flat=True)

        # ── Parse fields ─────────────────────────────────────────────────
        image_number       = int(data.get("image_number", 1))   # 1-5
        image_specs        = json.loads(data.get("image_specs", "{}"))
        attributes         = json.loads(data.get("attributes", "{}"))
        inspirational_tags = json.loads(data.get("inspirational_tags", "[]"))

        theme             = data.get("theme", "")
        background_effect = data.get("background_effect", "")
        action            = data.get("action", "")

        # ── File uploads ──────────────────────────────────────────────────
        input_images        = _read_uploaded_files(request.files.getlist("input_images"))
        inspirational_images = _read_uploaded_files(request.files.getlist("inspirational_images"))

        logger.info("=" * 60)
        logger.info("🖼️  IMAGE-ONLY GENERATION REQUEST")
        logger.info(f"   Image number  : {image_number}")
        logger.info(f"   Product       : {attributes.get('product', '—')}")
        logger.info(f"   Subcategory   : {attributes.get('subcategory', '—')}")
        logger.info(f"   Dimensions    : {image_specs.get('dimensions', 'not set')}")
        logger.info(f"   Bg effect     : {background_effect}")
        logger.info(f"   Input images  : {len(input_images)}")
        logger.info(f"   Inspiration   : {len(inspirational_images)}")
        logger.info("=" * 60)

        # Parse target output dimensions from user input
        target_dims = _parse_dimensions(image_specs)
        if target_dims:
            logger.info(f"📏 Target output size: {target_dims[0]}×{target_dims[1]}")

        # ── Build prompt via dedicated image-only prompt builder ──────────
        # Completely isolated from the infographic prompt pipeline.
        # Pass image counts so prompt can reference them explicitly.
        final_prompt = build_image_only_prompt(
            image_number=image_number,
            image_specs=image_specs,
            attributes=attributes,
            theme=theme,
            background_effect=background_effect,
            action=action,
            inspirational_tags=inspirational_tags,
            num_input_images=len(input_images),
            num_inspirational_images=len(inspirational_images),
        )

        # ── Call Gemini ───────────────────────────────────────────────────
        # Content is interleaved: [prompt_text, label, img1, label, img2, ...]
        # so Gemini clearly knows which images are products vs style refs.
        from PIL import Image as PILImage

        gemini = _get_image_only_model()
        content = [final_prompt]

        # Product images — up to 6 supported
        # Upsample small images so Gemini has enough resolution to read label text sharply.
        MIN_PRODUCT_PX = 1024  # minimum longest-side pixels fed to Gemini
        for i, raw in enumerate(input_images[:6]):
            img = PILImage.open(io.BytesIO(raw)).convert("RGB")
            pw, ph = img.size
            longest = max(pw, ph)
            if longest < MIN_PRODUCT_PX:
                scale = MIN_PRODUCT_PX / longest
                img = img.resize((round(pw * scale), round(ph * scale)), PILImage.LANCZOS)
                logger.info(f"🖼️  Product image {i+1}: upsampled {pw}×{ph} → {img.size} for label sharpness")
            else:
                logger.info(f"🖼️  Product image {i+1}: {img.size}")
            content.append(
                f"PRODUCT IMAGE {i+1} — REPRODUCE THIS PRODUCT WITH PIXEL-PERFECT ACCURACY:\n"
                f"  • Shape: copy the EXACT 3-D form and silhouette — do NOT change it\n"
                f"  • Label text: EVERY character VERBATIM — razor-sharp, crisp, fully legible\n"
                f"  • Colors, finish, logo: IDENTICAL to this image\n"
                f"  • The label must look like a macro-lens close-up shot — sharp enough to read"
            )
            content.append(img)

        # Inspirational / style-reference images — up to 4 supported
        for i, raw in enumerate(inspirational_images[:4]):
            img = PILImage.open(io.BytesIO(raw))
            logger.info(f"✨ Style reference {i+1}: {img.size}")
            content.append(f"STYLE REFERENCE IMAGE {i+1} — use for composition, lighting, and aesthetic inspiration ONLY (do not copy these products):")
            content.append(img)

        generation_config = {
            "temperature": 0.2,   # lower = more faithful, less hallucinated text
            "max_output_tokens": 8192,
            "top_p": 0.92,
        }

        response = gemini.generate_content(
            content,
            generation_config=generation_config,
        )

        # ── Extract image from response ───────────────────────────────────
        result_image = None
        for cand in response.candidates:
            for part in cand.content.parts:
                if hasattr(part, "inline_data") and part.inline_data is not None and part.inline_data.data:
                    result_image = PILImage.open(io.BytesIO(part.inline_data.data))
                    logger.info(f"✅ Gemini returned image: {result_image.size}")
                    break
            if result_image:
                break

        if result_image is None:
            logger.error("❌ Gemini returned no image data")
            return jsonify({"success": False, "error": "Gemini returned no image"}), 500

        # ── Fit to exact user-specified dimensions (cover crop — no distortion) ──
        result_image = result_image.convert("RGB")

        if target_dims:
            w, h = target_dims
            if result_image.size != (w, h):
                logger.info(
                    f"🔄 Smart-fit: {result_image.size} → ({w}, {h})  "
                    f"[scale-to-FIT + blurred-background fill — products never cropped]"
                )
                result_image = _smart_fit(result_image, w, h, PILImage)
                logger.info(f"✅ Output fitted to {result_image.size}")

        buf = io.BytesIO()
        result_image.save(buf, format="PNG", compress_level=1)  # lossless, fast compress → max visual quality
        image_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

        logger.info(f"✅ Image-only generation complete — {len(image_b64) // 1024} KB")

        # ── Upload to Google Cloud Storage ────────────────────────────────
        # Generate filename with product info and timestamp
        product = attributes.get("product", "product").replace(" ", "_")[:30]
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        image_filename = f"main_image_{product}_{image_number}_{timestamp}.png"
        
        # Upload to GCS with subfolder structure
        gcs_url = upload_image_from_pil(
            result_image,
            image_name=image_filename,
            subfolder="main-images",
            format="PNG"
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
            status="",
            timestamp=datetime.utcnow()
        )

        return jsonify({
            "success": True,
            "image": image_b64,
            "gcs_url": gcs_url,
            "message": f"Image {image_number} generated successfully (no overlay)",
        })

    except Exception as e:
        logger.error(f"❌ Image-only generation error: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500

@generate_image_only_bp.route("/api/approve-image", methods=["POST"])
def approve_image():
    """
    Update image status to 'Approved' when user clicks approve button.
    
    Body:
        {
            "email": "user@example.com",
            "gcs_link": "gs://listro-image-store/...",
            "status": "Approved"
        }
    
    Response:
        { success: true, message: "Status updated" }
    """
    try:
        data = request.get_json()
        email = data.get("email")
        gcs_link = data.get("gcs_link")
        status = data.get("status", "Approved")
        
        if not email or not gcs_link:
            return jsonify({
                "success": False,
                "error": "email and gcs_link are required"
            }), 400
        
        # Update status in BigQuery
        from utils.bigquery_logger import update_imagen_status
        success = update_imagen_status(email, gcs_link, status)
        
        if success:
            return jsonify({
                "success": True,
                "message": f"Image status updated to '{status}'"
            })
        else:
            return jsonify({
                "success": False,
                "error": "Failed to update status"
            }), 500
    
    except Exception as e:
        logger.error(f"❌ Approve endpoint error: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500