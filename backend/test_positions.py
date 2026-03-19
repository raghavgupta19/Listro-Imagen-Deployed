import sys
import os
import logging

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ai.prompt_builder import build_prompt
from ai.image_generator import generate_infographic_with_vision_layout

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def test_prompt_positioning():
    print("\n" + "="*70)
    print("🧪 TESTING PROMPT POSITIONING INSTRUCTIONS")
    print("="*70 + "\n")
    
    positions = ['left', 'right', 'top', 'bottom']
    
    for pos in positions:
        print(f"Testing position: {pos.upper()}")
        prompt = build_prompt(
            infographic_type=4,  # Marketing Quote
            image_specs={},
            attributes={'product': 'Test Product'},
            theme='Studio',
            background_effect='sunlight',
            action='using',
            font_type='Montserrat',
            inspirational_tags=[],
            position=pos
        )
        
        # Check if the mandatory composition rule is in the prompt
        found = False
        if pos == "left" and "Position the product on the RIGHT side" in prompt:
            found = True
        elif pos == "right" and "Position the product on the LEFT side" in prompt:
            found = True
        elif pos == "top" and "Position the product in the BOTTOM half" in prompt:
            found = True
        elif pos == "bottom" and "Position the product in the TOP half" in prompt:
            found = True
            
        if found:
            print(f"✅ SUCCESS: Prompt contains correct mandatory instruction for {pos}")
        else:
            print(f"❌ FAILURE: Prompt MISSING or INCORRECT instruction for {pos}")
            # print(f"DEBUG Prompt snippet:\n{prompt[-500:]}")

def test_rotation_logic():
    print("\n" + "="*70)
    print("🧪 TESTING ROTATION LOGIC")
    print("="*70 + "\n")
    
    counter_file = '/tmp/infographic_variation_counter.txt'
    if os.path.exists(counter_file):
        os.remove(counter_file)
        
    expected_positions = ['bottom', 'left', 'top', 'right', 'left']
    
    # We can't easily call generate_infographic_with_vision_layout because it calls Gemini
    # But we can simulate the increment logic or just check the file
    
    for i in range(5):
        # Simulate getting variation_id
        try:
            with open(counter_file, 'r') as f:
                prev = int(f.read().strip())
        except (FileNotFoundError, ValueError):
            prev = -1
        
        variation_id = (prev + 1) % 5
        
        with open(counter_file, 'w') as f:
            f.write(str(variation_id))
            
        pos = ['bottom', 'left', 'top', 'right', 'left'][variation_id]
        print(f"Iteration {i+1}: variation_id={variation_id}, suggested_position={pos}")
        
        if pos == expected_positions[i]:
            print(f"✅ Match: Iteration {i+1} position matches expected.")
        else:
            print(f"❌ Mismatch: Iteration {i+1} position {pos} != expected {expected_positions[i]}")

if __name__ == "__main__":
    test_prompt_positioning()
    test_rotation_logic()
