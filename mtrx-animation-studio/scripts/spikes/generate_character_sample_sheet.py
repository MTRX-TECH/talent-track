"""
MTRX Animation Studio - Character Cutout Contact Sheet Generator
Generates:
  1. A stylized 1080x1920 background plate.
  2. One character (Kavya) with all 6 locked expressions:
     - Neutral, Happy, Angry, Sad, Surprised, Talking.
  3. Composites each expression onto the background plate.
  4. Generates a combined 6-up visual contact sheet for review.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT_DIR = Path("mtrx-animation-studio/storage/temp/spikes/character_review")
OUT_DIR.mkdir(parents=True, exist_ok=True)

def generate_background_plate(width=1080, height=1920) -> Image.Image:
    """Generates a warm, stylized sunset temple courtyard background plate."""
    bg = Image.new("RGBA", (width, height), (0, 0, 0, 255))
    draw = ImageDraw.Draw(bg)

    # Sky gradient: deep indigo to warm golden amber
    for y in range(1200):
        ratio = y / 1200.0
        r = int(26 * (1 - ratio) + 237 * ratio)
        g = int(32 * (1 - ratio) + 137 * ratio)
        b = int(44 * (1 - ratio) + 54 * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b, 255))

    # Sun disk
    draw.ellipse([(650, 400), (900, 650)], fill=(255, 236, 179, 230))

    # Temple Vimana Gopuram silhouette (Chola architecture)
    points_tower = [
        (200, 1200), (350, 600), (420, 500), (450, 420),
        (470, 420), (500, 500), (570, 600), (720, 1200)
    ]
    draw.polygon(points_tower, fill=(45, 55, 72, 255))
    # Horizontal tier ridges
    for ty in range(550, 1150, 60):
        draw.line([(280 + (ty - 550)*0.15, ty), (640 - (ty - 550)*0.15, ty)], fill=(26, 32, 44, 255), width=6)

    # Stone courtyard ground
    for y in range(1200, height):
        ratio = (y - 1200) / (height - 1200)
        r = int(74 * (1 - ratio) + 26 * ratio)
        g = int(85 * (1 - ratio) + 32 * ratio)
        b = int(104 * (1 - ratio) + 44 * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b, 255))

    return bg

def generate_hero_cutout(expression: str) -> Image.Image:
    """
    Builds the hero character cutout with locked body/wardrobe and swappable expression faceplate.
    Resolution: 540x960 (half-width vertical plate).
    """
    char = Image.new("RGBA", (540, 960), (0, 0, 0, 0))
    draw = ImageDraw.Draw(char)

    # Shadow
    draw.ellipse([(140, 830), (400, 880)], fill=(0, 0, 0, 100))

    # Torso & Dhoti Pants (Cobalt Silk & Leather Harness)
    draw.polygon([(170, 570), (130, 840), (410, 840), (370, 570)], fill=(49, 130, 206, 255), outline=(26, 32, 44, 255), width=8)
    draw.polygon([(220, 570), (270, 680), (320, 570)], fill=(221, 107, 32, 255), outline=(26, 32, 44, 255), width=6)
    # Bronze Guild Emblem
    draw.ellipse([(255, 620), (285, 650)], fill=(236, 201, 75, 255), outline=(26, 32, 44, 255), width=4)

    # Neck
    draw.rectangle([(245, 510), (295, 575)], fill=(226, 170, 110, 255), outline=(26, 32, 44, 255), width=6)

    # Head (Bronze tone skin)
    draw.ellipse([(175, 290), (365, 520)], fill=(226, 170, 110, 255), outline=(26, 32, 44, 255), width=8)

    # Dark Braided Hair
    draw.chord([(165, 240), (375, 410)], start=160, end=380, fill=(26, 32, 44, 255), outline=(15, 23, 42, 255), width=8)
    # Braids hanging
    draw.line([(180, 360), (160, 560)], fill=(26, 32, 44, 255), width=16)
    draw.line([(360, 360), (380, 560)], fill=(26, 32, 44, 255), width=16)
    # Gold beads on braid
    for gy in [420, 480, 530]:
        draw.rectangle([(152, gy), (168, gy + 12)], fill=(236, 201, 75, 255))
        draw.rectangle([(372, gy), (388, gy + 12)], fill=(236, 201, 75, 255))

    # Nose
    draw.line([(270, 405), (263, 425)], fill=(180, 120, 70, 255), width=5)
    draw.line([(263, 425), (274, 425)], fill=(180, 120, 70, 255), width=5)

    # Expression Faceplate Overlay
    face = Image.new("RGBA", (540, 960), (0, 0, 0, 0))
    f_draw = ImageDraw.Draw(face)

    # Eyes & Eyebrows by Expression
    if expression == "happy":
        # Smiling arc eyes
        f_draw.arc([(210, 385), (245, 415)], start=180, end=360, fill=(26, 32, 44, 255), width=7)
        f_draw.arc([(295, 385), (330, 415)], start=180, end=360, fill=(26, 32, 44, 255), width=7)
        # Eyebrows high
        f_draw.line([(205, 365), (245, 360)], fill=(26, 32, 44, 255), width=6)
        f_draw.line([(295, 360), (335, 365)], fill=(26, 32, 44, 255), width=6)
        # Broad smiling mouth
        f_draw.chord([(225, 435), (315, 485)], start=0, end=180, fill=(197, 48, 48, 255), outline=(116, 42, 42, 255), width=5)

    elif expression == "angry":
        # Focused sharp eyes
        f_draw.ellipse([(215, 385), (242, 412)], fill=(255, 255, 255, 255), outline=(26, 32, 44, 255), width=5)
        f_draw.ellipse([(224, 391), (238, 407)], fill=(26, 32, 44, 255))
        f_draw.ellipse([(298, 385), (325, 412)], fill=(255, 255, 255, 255), outline=(26, 32, 44, 255), width=5)
        f_draw.ellipse([(302, 391), (316, 407)], fill=(26, 32, 44, 255))
        # Angled furrowed brows
        f_draw.line([(205, 360), (250, 380)], fill=(26, 32, 44, 255), width=8)
        f_draw.line([(290, 380), (335, 360)], fill=(26, 32, 44, 255), width=8)
        # Tense mouth line
        f_draw.line([(230, 465), (310, 450)], fill=(116, 42, 42, 255), width=7)

    elif expression == "sad":
        # Drooping eyes
        f_draw.ellipse([(215, 390), (242, 415)], fill=(255, 255, 255, 255), outline=(26, 32, 44, 255), width=5)
        f_draw.ellipse([(224, 395), (238, 410)], fill=(26, 32, 44, 255))
        f_draw.ellipse([(298, 390), (325, 415)], fill=(255, 255, 255, 255), outline=(26, 32, 44, 255), width=5)
        f_draw.ellipse([(302, 395), (316, 410)], fill=(26, 32, 44, 255))
        # Sad eyebrows
        f_draw.line([(205, 380), (245, 365)], fill=(26, 32, 44, 255), width=6)
        f_draw.line([(295, 365), (335, 380)], fill=(26, 32, 44, 255), width=6)
        # Downward mouth
        f_draw.arc([(230, 455), (310, 495)], start=180, end=360, fill=(116, 42, 42, 255), width=6)

    elif expression == "surprised":
        # Wide circular eyes
        f_draw.ellipse([(210, 380), (245, 418)], fill=(255, 255, 255, 255), outline=(26, 32, 44, 255), width=6)
        f_draw.ellipse([(222, 392), (234, 406)], fill=(26, 32, 44, 255))
        f_draw.ellipse([(295, 380), (330, 418)], fill=(255, 255, 255, 255), outline=(26, 32, 44, 255), width=6)
        f_draw.ellipse([(306, 392), (318, 406)], fill=(26, 32, 44, 255))
        # High arched eyebrows
        f_draw.line([(205, 350), (245, 345)], fill=(26, 32, 44, 255), width=6)
        f_draw.line([(295, 345), (335, 350)], fill=(26, 32, 44, 255), width=6)
        # O-shaped open mouth
        f_draw.ellipse([(252, 442), (288, 482)], fill=(197, 48, 48, 255), outline=(116, 42, 42, 255), width=5)

    elif expression == "talking":
        # Neutral open eyes
        f_draw.ellipse([(215, 385), (242, 415)], fill=(255, 255, 255, 255), outline=(26, 32, 44, 255), width=5)
        f_draw.ellipse([(224, 390), (238, 408)], fill=(26, 32, 44, 255))
        f_draw.ellipse([(298, 385), (325, 415)], fill=(255, 255, 255, 255), outline=(26, 32, 44, 255), width=5)
        f_draw.ellipse([(302, 390), (316, 408)], fill=(26, 32, 44, 255))
        # Talking open mouth
        f_draw.ellipse([(240, 445), (300, 475)], fill=(197, 48, 48, 255), outline=(116, 42, 42, 255), width=5)
        f_draw.rectangle([(250, 448), (290, 455)], fill=(255, 255, 255, 255)) # Teeth line

    else: # neutral
        f_draw.ellipse([(215, 385), (242, 415)], fill=(255, 255, 255, 255), outline=(26, 32, 44, 255), width=5)
        f_draw.ellipse([(224, 390), (238, 408)], fill=(26, 32, 44, 255))
        f_draw.ellipse([(298, 385), (325, 415)], fill=(255, 255, 255, 255), outline=(26, 32, 44, 255), width=5)
        f_draw.ellipse([(302, 390), (316, 408)], fill=(26, 32, 44, 255))
        f_draw.line([(205, 368), (245, 368)], fill=(26, 32, 44, 255), width=6)
        f_draw.line([(295, 368), (335, 368)], fill=(26, 32, 44, 255), width=6)
        f_draw.line([(235, 455), (305, 455)], fill=(116, 42, 42, 255), width=6)

    return Image.alpha_composite(char, face)

def generate_contact_sheet():
    print("Generating background plate (1080x1920)...")
    bg = generate_background_plate()
    bg_path = OUT_DIR / "chola_sunset_background.png"
    bg.save(bg_path, "PNG")

    expressions = ["neutral", "happy", "angry", "sad", "surprised", "talking"]
    composited_images = []

    print("Generating 6 locked expressions & compositing...")
    for exp in expressions:
        cutout = generate_hero_cutout(exp)
        cutout_path = OUT_DIR / f"kavya_cutout_{exp}.png"
        cutout.save(cutout_path, "PNG")

        # Composite cutout onto background at (x=270, y=960)
        scene = bg.copy()
        scene.alpha_composite(cutout, (270, 960))
        
        # Add label
        draw = ImageDraw.Draw(scene)
        draw.rectangle([(20, 20), (320, 80)], fill=(0, 0, 0, 200))
        draw.text((35, 35), f"KAVYA: {exp.upper()}", fill=(255, 255, 255, 255))

        scene_path = OUT_DIR / f"scene_kavya_{exp}.jpg"
        scene.convert("RGB").save(scene_path, "JPEG", quality=90)
        composited_images.append(scene)

    # Build 6-up contact sheet (3 columns x 2 rows, thumbnail scale 360x640)
    print("Building 6-up visual contact sheet...")
    sheet_w, sheet_h = 1080, 1280
    sheet = Image.new("RGB", (sheet_w, sheet_h), (11, 15, 23))
    
    thumb_w, thumb_h = 360, 640
    for idx, img in enumerate(composited_images):
        col = idx % 3
        row = idx // 3
        thumb = img.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        sheet.paste(thumb, (col * thumb_w, row * thumb_h))

    sheet_path = OUT_DIR / "kavya_6_expressions_contact_sheet.jpg"
    sheet.save(sheet_path, "JPEG", quality=92)
    print(f"Contact sheet created: {sheet_path}")
    return str(sheet_path)

if __name__ == "__main__":
    sheet = generate_contact_sheet()
    print("SUCCESS: Character review sheet ready.")
