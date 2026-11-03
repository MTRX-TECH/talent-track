"""
MTRX Animation Studio - Day 1 Spike: Character Cutout Generation & Consistency
Evaluates 3 approaches:
  1. Option A: Parametric Rigged Vector/SVG Character Generator (100% consistent, zero cost)
  2. Option B: Hybrid Hero Image + Swappable Expression Layers
  3. Option C: Manual Asset Ingestion & Alpha Transparency Validator
"""

import os
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

SPIKE_DIR = Path("mtrx-animation-studio/storage/temp/spikes/characters")
SPIKE_DIR.mkdir(parents=True, exist_ok=True)

def generate_parametric_svg_character(char_id: str, expression: str, style_palette: dict) -> str:
    """
    Option A: Parametric Vector Character Generator.
    Produces an expressive, resolution-independent character with consistent geometry and wardrobe,
    modulating eye shapes and mouth curves based on expression.
    """
    skin_color = style_palette.get("skin", "#FBD38D")
    hair_color = style_palette.get("hair", "#2D3748")
    clothing_color = style_palette.get("clothing", "#3182CE")
    accent_color = style_palette.get("accent", "#ED8936")

    # Expression mouth definitions
    mouth_paths = {
        "neutral": 'M 230 450 Q 270 460 310 450',
        "happy": 'M 220 440 Q 270 490 320 440 Z',
        "angry": 'M 230 465 Q 270 445 310 465',
        "sad": 'M 230 465 Q 270 435 310 465',
        "surprised": 'ellipse cx="270" cy="460" rx="20" ry="25"',
        "talking": 'M 230 440 Q 270 480 320 440 Q 270 460 230 440 Z'
    }

    # Expression eyebrow definitions
    eyebrow_l = {
        "neutral": 'M 200 370 Q 225 365 245 370',
        "happy": 'M 200 365 Q 225 355 245 365',
        "angry": 'M 200 360 Q 225 375 245 385',
        "sad": 'M 200 380 Q 225 370 245 365',
        "surprised": 'M 200 350 Q 225 340 245 350',
        "talking": 'M 200 365 Q 225 360 245 365'
    }

    mouth_element = f'<path d="{mouth_paths[expression]}" fill="{skin_color if expression in ["neutral", "angry", "sad"] else "#C53030"}" stroke="#742A2A" stroke-width="6" stroke-linecap="round"/>'
    if expression == "surprised":
        mouth_element = f'<{mouth_paths[expression]} fill="#C53030" stroke="#742A2A" stroke-width="6"/>'

    svg_content = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 960" width="540" height="960">
        <defs>
            <filter id="shadow" x="-10%" y="-10%" width="120%" height="120%">
                <feDropShadow dx="0" dy="8" stdDeviation="6" flood-opacity="0.25"/>
            </filter>
        </defs>
        <!-- Body / Torso -->
        <g id="body" filter="url(#shadow)">
            <path d="M 180 580 L 140 850 L 400 850 L 360 580 Z" fill="{clothing_color}" stroke="#1A202C" stroke-width="8" stroke-linejoin="round"/>
            <path d="M 230 580 L 270 660 L 310 580" fill="{accent_color}" stroke="#1A202C" stroke-width="6"/>
            <!-- Collar / Scarf -->
            <path d="M 200 560 Q 270 610 340 560" fill="none" stroke="{accent_color}" stroke-width="12" stroke-linecap="round"/>
        </g>
        <!-- Neck -->
        <rect x="245" y="520" width="50" height="60" fill="{skin_color}" stroke="#1A202C" stroke-width="6"/>
        <!-- Head -->
        <g id="head" filter="url(#shadow)">
            <ellipse cx="270" cy="420" rx="90" ry="110" fill="{skin_color}" stroke="#1A202C" stroke-width="8"/>
            <!-- Ears -->
            <ellipse cx="175" cy="420" rx="15" ry="25" fill="{skin_color}" stroke="#1A202C" stroke-width="6"/>
            <ellipse cx="365" cy="420" rx="15" ry="25" fill="{skin_color}" stroke="#1A202C" stroke-width="6"/>
            <!-- Eyes -->
            <g id="eyes">
                <ellipse cx="225" cy="400" rx="14" ry="18" fill="#FFFFFF" stroke="#1A202C" stroke-width="5"/>
                <ellipse cx="227" cy="400" rx="8" ry="11" fill="#2D3748"/>
                <circle cx="229" cy="396" r="3" fill="#FFFFFF"/>
                
                <ellipse cx="315" cy="400" rx="14" ry="18" fill="#FFFFFF" stroke="#1A202C" stroke-width="5"/>
                <ellipse cx="313" cy="400" rx="8" ry="11" fill="#2D3748"/>
                <circle cx="315" cy="396" r="3" fill="#FFFFFF"/>
            </g>
            <!-- Eyebrows -->
            <path d="{eyebrow_l[expression]}" fill="none" stroke="{hair_color}" stroke-width="7" stroke-linecap="round"/>
            <path d="{eyebrow_l[expression].replace('200', '340').replace('225', '315').replace('245', '295')}" fill="none" stroke="{hair_color}" stroke-width="7" stroke-linecap="round"/>
            <!-- Nose -->
            <path d="M 270 415 L 263 430 L 273 430" fill="none" stroke="#DD6B20" stroke-width="5" stroke-linecap="round"/>
            <!-- Dynamic Mouth -->
            {mouth_element}
        </g>
        <!-- Hair -->
        <g id="hair">
            <path d="M 175 390 C 160 310, 200 270, 270 270 C 340 270, 380 310, 365 390 C 350 350, 330 330, 270 330 C 210 330, 190 350, 175 390 Z" fill="{hair_color}" stroke="#1A202C" stroke-width="8" stroke-linejoin="round"/>
            <!-- Front Bangs -->
            <path d="M 210 330 Q 240 370 250 340 Q 280 375 295 335" fill="none" stroke="{hair_color}" stroke-width="14" stroke-linecap="round"/>
        </g>
    </svg>'''
    
    output_path = SPIKE_DIR / f"{char_id}_{expression}.svg"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(svg_content)
    return str(output_path)

def spike_option_b_hybrid(char_id: str, expression: str) -> str:
    """
    Option B: Hybrid Hero Image + Swappable Facial Expression Layer.
    Uses PIL to build a character with a locked base body and composited expression faceplates.
    """
    base_img = Image.new("RGBA", (540, 960), (0, 0, 0, 0))
    draw = ImageDraw.Draw(base_img)

    # Base Body & Costume (Fixed across all expressions)
    draw.polygon([(180, 580), (140, 850), (400, 850), (360, 580)], fill=(49, 130, 206, 255), outline=(26, 32, 44, 255), width=8)
    draw.rectangle([(245, 520), (295, 580)], fill=(251, 211, 141, 255), outline=(26, 32, 44, 255), width=6)
    draw.ellipse([(180, 310), (360, 530)], fill=(251, 211, 141, 255), outline=(26, 32, 44, 255), width=8)
    # Hair
    draw.chord([(170, 260), (370, 420)], start=160, end=380, fill=(45, 55, 72, 255), outline=(26, 32, 44, 255), width=8)

    # Swappable Faceplate Overlay
    faceplate = Image.new("RGBA", (540, 960), (0, 0, 0, 0))
    f_draw = ImageDraw.Draw(faceplate)

    # Eyes
    f_draw.ellipse([(211, 382), (239, 418)], fill=(255, 255, 255, 255), outline=(26, 32, 44, 255), width=5)
    f_draw.ellipse([(219, 389), (235, 411)], fill=(45, 55, 72, 255))
    f_draw.ellipse([(301, 382), (329, 418)], fill=(255, 255, 255, 255), outline=(26, 32, 44, 255), width=5)
    f_draw.ellipse([(305, 389), (321, 411)], fill=(45, 55, 72, 255))

    # Expression Mouth
    if expression == "happy":
        f_draw.arc([(220, 430), (320, 480)], start=0, end=180, fill=(197, 48, 48, 255), width=8)
    elif expression == "angry":
        f_draw.line([(230, 465), (310, 450)], fill=(197, 48, 48, 255), width=7)
    elif expression == "surprised":
        f_draw.ellipse([(250, 445), (290, 485)], fill=(197, 48, 48, 255), outline=(116, 42, 42, 255), width=5)
    else:  # neutral
        f_draw.line([(230, 455), (310, 455)], fill=(116, 42, 42, 255), width=6)

    # Composite faceplate onto hero base
    final_img = Image.alpha_composite(base_img, faceplate)
    output_path = SPIKE_DIR / f"{char_id}_hybrid_{expression}.png"
    final_img.save(output_path, "PNG")
    return str(output_path)

def validate_cutout_asset(file_path: str) -> dict:
    """
    Option C: Manual Asset Ingestion & Transparency Validator.
    Verifies that a provided cutout is a valid transparent RGBA PNG with proper alpha bounds.
    """
    path = Path(file_path)
    if not path.exists():
        return {"valid": False, "error": "File does not exist"}
    
    with Image.open(path) as img:
        has_alpha = img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info)
        width, height = img.size
        bbox = img.getbbox()
        
        return {
            "valid": has_alpha and bbox is not None,
            "width": width,
            "height": height,
            "mode": img.mode,
            "has_alpha": has_alpha,
            "bounding_box": bbox,
            "file_size": path.stat().st_size
        }

if __name__ == "__main__":
    print("Executing Character Cutout Spike...")
    palette = {"skin": "#FBD38D", "hair": "#1A202C", "clothing": "#805AD5", "accent": "#F6E05E"}
    
    # Test 1: Parametric SVG for all 6 expressions
    svg_paths = {}
    for exp in ["neutral", "happy", "angry", "sad", "surprised", "talking"]:
        svg_paths[exp] = generate_parametric_svg_character("hero_arjun", exp, palette)
    print(f"Generated {len(svg_paths)} Parametric SVG expressions: {list(svg_paths.keys())}")

    # Test 2: Hybrid Hero Image + Expression Layer PNG
    hybrid_paths = {}
    for exp in ["neutral", "happy", "angry", "surprised"]:
        hybrid_paths[exp] = spike_option_b_hybrid("hero_kavya", exp)
    print(f"Generated {len(hybrid_paths)} Hybrid PNG expressions: {list(hybrid_paths.keys())}")

    # Test 3: Asset Validation on generated output
    val_result = validate_cutout_asset(hybrid_paths["happy"])
    print(f"Asset Validation Result: {val_result}")
