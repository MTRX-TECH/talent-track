"""
MTRX Animation Studio - Layered Compositor
Composites character cutouts with transparent backgrounds onto background plates
at precise coordinates, scales, and z-indices for consistent 9:16 vertical frames.
"""

import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from PIL import Image, ImageDraw

logger = logging.getLogger(__name__)

FRAME_WIDTH = 1080
FRAME_HEIGHT = 1920


class LayeredCompositor:
    """Assembles character expression cutouts over background plates."""

    def __init__(self, width: int = FRAME_WIDTH, height: int = FRAME_HEIGHT):
        self.width = width
        self.height = height

    def _create_placeholder_character(
        self,
        character_name: str,
        expression_name: str,
        target_height: int = 900
    ) -> Image.Image:
        """Generates an aesthetic silhouette cutout if transparent PNG does not exist yet."""
        target_width = int(target_height * 0.5)
        img = Image.new("RGBA", (target_width, target_height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Draw stylish anime character silhouette
        cx = target_width // 2
        head_r = int(target_height * 0.12)
        head_cy = int(target_height * 0.20)
        
        # Head
        draw.ellipse([cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r], fill=(45, 55, 75, 240))
        
        # Torso & Clothing
        torso_top = head_cy + head_r - 10
        torso_bottom = int(target_height * 0.70)
        draw.polygon([
            (cx - head_r * 2, torso_bottom),
            (cx - head_r, torso_top),
            (cx + head_r, torso_top),
            (cx + head_r * 2, torso_bottom),
        ], fill=(30, 40, 60, 240))

        # Legs
        draw.rectangle([cx - int(head_r * 1.5), torso_bottom, cx - 10, target_height], fill=(20, 25, 40, 240))
        draw.rectangle([cx + 10, torso_bottom, cx + int(head_r * 1.5), target_height], fill=(20, 25, 40, 240))

        # Expression badge text
        draw.text((cx - 40, head_cy), f"[{expression_name}]", fill=(255, 255, 255, 220))
        return img

    def composite_scene(
        self,
        background_image_path: str,
        character_layers: List[Dict[str, Any]],
        output_path: str,
    ) -> Dict[str, Any]:
        """
        Assembles all character layers onto background plate and saves composite.
        character_layers is a list of dicts:
            - cutout_path (str or Path)
            - character_name (str)
            - expression_name (str)
            - position_x (int, default 540)
            - position_y (int, default 1400)
            - scale (float, default 1.0)
            - z_index (int, default 1)
        """
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)

        # 1. Load or generate background plate
        bg_path = Path(background_image_path)
        if bg_path.exists():
            bg_img = Image.open(bg_path).convert("RGBA")
            if bg_img.size != (self.width, self.height):
                bg_img = bg_img.resize((self.width, self.height), Image.Resampling.LANCZOS)
        else:
            # Fallback blank dark background
            bg_img = Image.new("RGBA", (self.width, self.height), (15, 20, 30, 255))

        # 2. Sort character layers by z-index
        sorted_layers = sorted(character_layers, key=lambda l: l.get("z_index", 1))
        composited_count = 0

        for layer in sorted_layers:
            cutout_path_str = layer.get("cutout_path")
            expr_name = layer.get("expression_name", "neutral")
            char_name = layer.get("character_name", "Character")
            pos_x = int(layer.get("position_x", self.width // 2))
            pos_y = int(layer.get("position_y", 1350))
            scale = float(layer.get("scale", 1.0))

            cutout_img = None
            if cutout_path_str and Path(cutout_path_str).exists():
                try:
                    cutout_img = Image.open(cutout_path_str).convert("RGBA")
                except Exception as e:
                    logger.warning(f"Failed to load cutout {cutout_path_str}: {e}")

            if cutout_img is None:
                cutout_img = self._create_placeholder_character(char_name, expr_name)

            # Apply scale
            if scale != 1.0:
                new_w = max(10, int(cutout_img.width * scale))
                new_h = max(10, int(cutout_img.height * scale))
                cutout_img = cutout_img.resize((new_w, new_h), Image.Resampling.LANCZOS)

            # Calculate upper-left paste coordinate: center horizontally at pos_x, anchor bottom at pos_y
            paste_x = pos_x - (cutout_img.width // 2)
            paste_y = pos_y - cutout_img.height

            # Composite onto background with alpha channel
            bg_img.alpha_composite(cutout_img, dest=(paste_x, paste_y))
            composited_count += 1

        # Save final RGB composite image
        final_rgb = bg_img.convert("RGB")
        final_rgb.save(str(out_p), "PNG", quality=95)

        return {
            "output_path": str(out_p),
            "width": self.width,
            "height": self.height,
            "layers_composited": composited_count,
        }
