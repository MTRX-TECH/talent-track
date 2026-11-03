import urllib.request
from pathlib import Path

DEST_DIR = Path("C:/mtrx-studio/storage/models/piper")
DEST_DIR.mkdir(parents=True, exist_ok=True)

models = [
    {
        "name": "ta_IN-rasa_female-medium",
        "onnx_url": "https://huggingface.co/tinisoft/piper-ta_IN-rasa_female-medium/resolve/main/ta_IN-rasa_female-medium.onnx",
        "json_url": "https://huggingface.co/tinisoft/piper-ta_IN-rasa_female-medium/resolve/main/ta_IN-rasa_female-medium.onnx.json",
    },
    {
        "name": "ta_IN-rasa_male-medium",
        "onnx_url": "https://huggingface.co/tinisoft/piper-ta_IN-rasa_male-medium/resolve/main/ta_IN-rasa_male-medium.onnx",
        "json_url": "https://huggingface.co/tinisoft/piper-ta_IN-rasa_male-medium/resolve/main/ta_IN-rasa_male-medium.onnx.json",
    }
]

for m in models:
    onnx_dest = DEST_DIR / f"{m['name']}.onnx"
    json_dest = DEST_DIR / f"{m['name']}.onnx.json"

    if not onnx_dest.exists():
        print(f"Downloading {m['name']}.onnx...")
        urllib.request.urlretrieve(m["onnx_url"], str(onnx_dest))
        print(f"Downloaded {onnx_dest} ({onnx_dest.stat().st_size / (1024*1024):.1f} MB)")
    else:
        print(f"{onnx_dest.name} already exists.")

    if not json_dest.exists():
        print(f"Downloading {m['name']}.onnx.json...")
        urllib.request.urlretrieve(m["json_url"], str(json_dest))
        print(f"Downloaded {json_dest}")
    else:
        print(f"{json_dest.name} already exists.")

print("All Rasa CC-BY-4.0 models downloaded successfully.")
