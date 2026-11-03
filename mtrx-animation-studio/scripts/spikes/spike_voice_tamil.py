"""
MTRX Animation Studio - Day 1 Spike: Tamil & English Voice Synthesis
Tests voice generation for:
  1. Edge-TTS: ta-IN-PallaviNeural & ta-IN-ValluvarNeural
  2. gTTS: Tamil (ta) fallback
  3. Audio file inspection via ffprobe (duration, channels, sample rate)
"""

import asyncio
import os
import subprocess
from pathlib import Path

OUT_DIR = Path("mtrx-animation-studio/storage/temp/spikes/audio")
OUT_DIR.mkdir(parents=True, exist_ok=True)

FFPROBE = r"C:\Users\maran\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffprobe.exe"

TAMIL_TEST_TEXT = "வணக்கம்! எம்.டி.ஆர்.எக்ஸ் அனிமேஷன் ஸ்டுடியோவின் முதல் எபிசோடிற்கு உங்களை வரவேற்கிறோம்."
ENGLISH_TEST_TEXT = "Welcome to MTRX Animation Studio. This is the first test episode of our animated series."

async def test_edge_tts():
    import edge_tts
    print("\n[1] Testing Edge-TTS Tamil Voice (ta-IN-PallaviNeural)...")
    pallavi_path = OUT_DIR / "tamil_pallavi.mp3"
    communicate = edge_tts.Communicate(TAMIL_TEST_TEXT, "ta-IN-PallaviNeural")
    await communicate.save(str(pallavi_path))
    print(f"Generated: {pallavi_path} ({pallavi_path.stat().st_size} bytes)")

    print("\n[2] Testing Edge-TTS English Voice (en-US-ChristopherNeural)...")
    chris_path = OUT_DIR / "english_chris.mp3"
    communicate_en = edge_tts.Communicate(ENGLISH_TEST_TEXT, "en-US-ChristopherNeural")
    await communicate_en.save(str(chris_path))
    print(f"Generated: {chris_path} ({chris_path.stat().st_size} bytes)")
    return pallavi_path, chris_path

def test_gtts():
    from gtts import gTTS
    print("\n[3] Testing gTTS Tamil Fallback...")
    gtts_path = OUT_DIR / "tamil_gtts.mp3"
    tts = gTTS(text=TAMIL_TEST_TEXT, lang='ta')
    tts.save(str(gtts_path))
    print(f"Generated: {gtts_path} ({gtts_path.stat().st_size} bytes)")
    return gtts_path

def probe_audio(file_path: Path):
    cmd = [
        FFPROBE, "-v", "error", "-show_entries",
        "format=duration,size,bit_rate:stream=sample_rate,channels,codec_name",
        "-of", "default=noprint_wrappers=1", str(file_path)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    print(f"Audio Properties for {file_path.name}:\n{result.stdout.strip()}")

async def main():
    try:
        pallavi, chris = await test_edge_tts()
        probe_audio(pallavi)
        probe_audio(chris)
    except Exception as e:
        print(f"Edge-TTS failed: {e}")

    try:
        gtts_f = test_gtts()
        probe_audio(gtts_f)
    except Exception as e:
        print(f"gTTS failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
