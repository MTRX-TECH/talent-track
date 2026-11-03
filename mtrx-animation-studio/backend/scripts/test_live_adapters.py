import time
import httpx
from PIL import Image
from pathlib import Path
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.config import settings

print("=== 1. GEMINI LIVE ADAPTER CHECK ===")
if settings.GEMINI_API_KEY:
    print(f"GEMINI_API_KEY found: {settings.GEMINI_API_KEY[:8]}... (configured model: {settings.GEMINI_MODEL_STORY})")
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.GEMINI_MODEL_STORY}:generateContent?key={settings.GEMINI_API_KEY}"
        t0 = time.time()
        res = httpx.post(url, json={"contents": [{"parts": [{"text": "Reply with JSON: {\"test\": \"success\"}"}]}], "generationConfig": {"response_mime_type": "application/json"}}, timeout=15)
        print(f"Gemini HTTP {res.status_code} in {time.time()-t0:.2f}s: {res.text[:200]}")
    except Exception as e:
        print(f"Gemini live test error: {e}")
else:
    print("GEMINI_API_KEY is not set in backend/.env. Using LocalStoryAdapter (offline fallback) as expected under ₹0 budget.")

print("\n=== 2. POLLINATIONS LIVE ADAPTER TEST ===")
prompt = "cinematic vertical anime background, ancient temple at twilight, 9:16 aspect ratio"
encoded_prompt = httpx.URL("", params={"q": prompt}).params.get("q")
poll_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=720&height=1280&nologo=true"
print(f"Querying Pollinations URL: {poll_url}")

t0 = time.time()
try:
    with httpx.Client(timeout=45.0) as client:
        res = client.get(poll_url, headers={"User-Agent": "MTRXStudio/1.0"})
    elapsed = time.time() - t0
    print(f"Pollinations HTTP {res.status_code} received in {elapsed:.2f}s, size: {len(res.content)} bytes")
    if res.status_code == 200:
        out_p = Path("C:/mtrx-studio/storage/benchmark_acceptance/pollinations_live_test.jpg")
        out_p.write_bytes(res.content)
        with Image.open(out_p) as img:
            print(f"Image verified: format={img.format}, size={img.size}, mode={img.mode}")
        # Copy to artifact directory for user visual inspection
        art_p = Path("C:/Users/maran/.gemini/antigravity/brain/e377a38e-6d59-46ce-b753-68e99fb65c0b/pollinations_live_test.jpg")
        import shutil
        shutil.copyfile(str(out_p), str(art_p))
        print(f"Copied live Pollinations image to artifact dir: {art_p}")
except Exception as e:
    print(f"Pollinations live test error: {e}")
