"""
Image-Only Prompt Builder
--------------------------
Dedicated prompt builder for the "Only Image" module.

Generates clean, text-free ecommerce product photos via Gemini.
Text will be added later in Photoshop over the background.

Key design principles:
  - ALL input product images appear in the output, completely unchanged
  - Inspirational images guide only style/composition (products not copied)
  - Background is naturally beautiful with text-friendly areas (no hard empty boxes)
  - Output aspect ratio matches user-specified canvas dimensions
"""

import re


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

_SOLID_COLOR_MAP = {
    ("food", "beverage", "grocery", "kitchen", "cooking"):
        "warm cream or soft beige",
    ("beauty", "cosmetic", "skincare", "makeup", "personal care"):
        "soft pastel pink, light lavender, or clean white",
    ("electronic", "tech", "gadget", "computer", "mobile"):
        "dark navy blue, charcoal gray, or matte black",
    ("fashion", "clothing", "apparel", "wear", "textile"):
        "neutral gray, soft taupe, or powder blue",
    ("home", "furniture", "decor", "living"):
        "warm off-white, sage green, or soft terracotta",
    ("sport", "fitness", "gym", "athletic", "exercise"):
        "vibrant coral, electric blue, or charcoal gray",
    ("health", "wellness", "medical", "vitamin", "supplement"):
        "clean white, mint green, or sky blue",
}


def _solid_color(attributes: dict) -> str:
    combined = (
        (attributes.get("subcategory", "") + " " + attributes.get("product", "")).lower()
    )
    for keywords, color in _SOLID_COLOR_MAP.items():
        if any(k in combined for k in keywords):
            return color
    return "soft neutral gray or clean white"


def _parse_wh(image_specs: dict):
    """Return (width, height) from image_specs['dimensions'] or None."""
    dims_str = image_specs.get("dimensions", "").strip()
    if not dims_str or dims_str.lower() in ("", "custom", "select"):
        return None
    m = re.match(r"(\d+)\s*[xX×]\s*(\d+)", dims_str)
    if m:
        return int(m.group(1)), int(m.group(2))
    return None


def _aspect_description(w: int, h: int) -> str:
    ratio = w / h
    if ratio > 2.5:
        return "ultra-wide horizontal banner"
    if ratio > 1.4:
        return "wide landscape / banner"
    if ratio > 1.1:
        return "standard landscape"
    if ratio > 0.9:
        return "square"
    if ratio > 0.6:
        return "portrait"
    return "tall portrait / story format"


def _scene_subject_block(theme: str, action: str) -> tuple:
    """
    Build two strings from the selected theme attributes:
      scene_mandatory  — full MANDATORY SCENE SUBJECT section for the prompt
      settings_line    — one-liner for the SCENE SETTINGS table
    Handles all combos: gender only, action only, both, neither.
    """
    # ── Parse gender ────────────────────────────────────────────────────
    gender = ""
    for part in theme.split(","):
        if "gender:" in part.lower():
            gender = part.split(":", 1)[-1].strip().lower()
            break
    has_gender = bool(gender) and gender not in ("none", "null", "n/a", "")

    # ── Parse environment ──────────────────────────────────────────────
    env_raw = "Studio"
    for part in theme.split(","):
        if "environment:" in part.lower():
            env_raw = part.split(":", 1)[-1].strip()
            break
    env_clean = env_raw.replace("-", " ").strip()

    # ── Format action ───────────────────────────────────────────────────
    action_clean = action.replace("-", " ").strip().lower() if action else ""
    has_action   = bool(action_clean)

    # ── Build directive ─────────────────────────────────────────────────
    if has_gender and has_action:
        subject  = f"a {gender} person"
        scene_mandatory = (
            f"⚠️  MANDATORY SCENE SUBJECT — THIS IS NON-NEGOTIABLE:\n"
            f"   The image MUST show {subject} who is ACTIVELY {action_clean} \n"
            f"   with / using the product(s) in a {env_clean} setting.\n"
            "\n"
            f"   • A clearly visible {gender} person must appear in the scene\n"
            f"   • They must be ACTIVELY IN THE ACT of {action_clean} — not just holding or posing\n"
            f"   • The product(s) must be clearly visible and central to the {action_clean} action\n"
            f"   • Environment must look like a real, premium {env_clean}\n"
            f"   • This is a LIFESTYLE PHOTOGRAPH — person + product in action, not a static display\n"
            f"   • Lighting, props, and wardrobe should be natural and appropriate for {action_clean}\n"
            f"   ⛔ Do NOT generate a static product-only shot.\n"
            f"      The scene MUST contain {subject} actively {action_clean} with the product."
        )
        settings_line = (
            f"- Scene subject    : {gender.capitalize()} person ACTIVELY {action_clean} with the product\n"
            f"- Environment      : {env_clean}\n"
            f"- Photography type : lifestyle action shot"
        )

    elif has_gender:
        subject = f"a {gender} person"
        scene_mandatory = (
            f"⚠️  MANDATORY SCENE SUBJECT — THIS IS NON-NEGOTIABLE:\n"
            f"   The image MUST feature {subject} naturally interacting with or showcasing\n"
            f"   the product(s) in a {env_clean} setting.\n"
            "\n"
            f"   • A clearly visible {gender} person must appear in the scene\n"
            f"   • Show their hands, arms, or full body naturally engaging with the product\n"
            f"   • Environment: {env_clean}\n"
            f"   • Lifestyle photograph — person and product together in a premium real-looking scene\n"
            f"   ⛔ Do NOT generate a product-only shot — {subject} must be clearly visible."
        )
        settings_line = (
            f"- Scene subject    : {gender.capitalize()} model naturally shown with product\n"
            f"- Environment      : {env_clean}\n"
            f"- Photography type : lifestyle"
        )

    elif has_action:
        scene_mandatory = (
            f"⚠️  MANDATORY SCENE ACTION — THIS IS NON-NEGOTIABLE:\n"
            f"   The scene must clearly depict the action of {action_clean} involving the product(s).\n"
            "\n"
            f"   • Show the product actively being used in {action_clean}\n"
            f"   • Include props, context, and environment elements that clearly communicate '{action_clean}'\n"
            f"   • Hands and forearms may be shown if it makes the action clear\n"
            f"   • Environment: {env_clean}\n"
            f"   ⛔ A static product-on-surface display is NOT acceptable if an action is specified."
        )
        settings_line = (
            f"- Scene subject    : Action scene — {action_clean} shown with product\n"
            f"- Environment      : {env_clean}\n"
            f"- Photography type : action / lifestyle"
        )

    else:
        # No person, no action — pure product display
        scene_mandatory = (
            "SCENE TYPE: Clean product display shot.\n"
            "   • NO people, hands, arms, or body parts\n"
            "   • Products displayed on a premium surface (marble, wood, glass, fabric)\n"
            f"  • Environment: {env_clean}"
        )
        settings_line = (
            f"- Scene subject    : Products only — no people\n"
            f"- Environment      : {env_clean}\n"
            f"- Photography type : product display / still life"
        )

    return scene_mandatory, settings_line


def _environment_text(theme: str) -> str:
    for part in theme.split(","):
        if "environment:" in part.lower():
            return part.split(":", 1)[-1].strip()
    return "Studio"


def _lighting_text(background_effect: str, attributes: dict) -> str:
    if not background_effect:
        return "Professional studio lighting"
    if background_effect.lower() in ("solid-color-background", "solid color background"):
        return f"Studio lighting with {_solid_color(attributes)} solid background"
    return background_effect.replace("-", " ").title()


# ─────────────────────────────────────────────────────────────────────────────
# MAIN BUILDER
# ─────────────────────────────────────────────────────────────────────────────

def build_image_only_prompt(
    image_number: int,
    image_specs: dict,
    attributes: dict,
    theme: str,
    background_effect: str,
    action: str,
    inspirational_tags: list,
    num_input_images: int = 0,
    num_inspirational_images: int = 0,
) -> str:
    """
    Build a Gemini prompt for clean product image generation (no overlay).
    """

    # -- Attribute text --
    product_name = attributes.get("product", "").strip()
    subcategory  = attributes.get("subcategory", "").strip()

    attr_lines = []
    if product_name:
        attr_lines.append(f"Product      : {product_name}")
    if subcategory:
        attr_lines.append(f"Subcategory  : {subcategory}")
    attr_text = "\n".join(attr_lines) if attr_lines else "Product details not provided"

    # -- Canvas / dimensions --
    wh = _parse_wh(image_specs)
    if wh:
        w, h = wh
        aspect_desc = _aspect_description(w, h)
        canvas_line = f"{w}×{h} pixels  ({aspect_desc})"

        if w > h * 1.5:
            aspect_note = f"""You are composing a WIDE HORIZONTAL E-COMMERCE BANNER ({w}×{h} px — {aspect_desc}).

COMPOSITION — THIS IS CRITICAL:
* Imagine the frame is VERY WIDE and SHORT — like a cinema letterbox
* ALL products must be arranged in a HORIZONTAL ROW spanning the FULL WIDTH of the frame
* Products sit on a surface (marble counter, wooden table, glass shelf, studio plinth) at the BOTTOM of the frame
* Stagger them naturally — some slightly taller, some shorter, some slightly in front — but ALL visible, ALL across the full width
* The surface and products should occupy the LOWER 55–65% of the frame
* The UPPER 35–45% of the frame is the background scene rising above the products: blurred room, nature, sky, gradient light
* This upper background zone will have text added later — it must be tonally clean and beautiful

REFERENCE STYLE: Think of Amazon e-commerce banners — products lined up across a wooden table or marble counter, blurred living room or nature scene above and behind them, text space in the upper-left area.

DO NOT group all products on the right side only — they must span edge to edge."""

        elif h > w * 1.2:
            aspect_note = f"""You are composing a PORTRAIT / STORY frame ({w}×{h} px — {aspect_desc}).

* Place ALL products in the LOWER 55–65% of the canvas, on a surface, cleanly lit
* The UPPER 35–45% is the background scene — atmospheric, slightly defocused, naturally calmer — this is where text will be placed
* Background should flow continuously from behind the products upward; it is NOT a blank panel but a rich, beautiful continuation of the scene"""

        else:
            aspect_note = f"""You are composing a {'SQUARE' if abs(w/h - 1) < 0.15 else 'LANDSCAPE'} frame ({w}×{h} px — {aspect_desc}).

* Place ALL products together as a centered or slightly right-of-center group, on a surface
* Background wraps naturally around the products with depth, atmosphere, and soft bokeh
* Leave visual breathing room above and to the left of the products — background is naturally calmer in those areas"""

    else:
        canvas_line = "Standard (1000×1000)"
        aspect_note = "Balanced composition — products centered on a surface with rich atmospheric background."

    # -- Spec text --
    spec_parts = [f"{k}: {v}" for k, v in image_specs.items() if v]
    spec_text  = ", ".join(spec_parts) or "Standard"

    # -- Tags --
    tag_text = (
        ", ".join(t.strip() for t in inspirational_tags if t.strip())
        or "professional, clean, premium ecommerce"
    )

    # -- Scene details --
    environment = _environment_text(theme)
    lighting    = _lighting_text(background_effect, attributes)
    action_text = action.replace("-", " ").title() if action else "Display / showcase"
    scene_mandatory, settings_line = _scene_subject_block(theme, action)

    if num_input_images == 0:
        product_img_section = (
            "WARNING: No product images were uploaded.\n"
            "Generate a professional ecommerce photo of the product described above.\n"
            "Use your best judgment for product appearance, keeping it realistic."
        )
    elif num_input_images == 1:
        product_img_section = (
            "PRODUCT IMAGE (1 image — attached right after this prompt)\n"
            "═══════════════════════════════════════════════════════════════\n"
            "⚠️  PRODUCT FIDELITY IS THE SINGLE MOST IMPORTANT RULE IN THIS ENTIRE PROMPT.\n"
            "    EVERY OTHER INSTRUCTION IS SECONDARY TO EXACT PRODUCT REPRODUCTION.\n"
            "═══════════════════════════════════════════════════════════════\n"
            "\n"
            "▶ STEP 1 — STUDY THE PRODUCT IMAGE EXHAUSTIVELY BEFORE GENERATING:\n"
            "  • Trace the exact outer silhouette of the product with your eyes\n"
            "  • Identify the precise 3-D shape: is it oval? cylindrical? flat? angular? ribbed?\n"
            "  • Read EVERY word, letter, and number printed on the label/packaging — verbatim\n"
            "  • Note the exact font style, text position, and hierarchy on the label\n"
            "  • Note the exact color scheme: primary, secondary, accent, metallic finishes\n"
            "  • Note the exact logo design, icon, or brand mark position\n"
            "  • Note the finish: glossy, matte, frosted, metallic, transparent, etc.\n"
            "\n"
            "▶ STEP 2 — SHAPE LOCK (ZERO TOLERANCE):\n"
            "  The 3-D form and silhouette of the product container/bottle/jar/box MUST be\n"
            "  reproduced with PIXEL-LEVEL ACCURACY.\n"
            "  • If the input product is OVAL/ELLIPTICAL → output must be OVAL/ELLIPTICAL\n"
            "  • If it is TALL and SLIM → it must remain TALL and SLIM\n"
            "  • If it is ROUND/SPHERICAL → it must stay ROUND/SPHERICAL\n"
            "  • If it has a FLAT DISC top → that exact flat disc must appear\n"
            "  • Do NOT round corners that are sharp. Do NOT slim curves that are wide.\n"
            "  • The aspect ratio (height:width) of the product silhouette must match exactly.\n"
            "  ⛔ NEVER normalize, simplify, or 'improve' the product shape.\n"
            "     Output shape ≠ input shape = FAILURE.\n"
            "\n"
            "▶ STEP 3 — LABEL TEXT LOCK (VERBATIM — ZERO TOLERANCE):\n"
            "  Every single character of text on the product label MUST be reproduced exactly.\n"
            "  • Brand name: EXACT spelling, EXACT capitalisation, EXACT font weight\n"
            "  • Product name/tagline: EXACT words in EXACT order\n"
            "  • Any sub-text, ingredient list, weight/volume info: reproduced verbatim\n"
            "  • Text position on the label: SAME zone as in the input (top, centre, bottom)\n"
            "  • Text colour: EXACT match to input (gold, white, black, etc.)\n"
            "  ⛔ Do NOT paraphrase, reword, or 'clean up' any text on the product.\n"
            "     Any changed, missing, or incorrect text = FAILURE.\n"
            "\n"
            "▶ STEP 3b — LABEL TEXT SHARPNESS & LEGIBILITY (CRITICAL):\n"
            "  The label text in the OUTPUT must be RAZOR-SHARP, CRISP, and FULLY LEGIBLE.\n"
            "  • Render the product label as if captured with a MACRO LENS in perfect focus\n"
            "  • Every character — including the smallest sub-text — must have CLEAN, HARD EDGES\n"
            "  • No motion blur, no depth-of-field blur, no soft glow on the text itself\n"
            "  • Metallic/foil text (gold, silver) must look engraved or hot-stamped: crisp shine\n"
            "  • The label panel itself must be pin-sharp — only the BACKGROUND may be defocused\n"
            "  • Imagine you are rendering the label at 4K resolution in a product close-up shot\n"
            "  • Each letter must be readable if someone zooms into the product area of the image\n"
            "  ⛔ Blurry, smeared, or illegible label text = FAILURE.\n"
            "     If the text on the label is not readable, the image is rejected.\n"
            "\n"
            "▶ STEP 4 — COLOR, FINISH & LOGO LOCK:\n"
            "  • All colors on the product must be IDENTICAL to the input photo\n"
            "  • Metallic/matte/glossy/frosted finishes must be IDENTICAL\n"
            "  • Logo design, icon placement, and brand symbol: IDENTICAL\n"
            "  • Packaging design panels, stripes, patterns: IDENTICAL\n"
            "  ⛔ Do NOT alter any visual element of the product. Products are SACRED.\n"
            "\n"
            "WHAT YOU ARE DOING: You are placing THIS exact product into a new beautiful background.\n"
            "You are NOT redesigning, recreating, or reimagining it. It must be indistinguishable\n"
            "from the input image when the product area is compared side-by-side."
        )
    else:
        product_img_section = (
            f"PRODUCT IMAGES ({num_input_images} images — attached right after this prompt)\n"
            "═══════════════════════════════════════════════════════════════\n"
            "⚠️  PRODUCT FIDELITY IS THE SINGLE MOST IMPORTANT RULE IN THIS ENTIRE PROMPT.\n"
            "    EVERY OTHER INSTRUCTION IS SECONDARY TO EXACT PRODUCT REPRODUCTION.\n"
            "═══════════════════════════════════════════════════════════════\n"
            "\n"
            f"CRITICAL: ALL {num_input_images} PRODUCTS MUST APPEAR — NO EXCEPTIONS\n"
            f"* Every product from every one of the {num_input_images} images MUST be present\n"
            f"* Do NOT drop, omit, merge, or replace any product — ALL {num_input_images} must appear\n"
            "\n"
            "▶ FOR EACH PRODUCT — STUDY EXHAUSTIVELY BEFORE GENERATING:\n"
            "  • Trace the exact outer silhouette of each product\n"
            "  • Read EVERY word and character on each product's label — verbatim\n"
            "  • Note the exact font, text position, and hierarchy on each label\n"
            "  • Note the exact 3-D shape, color scheme, and finish of each product\n"
            "\n"
            "▶ SHAPE LOCK — EVERY PRODUCT (ZERO TOLERANCE):\n"
            "  The exact 3-D form and silhouette of each product MUST be reproduced accurately.\n"
            "  • OVAL bottle → must stay OVAL in the output (not round, not cylindrical)\n"
            "  • TALL SLIM bottle → must stay tall and slim\n"
            "  • FLAT LID jar → must retain that flat lid shape\n"
            "  • Each product's height:width aspect ratio must match the input image\n"
            "  ⛔ Do NOT normalize or simplify any product's shape. Shape change = FAILURE.\n"
            "\n"
            "▶ LABEL TEXT LOCK — EVERY PRODUCT (VERBATIM — ZERO TOLERANCE):\n"
            "  Every character of text on every product label must be reproduced exactly.\n"
            "  • Brand name, product name, tagline, sub-text, volume/weight info: ALL verbatim\n"
            "  • Text color, position on the label, and font weight: IDENTICAL to input\n"
            "  ⛔ Do NOT paraphrase, reword, or alter any label text. Changed text = FAILURE.\n"
            "\n"
            "▶ LABEL TEXT SHARPNESS — EVERY PRODUCT (CRITICAL):\n"
            "  The text on EVERY product label must be RAZOR-SHARP and FULLY LEGIBLE in the output.\n"
            "  • Render each product's label as captured by a MACRO LENS in perfect focus\n"
            "  • Every character — including the smallest sub-text — must have CLEAN, HARD EDGES\n"
            "  • No blur, no glow, no smearing on ANY label text\n"
            "  • Metallic/foil text (gold, silver) must look crisp and engraved\n"
            "  • Only the background scene may be defocused — the labels must be pin-sharp\n"
            "  ⛔ Blurry or illegible label text on ANY product = FAILURE.\n"
            "\n"
            "▶ COLOR, FINISH & LOGO LOCK — EVERY PRODUCT:\n"
            "  • All colors, metallic/matte/glossy finishes, logos, icons: IDENTICAL to input\n"
            "  ⛔ Do NOT alter any visual element of any product. Products are SACRED.\n"
            "\n"
            f"Arrange all {num_input_images} products in one single, cohesive, beautiful composition.\n"
            "Maintain realistic scale relationships between all products."
        )

    # -- Inspirational-image section --
    if num_inspirational_images == 0:
        inspo_section = (
            "No style reference images provided.\n"
            "Apply the style tags and scene settings to create a stunning aesthetic result."
        )
    elif num_inspirational_images == 1:
        inspo_section = (
            "STYLE REFERENCE (1 image — attached after the product image(s) — AESTHETIC INSPIRATION ONLY)\n"
            "-------------------------------------------------------\n"
            "USE THIS IMAGE FOR:\n"
            "* Composition style, product placement, and framing ideas\n"
            "* Lighting quality, mood, and shadow treatment\n"
            "* Background color palette, textures, and atmosphere\n"
            "* Overall visual tone and photography style\n"
            "DO NOT reproduce or include the products shown in this reference image.\n"
            "Borrow only the visual language — apply it to the provided product(s)."
        )
    else:
        inspo_section = (
            f"STYLE REFERENCES ({num_inspirational_images} images — attached after product image(s) — AESTHETIC INSPIRATION ONLY)\n"
            "-------------------------------------------------------\n"
            "USE THESE IMAGES FOR:\n"
            "* Composition style, product arrangement, and framing\n"
            "* Lighting quality, mood, shadow treatment, depth of field\n"
            "* Background color palette, textures, props, and atmosphere\n"
            "* Photography style (lifestyle / studio / flat-lay / editorial)\n"
            "DO NOT reproduce or include the products shown in these reference images.\n"
            "Borrow only the visual language — apply it to the provided product(s)."
        )

    # -- Background tone based on effect --
    is_solid = background_effect.lower() in (
        "solid-color-background", "solid color background"
    )
    bg_tone = (
        f"solid {_solid_color(attributes)} — uniform, seamless, infinite backdrop"
        if is_solid
        else "rich, atmospheric, naturally smooth — great tonal depth"
    )

    n_products_label = str(num_input_images) if num_input_images > 0 else "the provided"

    prompt = f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TASK: PREMIUM E-COMMERCE PRODUCT PHOTOGRAPH — SLOT {image_number}/5
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
You are a world-class e-commerce art director and photographer.
Generate a SINGLE, UNIFIED, ultra-high-resolution product photograph
that is visually stunning, premium, and ready for top-tier e-commerce display.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CANVAS & DIMENSIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Target canvas : {canvas_line}
{aspect_note}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PRODUCT INFORMATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{attr_text}
Specs : {spec_text}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{product_img_section}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Mandatory Scene Subject
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{scene_mandatory}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{inspo_section}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
SCENE SETTINGS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{settings_line}
- Lighting / BG      : {lighting}
- Background tone    : {bg_tone}
- Style keywords     : {tag_text}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
BACKGROUND & SCENE DESIGN
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
This image will have PROMOTIONAL TEXT added later in Photoshop.
The text-readable area is created through COMPOSITION (product placement) — not by leaving blank white space.

BACKGROUND MUST BE:
* A rich, full, atmospheric scene — lifestyle room, nature setting, elegant studio, etc.
* Beautiful and premium in its own right — every part of the canvas must look stunning
* The background extends across the ENTIRE canvas, behind and around the products
* Where no products are placed (the left/upper zone), the background is naturally calmer, 
  slightly defocused (bokeh), and tonally smoother — this is what makes it text-friendly
* Use: soft bokeh, gentle light diffusion, gradient color, atmospheric depth of field

SURFACE:
* Products should sit ON a physical surface — marble counter, wooden table, glass shelf, 
  studio plinth, fabric surface — relevant to the product category
* The surface should look premium and real, with soft reflections or shadows

ABSOLUTELY DO NOT:
* Do NOT create a white blank panel or empty rectangular zone
* Do NOT paint solid flat white/gray on one side — the background scene must be there
* Do NOT make the background feel flat or digital — it must feel like real photography

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
OUTPUT REQUIREMENTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
* Ultra-high resolution, razor-sharp product focus with beautiful depth of field
* Professional commercial photography — lighting, shadows, reflections, highlights
* Visually stunning and premium — every pixel must feel intentional
* SINGLE unified scene — products placed on a surface within a rich atmospheric background
* All {n_products_label} product(s) clearly visible, fully in frame, faithfully reproduced
* Style: premium e-commerce banner (Amazon A+ content, luxury brand header)

⭐ LABEL TEXT MUST BE SHARP — THIS IS NON-NEGOTIABLE:
* The product label area must be rendered like a MACRO CLOSE-UP PHOTOGRAPH
* Every letter, number, and symbol on the label must have CRISP, CLEAN EDGES
* Text must be FULLY LEGIBLE at normal zoom — as if reading the actual product
* NO blur, NO softening, NO glow bleeding into the characters
* The depth-of-field blur applies ONLY to the background — NEVER to the product or its label
* If a word is too small to render sharply at the output resolution, ENLARGE that text block
  rather than rendering it blurry — legibility always wins over scale accuracy

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ABSOLUTE PROHIBITIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
* NO text, letters, numbers, words, watermarks, or typography anywhere in the image
* NO text rendered onto or near the products (existing product label/logo IS preserved verbatim)
* NO changing of ANY text already printed on the product label — every character must be exact
* NO changing of the product's shape — oval stays oval, slim stays slim, round stays round
* NO blurry, smeared, or illegible text on any product label — label text must be sharp and readable
* NO inset thumbnails, floating product images, or collage elements
* NO extra products or objects beyond those provided in the product images
* NO changes to any product's color, shape, labels, or design — products are SACRED
* NO flat blank white or gray panels on any side of the image
* NO multi-panel, split-screen, before/after, or collage layouts
* NO invisible/missing products — ALL {n_products_label} must be clearly visible
* NO 'generic' or 'typical' version of the product — ONLY the exact product in the input image

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FINAL CHECK
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✓ Are ALL {n_products_label} product(s) placed on the correct side (right/lower), fully visible? Must be YES
✓ Does EACH product's 3-D shape and silhouette EXACTLY match its input image? Must be YES
✓ Is EVERY word, character, and piece of text on EACH product label verbatim from the input? Must be YES
✓ Is the label text on EVERY product RAZOR-SHARP and fully legible (not blurry)? Must be YES
✓ Are all product colors, metallic finishes, and logos IDENTICAL to the input images? Must be YES
✓ Is the background a rich, atmospheric, real-looking scene (not a blank panel)? Must be YES
✓ Is the opposite zone (left/upper) naturally calmer and text-friendly due to composition? Must be YES
✗ Any text, numbers, or words visible in the BACKGROUND of the image? Must be NO
✗ Any product shape, label text, or color changed from the input? Must be NO
✗ Any label text blurry, smeared, or illegible? Must be NO

NOW GENERATE THE SINGLE, STUNNING, PREMIUM E-COMMERCE PRODUCT PHOTOGRAPH.
""".strip()

    return prompt
