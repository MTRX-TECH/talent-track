import urllib.request
import json

urls = [
    "https://huggingface.co/api/models/ezhilkumaran/piper-tamil",
    "https://huggingface.co/api/models/tinisoft/piper-ta_IN-rasa_male-medium",
    "https://huggingface.co/api/models/tinisoft/piper-ta_IN-rasa_female-medium",
    "https://huggingface.co/api/models/rhasspy/piper-voices",
]

for url in urls:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            print(f"=== {data.get('id')} ===")
            print(f"License: {data.get('cardData', {}).get('license')}")
            print(f"Tags: {data.get('tags')}")
            print(f"Downloads: {data.get('downloads')}")
    except Exception as e:
        print(f"Error fetching {url}: {e}")
