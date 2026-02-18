"""
Prompt Builder for Listro Imagen
--------------------------------
This file generates all AI prompts for the 5 infographic types.

Inputs:
- image_specs → dict of all values from left panel
- attributes → dict from Attributes section
- theme → selected theme (Outdoor, Office, Home…)
- background_effect → smoky/sparkle/sunlight/moonlight
- action → action type
- font_type → selected font
- inspirational_tags → list of keywords
- infographic_type → 1–5

Output:
A clean, descriptive prompt for Gemini.
"""

import textwrap

# Master rules (identical for all infographics)
MASTER_VISUAL_STYLE = """
🚫🚫🚫 CRITICAL REQUIREMENT - NO TEXT WHATSOEVER 🚫🚫🚫

You are generating a PRODUCT PHOTOGRAPHY IMAGE ONLY - NOT a graphic design.
This is a PHOTOGRAPH, not a poster, not an advertisement, not a graphic.

ABSOLUTELY FORBIDDEN - DO NOT INCLUDE:
❌ NO text of any kind - ZERO LETTERS, ZERO WORDS
❌ NO numbers (0-9)
❌ NO percentages (%)
❌ NO statistics
❌ NO headings or titles
❌ NO bullet points or lists
❌ NO labels, captions, or descriptions
❌ NO ingredient lists or product descriptions
❌ NO "infused with..." or "contains..." or "made with..." text
❌ NO bottom captions or footer text
❌ NO marketing copy or taglines
❌ NO typography or fonts
❌ NO letters (A-Z, a-z) in ANY language
❌ NO words in English, Hindi, or any other language
❌ NO symbols that look like text
❌ NO graphic overlays with text
❌ NO fake UI elements or infographics
❌ NO watermarks or branding text
❌ NO product information overlays
❌ NO ingredient information visible on screen
❌ NO readable text on product packaging (blur/hide any visible text)

CRITICAL: If you see yourself wanting to add "Infused with...", "Contains...", "Made with...", 
or ANY descriptive text at the bottom or anywhere - STOP! DO NOT ADD IT! This is FORBIDDEN!

REQUIRED COMPOSITION:
✅ Pure product photography only - NO TEXT ANYWHERE
✅ Product positioned to leave CLEAN EMPTY SPACE on at least one side
✅ CRITICAL BACKGROUND REQUIREMENT:
   - LEFT side OR RIGHT side MUST have plain, uniform background
   - Plain backgrounds: solid wall, gradient, sky, clean surface, bokeh, soft blur
   - NO complex objects, patterns, or details on sides where text will go
   - Examples: white wall, gray backdrop, blue sky, soft gradient, uniform blur
   - The plain side should be at least 40% of the image width
✅ Professional studio lighting with RAZOR-SHARP FOCUS on product
✅ ULTRA HIGH RESOLUTION - minimum 1024 pixels, prefer 1536+ pixels
✅ CRYSTAL CLEAR SHARPNESS - no blur, no soft focus, pin-sharp detail
✅ Product must be PERFECTLY IN FOCUS with crisp edges
✅ Realistic materials and textures with high detail
✅ Natural shallow depth of field (background can have natural bokeh only)
✅ Cinematic color grading with vivid colors

🎨 COMPOSITION EXAMPLES (Good):
✅ Product on LEFT, plain wall/sky/gradient on RIGHT
✅ Product on RIGHT, clean background on LEFT
✅ Product in CENTER-LEFT, empty space on RIGHT side
✅ Product with props on one side, clean uniform background on other side
⚠️ CRITICAL: Generate ONE SINGLE SCENE ONLY - NOT a collage or multiple scenes
⚠️ DO NOT create multiple variations or lifestyle scenarios in one image
⚠️ NO horizontal/vertical splits showing different scenes
⚠️ Generate ONE unified photograph with ONE cohesive scene

❌ COMPOSITION EXAMPLES (Bad - Avoid):
❌ Complex patterns or textures on both sides
❌ Multiple objects scattered across entire image
❌ Busy backgrounds with no clean areas
❌ Text-unfriendly compositions with clutter everywhere
❌ Collages or multiple scenes stacked/tiled together
❌ Split-screen showing different lifestyle scenarios
❌ Multiple product demonstrations in one image

🎯 PRODUCT FOCUS REQUIREMENTS:
✅ Show ONLY THE MAIN PRODUCT - this is the hero of the image
✅ The product should be the SOLE FOCUS - no other products visible
✅ Show the COMPLETE product AS IT WOULD BE SOLD:
   - If it's a packaged product (salt packet, box, pouch) → Show the COMPLETE PACKAGE
   - If it's a bottled product (shampoo, oil, lotion) → Show the COMPLETE BOTTLE
   - If it's a jarred product (cream, gel) → Show the COMPLETE JAR
   - DO NOT show only the contents - show the container/packaging too
⚠️ CRITICAL: User uploaded product reference - generate a beautiful, professional version
   that shows the SAME TYPE of product with its COMPLETE packaging/container
✅ Props are allowed: ingredients (raspberries, vanilla, oils), natural elements (leaves, flowers)
✅ Accessories are allowed: applicators, tools, brushes (if relevant to usage)
❌ NO other product bottles, packages, or containers
❌ NO competing products or similar items
❌ NO product collections or multiple products
❌ DO NOT show alternative products or variants
❌ DO NOT show just the inner contents - always show the packaging/container
⚠️ Example: If reference shows salt packet → generate beautiful photo of COMPLETE salt packet (not loose salt)

This is a BASE PHOTOGRAPH. Text will be added by a professional typography engine afterward.
Generate ONLY the photographic scene with the product and props. ZERO TEXT. ZERO WORDS. ZERO LETTERS.

⚠️ FINAL WARNING: If this image contains ANY visible text, numbers, or words, it will be REJECTED.
Generate a pure photograph with absolutely no text elements of any kind.
"""

# Mapping: infographic type → description
INFOGRAPHIC_PURPOSE = {
    1: "Use Cases / Benefits",
    2: "Key Ingredients / USPs",
    3: "Relevance / Statistics / Product in Action",
    4: "Marketing Quotes",
    5: "Comparison Infographic",
}


def format_list(lst):
    """ Converts list → comma readable string """
    return ", ".join([x.strip() for x in lst if x.strip()])


def build_prompt(
    infographic_type: int,
    image_specs: dict,
    attributes: dict,
    theme: str,
    background_effect: str,
    action: str,
    font_type: str,
    inspirational_tags: list,
):
    """
    Builds the generation prompt for Gemini.
    """

    spec_text = ", ".join([f"{k}: {v}" for k, v in image_specs.items() if v])
    attr_text = ", ".join([f"{k}: {v}" for k, v in attributes.items() if v])

    inspirational_text = format_list(inspirational_tags)
    
    # Check if gender is specified in theme string
    has_gender = theme and ('gender' in theme.lower() or 'male' in theme.lower() or 'female' in theme.lower())
    
    # Build human model instruction
    if has_gender:
        human_instruction = f"- Model/Person: {theme} (if gender specified)"
    else:
        human_instruction = """- Model/Person: NO HUMAN MODEL - NO people, NO hands, NO body parts
  ⚠️ CRITICAL: Since no gender is selected, DO NOT include any human models, people, hands, or body parts in the image.
  Show ONLY the product with props/ingredients/accessories."""
    
    # Extract explicitly mentioned ingredients/props from attributes
    allowed_props = []
    key_ingredients = attributes.get('keyIngredients', '') or attributes.get('key_ingredients', '')
    benefits = attributes.get('benefits', '')
    product_name = attributes.get('product', '')
    
    # Parse ingredients from keyIngredients field
    if key_ingredients:
        # Split by newlines and filter out bullets
        ingredient_lines = [line.strip().replace('•', '').strip() 
                          for line in key_ingredients.split('\n') 
                          if line.strip() and not line.strip().startswith('•')]
        allowed_props.extend(ingredient_lines)
    
    # Parse from benefits if it mentions specific items
    if benefits:
        benefit_lines = [line.strip() for line in benefits.split('\n') if line.strip()]
        allowed_props.extend(benefit_lines)
    
    # Build props instruction
    if allowed_props:
        props_list = ", ".join(allowed_props[:10])  # Limit to first 10 items
        props_instruction = f"""
🎨 ALLOWED PROPS (ONLY these items mentioned by user):
✅ {props_list}
✅ Natural elements directly related to the above ingredients
⚠️ ONLY show props that are explicitly mentioned above - NO other items
❌ DO NOT add random ingredients, props, or accessories not listed
❌ DO NOT assume or invent additional elements"""
    else:
        props_instruction = """
🎨 PROPS POLICY:
❌ NO props, ingredients, or accessories (none were specified by user)
✅ Show ONLY the product itself in a clean, minimal composition
⚠️ Do not add any additional items unless explicitly mentioned in product information"""

    return textwrap.dedent(
        f"""
        {MASTER_VISUAL_STYLE}

        Product Information:
        {attr_text}

        Scene Composition:
        - Environment: {theme if theme else 'Studio'}
        - Lighting: {background_effect}
        - Subject action: {action}
        - Style: {inspirational_text}
        {human_instruction}
        {props_instruction}
        
        Target Use: {INFOGRAPHIC_PURPOSE.get(infographic_type, "Product showcase")}

        GENERATE: A clean product photograph with the product on the left side and clean empty space on the right.
        
        ⚠️ REMINDER: This is PHOTOGRAPHY ONLY. Zero text. Zero numbers. Zero graphics. Pure product image.
        """
    ).strip()
