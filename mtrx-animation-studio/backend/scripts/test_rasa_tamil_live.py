import sys
import time
import wave
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.utils.media_probe import probe_media
import piper

model_path = "C:/mtrx-studio/storage/models/piper/ta_IN-rasa_female-medium.onnx"
config_path = "C:/mtrx-studio/storage/models/piper/ta_IN-rasa_female-medium.onnx.json"

print(f"Loading CC-BY-4.0 Rasa Tamil Piper model from {model_path}...")
voice = piper.PiperVoice.load(model_path, config_path=config_path)

tamil_text = (
    "வணக்கம்! இது எம்.டி.ஆர்.எக்ஸ் அனிமேஷன் ஸ்டுடியோவின் புதிய தமிழ் குரல் பதிவு. "
    "இந்த மாதிரி ரஸா தரவுத்தளத்தில் பயிற்சி செய்யப்பட்டு, வணிக பயன்பாட்டிற்கான முழு உரிமம் கொண்டுள்ளது."
)

out_wav = Path("C:/mtrx-studio/storage/benchmark_acceptance/tamil_piper_rasa_female.wav")
out_wav.parent.mkdir(parents=True, exist_ok=True)

t0 = time.time()
with wave.open(str(out_wav), "wb") as wav_file:
    voice.synthesize_wav(tamil_text, wav_file, set_wav_format=True)
elapsed = time.time() - t0

probe = probe_media(str(out_wav))
print(f"Synthesized in {elapsed:.2f}s: duration={probe['duration_seconds']:.2f}s, sample_rate={probe['sample_rate']}Hz, channels={probe['channels']}")

# Copy to conversation artifact directory
art_wav = Path("C:/Users/maran/.gemini/antigravity/brain/e377a38e-6d59-46ce-b753-68e99fb65c0b/tamil_piper_rasa_female.wav")
import shutil
shutil.copyfile(str(out_wav), str(art_wav))
print(f"Copied Rasa audio sample to artifact dir: {art_wav}")
