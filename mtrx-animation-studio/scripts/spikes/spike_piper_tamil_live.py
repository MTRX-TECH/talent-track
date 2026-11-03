"""
MTRX Animation Studio - Live Piper Tamil TTS Spike
Tests community Tamil model (ta_IN-roja-medium.onnx).
Synthesizes Tamil text and outputs audio for native speaker review.
"""

import sys
import time
import wave
import subprocess
from pathlib import Path

# Force utf-8 stdout on Windows console
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

MODEL_ONNX = Path("mtrx-animation-studio/storage/models/piper/ta_IN-roja-medium.onnx")
MODEL_JSON = Path("mtrx-animation-studio/storage/models/piper/ta_IN-roja-medium.onnx.json")
OUT_WAV = Path("mtrx-animation-studio/storage/temp/spikes/audio/tamil_piper_roja.wav")
OUT_WAV.parent.mkdir(parents=True, exist_ok=True)

FFPROBE = r"C:\Users\maran\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffprobe.exe"

TAMIL_TEST_TEXT = "வணக்கம்! சோழப் பேரரசின் வரலாற்றுத் தொடருக்கு உங்களை அன்புடன் வரவேற்கிறோம்."

def synthesize_with_piper():
    import piper
    print(f"Loading Piper model: {MODEL_ONNX}...")
    t0 = time.time()
    voice = piper.PiperVoice.load(str(MODEL_ONNX), config_path=str(MODEL_JSON))
    load_time = time.time() - t0
    print(f"Model loaded in {load_time:.2f} seconds.")

    print(f"Synthesizing Tamil text: '{TAMIL_TEST_TEXT}'...")
    t0 = time.time()
    with wave.open(str(OUT_WAV), "wb") as wav_file:
        voice.synthesize_wav(TAMIL_TEST_TEXT, wav_file, set_wav_format=True)
    synth_time = time.time() - t0
    print(f"Synthesized in {synth_time:.2f} seconds.")
    print(f"Output saved to: {OUT_WAV} ({OUT_WAV.stat().st_size} bytes)")

    # Probe audio with ffprobe
    cmd = [
        FFPROBE, "-v", "error", "-show_entries",
        "format=duration,size,bit_rate:stream=sample_rate,channels,codec_name",
        "-of", "default=noprint_wrappers=1", str(OUT_WAV)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    print("\nFFprobe Audio Properties:")
    print(res.stdout.strip())

    return synth_time, OUT_WAV

if __name__ == "__main__":
    synthesize_with_piper()
