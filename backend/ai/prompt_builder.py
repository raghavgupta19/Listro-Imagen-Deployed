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
import logging

logger = logging.getLogger(__name__)

# Master rules (identical for all infographics)
MASTER_VISUAL_STYLE = """
🚫🚫🚫 CRITICAL REQUIREMENT - NO TEXT WHATSOEVER 🚫🚫🚫

You are generating a COMPLETE BACKGROUND SCENE for product photography.
This is a PURE PHOTOGRAPH - not a poster, not an advertisement, not a graphic design.

ABSOLUTELY FORBIDDEN - DO NOT INCLUDE:
❌ NO text of any kind - ZERO LETTERS, ZERO WORDS, ZERO NUMBERS
❌ NO percentages, statistics, or numerical data
❌ NO headings, titles, captions, or labels
❌ NO bullet points, lists, or text descriptions
❌ NO "infused with...", "contains...", "made with..." text
❌ NO marketing copy, taglines, or promotional text
❌ NO typography or graphic text overlays
❌ NO words in ANY language (English, Hindi, etc.)
❌ NO watermarks or branding text
❌ NO readable text on product packaging → IGNORE THIS. Instead, MAINTAIN ALL ORIGINAL BRANDING AND TEXT on the product.

🚫🚫🚫 ABSOLUTELY FORBIDDEN - NO SEPARATE PRODUCT IMAGES 🚫🚫🚫
❌ NO small floating product thumbnails or inset images
❌ NO miniature product pictures in corners or sides
❌ NO separate product cutouts overlaid on the background
❌ NO product gallery, multiple views, or collage style
❌ NO "featured product" icons or additional product images
⚠️ CRITICAL: The product is INTEGRATED into the background naturally
⚠️ Product is PART OF the environment, not a separate floating element
⚠️ Generate ONE unified scene with product naturally positioned in it

CRITICAL: If you want to add ANY text or descriptive elements - STOP! This is FORBIDDEN!

🎯 BACKGROUND GENERATION APPROACH:
✅ Generate a COMPLETE FULL BACKGROUND SCENE across the entire image canvas
✅ The background should be CLEAN, MINIMAL, and PROFESSIONAL
✅ Product will be naturally positioned as PART OF this background environment
✅ Create ample CLEAN SPACE around the product for text overlay (approximately 2.5x product area)
✅ Background continues uniformly across the entire image - ONE UNIFIED SCENE
✅ NO separate zones or split sections - just one cohesive background

🎯 BACKGROUND STYLE REQUIREMENTS:
✅ CLEAN and MINIMAL - simple, uncluttered backgrounds work best
✅ Options for background:
   - Solid color walls (white, beige, gray, pastels)
   - Soft gradients (subtle color transitions)
   - Clean surfaces (wooden table, marble counter, clean floor)
   - Natural backdrops (sky, soft-focus nature, bokeh backgrounds)
   - Abstract blurred environments (extreme bokeh, color washes)
✅ CRITICAL: Keep backgrounds SIMPLE and NON-DISTRACTING
✅ The background should enhance the product, not compete with it

🎯 PRODUCT INTEGRATION:
✅ Product is NATURALLY POSITIONED within the background scene
✅ Product should look like it BELONGS in this environment
✅ Position product to leave PLENTY OF CLEAN SPACE around it
✅ Clean space should be approximately 2.5 TIMES the product's visual area
✅ This clean space will be used for text overlay - keep it EMPTY and UNIFORM
✅ Product can be:
   - Placed on a surface that's part of the background
   - Floating/suspended naturally in the space
   - Positioned against a clean wall/backdrop
   - Set within a minimal environment

🎯 CRITICAL FOCUS & DEPTH REQUIREMENTS:
✅ PRODUCT MUST BE RAZOR-SHARP - The main product is the absolute hero
✅ Professional studio lighting with PERFECT FOCUS on product only
✅ ULTRA HIGH RESOLUTION - minimum 1024 pixels, prefer 1536+ pixels
✅ CRYSTAL CLEAR SHARPNESS on product - no blur, no soft focus, pin-sharp detail
✅ Product must be PERFECTLY IN FOCUS with crisp edges and high detail
✅ Realistic materials and textures with high detail on product

�🚫🚫 ABSOLUTELY FORBIDDEN - NO ADDITIONAL ITEMS IN BACKGROUND 🚫🚫🚫
❌ NO other products, objects, or manufactured items in the scene
❌ NO props, accessories, or decorative items
❌ NO ingredients, raw materials, or food items scattered around
❌ NO leaves, flowers, stones, or decorative natural elements
❌ NO bottles, containers, packaging, or any other items
❌ NO tools, devices, gadgets, or equipment
❌ NO lifestyle items, accessories, or companion products
⚠️ CRITICAL: The background should be COMPLETELY CLEAN with NO additional items
⚠️ Show ONLY the main product - nothing else should be visible
⚠️ Clean, minimal, professional product photography with empty background

🎯 COMPOSITION GUIDELINES:
✅ Product positioned naturally with ample clean space around it
✅ Clean space approximately 2.5x the product's visual area for text overlay
✅ Simple, uncluttered, professional composition
✅ ONE unified background scene - no split sections or zones
✅ Product is the ONLY visible object - background is EMPTY and CLEAN

❌ AVOID THESE COMPOSITIONS:
❌ Busy backgrounds with multiple objects or patterns
❌ Cluttered scenes with props or decorative elements
❌ Multiple products or product arrangements
❌ Collages, split-screens, or multiple scenes
❌ Text-unfriendly compositions with visual noise

🎯 PRODUCT FOCUS REQUIREMENTS:
✅ Show ONLY THE MAIN PRODUCT - this is the ABSOLUTE HERO
✅ Product should be the DOMINANT and ONLY focal point
✅ Show the COMPLETE product AS IT WOULD BE SOLD:
   - Packaged products → Show the COMPLETE PACKAGE
   - Bottled products → Show the COMPLETE BOTTLE
   - Jarred products → Show the COMPLETE JAR
   - DO NOT show only contents - show the container/packaging
✅ Product must be well-lit, sharply focused, and prominently displayed

📏 SIZE & SPACE REQUIREMENTS:
✅ PRODUCT should be prominent but leave ample clean space
✅ Clean space around product approximately 2.5x product's visual area
✅ Product should be large enough to see clearly but not overwhelming
✅ Balance: product visible and detailed, with plenty of empty space for overlay

🚫🚫🚫 SINGLE PRODUCT ONLY - NO OTHER ITEMS 🚫🚫🚫
⚠️ CRITICAL: Show ONLY the ONE MAIN PRODUCT - absolutely NOTHING ELSE

❌ NO OTHER PRODUCTS OR ITEMS:
❌ Basketball → NO shoes, jerseys, equipment, spray cans, accessories
❌ Shampoo → NO conditioner, soap, cosmetics, beauty products
❌ Laptop → NO phones, tablets, devices, accessories, peripherals
❌ Watch → NO jewelry, accessories, lifestyle items
❌ Salt → NO pepper, spices, seasonings, other containers
❌ ONLY the ONE MAIN PRODUCT - no companion items, no props, no extras
❌ NO multiple units - show only ONE single product
❌ NO other bottles, packages, containers, or manufactured items
⚠️ This is SINGLE PRODUCT photography - not a collection or lifestyle scene

🎯 PRODUCT FOCUS ENFORCEMENT (NON-NEGOTIABLE):
✅ PRODUCT IS THE HERO: Even if models or props are present, the product must be the sharpest, most well-lit object.
✅ STRIKING CONTRAST: Use professional studio lighting (rim lighting, accent lighting) to make the product "pop" from the background.
✅ DEPTH OF FIELD: Use a shallow depth of field (low f-stop look) where the PRODUCT is crystal clear and everything else (including models) is slightly soft-focused.
✅ MODEL ROLE: Models should only be used to demonstrate use, and should NOT overshadow or block the product.

This is a BASE PHOTOGRAPH. Text overlay will be added later using HTML/Playwright.
Generate ONLY the clean background scene with the product naturally positioned.
ZERO TEXT. ZERO ADDITIONAL ITEMS. CLEAN MINIMAL BACKGROUND.

⚠️ FINAL WARNING: If this image contains ANY visible AI-generated text, numbers, or words, it will be REJECTED.
Generate a pure photograph with absolutely no NEW text elements of any kind. Maintain original product labels.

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


def get_solid_background_color(attributes: dict):
    """
    Determine appropriate solid background color based on product type.
    Returns a color instruction for the AI model.
    """
    # Extract product information
    category = attributes.get('category', '').lower()
    subcategory = attributes.get('subcategory', '').lower()
    product = attributes.get('product', '').lower()
    
    # Food & Beverages - warm, appetizing colors
    if any(word in category + subcategory for word in ['food', 'beverage', 'grocery', 'kitchen', 'cooking']):
        return "warm cream or soft beige solid background"
    
    # Beauty & Personal Care - clean, fresh colors
    if any(word in category + subcategory for word in ['beauty', 'cosmetic', 'skincare', 'makeup', 'personal care']):
        return "soft pastel pink, light lavender, or clean white solid background"
    
    # Electronics & Tech - modern, cool colors
    if any(word in category + subcategory for word in ['electronic', 'tech', 'gadget', 'computer', 'mobile']):
        return "dark navy blue, charcoal gray, or matte black solid background"
    
    # Fashion & Apparel - versatile colors
    if any(word in category + subcategory for word in ['fashion', 'clothing', 'apparel', 'wear', 'textile']):
        return "neutral gray, soft taupe, or powder blue solid background"
    
    # Home & Living - cozy, natural colors
    if any(word in category + subcategory for word in ['home', 'furniture', 'decor', 'living']):
        return "warm off-white, sage green, or soft terracotta solid background"
    
    # Sports & Fitness - energetic colors
    if any(word in category + subcategory for word in ['sport', 'fitness', 'gym', 'athletic', 'exercise']):
        return "vibrant coral, electric blue, or charcoal gray solid background"
    
    # Health & Wellness - clean, natural colors
    if any(word in category + subcategory for word in ['health', 'wellness', 'medical', 'vitamin', 'supplement']):
        return "clean white, mint green, or sky blue solid background"
    
    # Default - versatile neutral
    return "soft neutral gray or clean white solid background"


def build_prompt(
    infographic_type: int,
    image_specs: dict,
    attributes: dict,
    theme: str,
    background_effect: str,
    action: str,
    font_type: str,
    inspirational_tags: list,
    position: str = "right"  # Default to right for backward compatibility
):
    """
    Builds the generation prompt for Gemini.
    """

    # Handle None position value
    if position is None:
        position = "right"

    spec_text = ", ".join([f"{k}: {v}" for k, v in image_specs.items() if v])
    attr_text = ", ".join([f"{k}: {v}" for k, v in attributes.items() if v])

    inspirational_text = format_list(inspirational_tags)
    
    # NEW: Position-based constraints for text overlay safety
    # We tell Gemini where to put the PRODUCT so the TEXT (at position) has clean space
    position_instruction = ""
    if position == "left":
        position_instruction = "CRITICAL: Position the product on the RIGHT side of the frame, leaving the LEFT side completely empty for text overlay."
    elif position == "right":
        position_instruction = "CRITICAL: Position the product on the LEFT side of the frame, leaving the RIGHT side completely empty for text overlay."
    elif position == "top":
        position_instruction = "CRITICAL: Position the product in the BOTTOM half of the frame, leaving the TOP area completely empty for text overlay."
    elif position == "bottom":
        position_instruction = "CRITICAL: Position the product in the TOP half of the frame, leaving the BOTTOM area completely empty for text overlay."
    else:
        position_instruction = "Position the product naturally with ample clean space (2.5x product area) around it for text overlay."
    
    # Handle solid color background option
    lighting_instruction = background_effect
    if background_effect and background_effect.lower() in ['solid-color-background', 'solid color background']:
        solid_color = get_solid_background_color(attributes)
        lighting_instruction = f"Studio lighting with {solid_color}"
    
    # Check if gender is specified in attributes OR theme string
    gender_value = attributes.get('gender', '').strip() if attributes else ''
    
    # NEW: Try to extract gender from theme string if not in attributes
    if not gender_value or gender_value.lower() in ['', 'none', 'null', 'n/a']:
        theme_lower = (theme or "").lower()
        if 'female' in theme_lower:
            gender_value = 'female'
        elif 'male' in theme_lower:
            gender_value = 'male'
        elif 'kids' in theme_lower:
            gender_value = 'kids'
        elif 'family' in theme_lower:
            gender_value = 'family'
            
    has_gender = bool(gender_value and gender_value.lower() not in ['', 'none', 'null', 'n/a'])
    
    # Build human model instruction - STRICTLY enforce no-human rule when gender not selected
    if has_gender:
        human_instruction = f"""- Model/Person: Include {gender_value} model wearing/using the product naturally
  ✅ Show hands, arms, or body parts as needed to demonstrate product use
  ✅ Natural interaction with the product in the scene"""
    else:
        human_instruction = """- Model/Person: 🚫🚫🚫 ABSOLUTELY NO HUMAN ELEMENTS - STRICTLY FORBIDDEN 🚫🚫🚫
  
  ❌❌❌ NO HUMAN MODELS - Gender attribute is NOT selected, so NO people allowed ❌❌❌
  ❌ NO human models, mannequins, or people of any kind - ZERO
  ❌ NO hands, arms, legs, feet, or ANY body parts visible - NONE
  ❌ NO fingers touching, holding, or interacting with product - FORBIDDEN
  ❌ NO wrists, forearms, or arms on table/surface - NOT ALLOWED
  ❌ NO people in background, distance, or anywhere in frame - ZERO HUMANS
  ❌ NO human silhouettes, shadows of people, or human shapes - NONE
  ❌ NO partial body parts (hands, arms, legs, torso, head) - ABSOLUTELY ZERO
  ❌ NO person wearing the product (watches, jewelry, clothing, accessories) - FORBIDDEN
  ❌ NO human skin, body, or any anatomical features visible - ZERO
  
  ⚠️⚠️⚠️ CRITICAL ENFORCEMENT - Gender attribute is EMPTY/NOT SELECTED ⚠️⚠️⚠️
  This means: PRODUCT-ONLY photograph with ZERO human presence of any kind
  
  ✅✅✅ CORRECT APPROACH - What TO show: ✅✅✅
  ✅ Show ONLY the product on display stand, pedestal, or surface
  ✅ Product can be floating in space with clean background
  ✅ Product positioned naturally in environment but with NO human interaction
  ✅ For wearables (watches, jewelry, accessories):
     - Show on display stand, jewelry holder, or surface (BEST option)
     - Show floating/suspended in clean space
     - Show on mannequin bust ONLY if absolutely necessary (NO hands, arms, or body)
     - NEVER show on human wrist, neck, finger, or any body part
  
  🚫🚫🚫 WATCH-SPECIFIC RULES (CRITICAL): 🚫🚫🚫
  ❌ NO watch on wrist - This is 100% FORBIDDEN
  ❌ NO hand wearing the watch - This is 100% FORBIDDEN  
  ❌ NO arm with watch visible - This is 100% FORBIDDEN
  ✅ Watch must be on a stand, pillow, or floating ONLY
  ✅ NO human body parts anywhere near the watch
  
  🚫🚫🚫 FINAL WARNING: If ANY human element appears, the image will be REJECTED 🚫🚫🚫"""
    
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

    # Build background-specific instructions
    if background_effect and background_effect.lower() in ['solid-color-background', 'solid color background']:
        background_instruction = f"""
🎯 FINAL PHOTOGRAPHY REQUIREMENTS (SOLID COLOR BACKGROUND):
✅ COMPLETE SCENE: Generate full background across entire image canvas

📐 COMPOSITION FOR TEXT OVERLAY - CRITICAL:
✅ Position product NATURALLY with ample clean space around it (at least 25-30% margin on one side)
✅ Leave PLENTY OF EMPTY SPACE on one side (left/right/top/bottom) for text overlay
✅ Product should occupy approximately 50-60% of frame, centered or naturally placed
✅ Ensure background provides maximum clarity for text overlay
✅ NO product elements should extend into potential text zones

✅ PRODUCT: Crystal clear, razor-sharp focus, high detail, perfectly lit
✅ BACKGROUND: {get_solid_background_color(attributes)} - COMPLETELY UNIFORM, NO PATTERNS, NO TEXTURES
✅ CRITICAL: Background is a SINGLE SOLID COLOR - no gradients, no variations, perfectly flat
✅ Studio photography style with seamless backdrop
✅ Clean infinite background effect - no visible edges or seams
✅ LIGHTING: Professional studio lighting, soft shadows, no harsh contrasts
✅ NO ADDITIONAL ITEMS: Background is completely clean and empty
⚠️ The solid color background provides maximum clarity for text overlay
⚠️ Ensure background color complements product without competing for attention
⚠️ Product positioned naturally to leave space for text - NO CROPPING OR ZOOMING
⚠️ NO separate product images - product is naturally positioned in the scene
⚠️ NO props, ingredients, or decorative elements - completely clean background

GENERATE: A professional studio product photograph with the product naturally positioned,
leaving clear empty space for text overlay, sharp product focus, and perfectly uniform solid color background filling the entire image."""
    else:
        background_instruction = f"""
🎯 FINAL PHOTOGRAPHY REQUIREMENTS (CLEAN MINIMAL BACKGROUND):
✅ COMPLETE SCENE: Generate full background across entire image canvas

📐 COMPOSITION FOR TEXT OVERLAY - CRITICAL:
✅ Position product NATURALLY in the scene with ample clean space around it
✅ Leave PLENTY OF EMPTY SPACE on one side (left/right/top/bottom) for text overlay
✅ Product should occupy approximately 50% of the frame, NOT filling the entire space
✅ Leave clear, unobstructed, EMPTY space on one side for text overlay
✅ The text zone MUST be a clean, non-distracting safe-zone with minimal visual noise
✅ PRODUCT MUST NOT OVERLAP with the text zone

✅ PRODUCT: Crystal clear, razor-sharp focus, high detail, perfectly lit - ONLY visible object
✅ BACKGROUND: Clean, minimal, professional - simple and non-distracting
✅ BACKGROUND OPTIONS: Solid walls, soft gradients, clean surfaces, abstract blur, simple environments
✅ LIGHTING: Professional studio lighting highlighting ONLY the product
✅ NO ADDITIONAL ITEMS: Background is completely clean and empty
⚠️ CRITICAL: Background should be SIMPLE and EMPTY - no props, no objects, no decorative elements
⚠️ Clean, minimal composition with product as the ONLY visible object
⚠️ Product positioned naturally to leave space for text
⚠️ Background enhances product without distracting from it
⚠️ NO separate product images - product is naturally positioned in the scene
⚠️ NO props, ingredients, or additional items - completely clean background

GENERATE: A professional product photograph with ONLY the main product sharply focused and naturally positioned,
leaving ample clean space on one side for text overlay, and a simple, minimal, clean background.
"""

    return textwrap.dedent(
        f"""
        {MASTER_VISUAL_STYLE}

        Product Information:
        {attr_text}

        Scene Composition:
        - Environment: {theme if theme else 'Studio'}
        - Lighting: {lighting_instruction}
        - Subject action: {action}
        - Style: {inspirational_text}
        {human_instruction}
        {props_instruction}
        
        Target Use: {INFOGRAPHIC_PURPOSE.get(infographic_type, "Product showcase")}

        {background_instruction}

        📐 COMPOSITION RULE (MANDATORY):
        {position_instruction}
        
        🚫🚫🚫 FINAL CRITICAL REMINDERS - ABSOLUTE COMPLIANCE REQUIRED 🚫🚫🚫
        
        1. ⚠️ CLEAN BACKGROUND: Generate a complete, clean background scene across entire image
           - Product naturally positioned with ample clean space around it (25-30% margin on one side)
           - Background is ONE unified scene with NO separate zones or sections
           - Product is part of the environment, not a separate floating element
        
        2. 🚫 This is PHOTOGRAPHY ONLY - Zero text, zero numbers, zero graphics
        
        3. 🚫🚫🚫 NO SEPARATE PRODUCT IMAGES - THIS IS MANDATORY 🚫🚫🚫
           ❌ NO small floating product images anywhere
           ❌ NO separate inset product photos
           ❌ NO miniature product pictures or thumbnails
           ❌ NO collage or multiple product views
           ✅ Show EXACTLY ONE product naturally integrated in the scene
           
        4. 🚫🚫🚫 NO ADDITIONAL ITEMS IN BACKGROUND - THIS IS MANDATORY 🚫🚫🚫
           ❌ NO props, ingredients, or decorative elements
           ❌ NO other products, objects, or manufactured items
           ❌ NO accessories, companion products, or extra items
           ✅ Background is COMPLETELY CLEAN and EMPTY
           ✅ Show ONLY the main product - nothing else
           
        5. 🚫🚫🚫 IF GENDER NOT SELECTED: ABSOLUTELY NO HUMAN ELEMENTS 🚫🚫🚫
           ❌ NO hands, arms, wrists, fingers - ZERO body parts
           ❌ NO people wearing product (watch on wrist = FORBIDDEN)
           ❌ NO human interaction (hand holding = FORBIDDEN)
           ❌ NO torso, body, legs - NO human anatomy
           ✅ Product on display stand, surface, or floating ONLY
           
        6. Product is the HERO - sharply focused, perfectly lit, ONLY visible object
        
        7. Clean space around product approximately 2.5x product area for text overlay
        
        
        ═══════════════════════════════════════════════════════════════════════
        🛑🛑🛑 BEFORE GENERATING - FINAL VERIFICATION CHECKLIST 🛑🛑🛑
        ═══════════════════════════════════════════════════════════════════════
        
        Ask yourself these questions BEFORE generating:
        
        ❓ Will this image have ANY separate product images floating anywhere?
           → If YES, DO NOT GENERATE
           
        ❓ Will there be ANY additional items, props, or objects in the background?
           → If YES, DO NOT GENERATE - Background must be completely clean
           
        ❓ Will this image show ANY hands, arms, or body parts? (Check gender attribute!)
           → If YES and gender is NOT selected, DO NOT GENERATE
           
        ❓ Will this image have ANY text, numbers, or words visible?
           → If YES, DO NOT GENERATE
           
        ❓ Is the product naturally integrated in ONE clean background scene?
           → If NO (separate floating image), DO NOT GENERATE
           
        ❓ Is there ample clean space (2.5x product area) around the product?
           → If NO, DO NOT GENERATE
        
        ✅ ONLY generate if ALL answers pass the checklist
        ✅ When in doubt, choose the CLEANER, SIMPLER option
        ✅ Product alone with clean empty background = BEST
        
        NOW GENERATE THE CLEAN PRODUCT PHOTOGRAPH FOLLOWING ALL RULES ABOVE.
        """
    ).strip()
    
    logger.info(f"🎭 PROMPT BUILDER: Generated prompt for infographic type {infographic_type}, position: {position}")
    logger.info(f"📝 Prompt length: {len(final_prompt)} characters")
    
    return final_prompt
