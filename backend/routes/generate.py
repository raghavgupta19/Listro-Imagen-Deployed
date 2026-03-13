"""
Flask Blueprint — Image Generation API
--------------------------------------
Routes:
POST /generate
"""

import base64
import json
import logging
from flask import Blueprint, request, jsonify

from ai.image_generator import generate_infographic, generate_infographic_with_vision_layout

generate_bp = Blueprint("generate", __name__)
logger = logging.getLogger(__name__)


def read_uploaded_files(file_list):
    """
    Convert uploaded files to raw bytes.
    Returns a list of bytes.
    """
    output = []
    if not file_list:
        return output

    for f in file_list:
        try:
            output.append(f.read())
            f.seek(0)
        except:
            continue
    return output


@generate_bp.route("/generate", methods=["POST"])
def generate():
    """
    Handles infographic generation request.
    """

    try:
        data = request.form.to_dict(flat=True)

        # REQUIRED FIELDS
        infographic_type = int(data.get("infographic_type"))
        overlay_text = data.get("overlay_text", "")

        # Complex fields passed as JSON strings
        image_specs = json.loads(data.get("image_specs", "{}"))
        attributes = json.loads(data.get("attributes", "{}"))
        inspirational_tags = json.loads(data.get("inspirational_tags", "[]"))

        # Overlay engine fields
        overlay_type = data.get("overlay_type", None)
        overlay_data = json.loads(data.get("overlay_data", "{}"))
        
        # Prompt field
        prompt = data.get("prompt", "")

        theme = data.get("theme", "")
        background_effect = data.get("background_effect", "")
        action = data.get("action", "")
        font_type = data.get("font_type", "")

        # File uploads
        input_images = read_uploaded_files(request.files.getlist("input_images"))
        inspirational_images = read_uploaded_files(request.files.getlist("inspirational_images"))

        # ===== LOGGING INCOMING REQUEST =====
        logger.info("="*60)
        logger.info("🚀 NEW IMAGE GENERATION REQUEST")
        logger.info(f"📊 Infographic Type: {infographic_type}")
        logger.info(f"🎨 Overlay Type: {overlay_type}")
        logger.info(f"📝 Overlay Data: {json.dumps(overlay_data, indent=2)}")
        logger.info(f"💬 Prompt (first 200 chars): {prompt[:200]}..." if len(prompt) > 200 else f"💬 Prompt: {prompt}")
        logger.info(f"🖼️  Input Images: {len(input_images)}")
        logger.info(f"✨ Inspiration Images: {len(inspirational_images)}")
        logger.info(f"📐 Image Specs: {json.dumps(image_specs, indent=2)}")
        logger.info(f"🎭 Theme: {theme}")
        logger.info(f"🌈 Background Effect: {background_effect}")
        logger.info(f"🏃 Action: {action}")
        logger.info(f"🔤 Font Type: {font_type}")
        logger.info("="*60)

        if infographic_type not in [1, 2, 3, 4, 5]:
            logger.error(f"❌ Invalid infographic type: {infographic_type}")
            return jsonify({"success": False, "error": "Invalid infographic type"}), 400

        logger.info("🎬 Starting VISION-GUIDED 3-STEP image generation...")
        
        result = generate_infographic_with_vision_layout(
            infographic_type=infographic_type,
            image_specs=image_specs,
            attributes=attributes,
            theme=theme,
            background_effect=background_effect,
            action=action,
            font_type=font_type,
            inspirational_tags=inspirational_tags,
            input_images=input_images,
            inspirational_images=inspirational_images,
            overlay_text=overlay_text,
            overlay_type=overlay_type,
            overlay_data=overlay_data,
            prompt=prompt,
        )
        
        logger.info("✅ Image generation completed successfully")
        logger.info("="*60)

        return jsonify(result)

    except Exception as e:
        logger.error("="*60)
        logger.error(f"❌ ERROR: {str(e)}")
        logger.exception("Full stack trace:")
        logger.error("="*60)
        return jsonify({"success": False, "error": str(e)}), 500
