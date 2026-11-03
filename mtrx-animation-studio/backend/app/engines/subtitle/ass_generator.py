"""
MTRX Animation Studio - ASS Subtitle Generator
Produces styled Advanced SubStation Alpha (.ass) subtitles tailored for 9:16 vertical video.
Safe margins protect subtitles from YouTube Shorts and Instagram Reels UI elements.
"""

from pathlib import Path
from typing import List, Dict, Any


def format_ass_time(seconds: float) -> str:
    """Formats float seconds into ASS timestamp format: H:MM:SS.cs"""
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    centis = int(round((seconds - int(seconds)) * 100))
    if centis >= 100:
        centis = 99
    return f"{hrs}:{mins:02d}:{secs:02d}.{centis:02d}"


class ASSSubtitleGenerator:
    """Generates styled ASS subtitle scripts for vertical 1080x1920 video."""

    def __init__(self, font_name: str = "Segoe UI"):
        self.font_name = font_name

    def generate_ass(
        self,
        dialogues: List[Dict[str, Any]],
        output_path: str,
        language: str = "ta",
    ) -> str:
        """
        dialogues is a list of dicts:
            - start_seconds (float)
            - end_seconds (float)
            - text (str)
        """
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)

        # Select font tailored to Tamil / English
        font = "Nirmala UI" if language == "ta" else "Segoe UI"

        header = f"""[Script Info]
Title: MTRX Animation Studio - {language.upper()} Subtitles
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font},58,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3.5,2.0,2,80,80,260,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        events = []
        for d in dialogues:
            start_str = format_ass_time(d["start_seconds"])
            end_str = format_ass_time(d["end_seconds"])
            # Escape ASS special characters and sanitize text
            clean_text = d["text"].replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")
            line = f"Dialogue: 0,{start_str},{end_str},Default,,0,0,0,,{clean_text}"
            events.append(line)

        content = header + "\n".join(events) + "\n"

        # Write with UTF-8 encoding (critical for Tamil script rendering)
        with open(out_p, "w", encoding="utf-8") as f:
            f.write(content)

        return str(out_p)
