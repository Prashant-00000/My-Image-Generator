import os
import base64
from io import BytesIO

import requests
from PIL import Image

API_HOST = "https://api.stability.ai"
ENGINE_ID = "stable-diffusion-xl-1024-v1-0"
ENV_VAR_NAME = "STABILITY_API_KEY"

# Optional fallback: paste your API key here if you don't want to use an environment variable
# Example: KEY_FROM_CODE = "sk-..."
KEY_FROM_CODE = None

API_KEY = os.getenv(ENV_VAR_NAME) or KEY_FROM_CODE

if not API_KEY:
    raise RuntimeError(
        "Missing Stability API key. Either set the env var or paste your key into KEY_FROM_CODE.\n"
        f"PowerShell: $env:{ENV_VAR_NAME} = ''"
    )

API_URL = f"{API_HOST}/v1/generation/{ENGINE_ID}/text-to-image"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}

data = {
    "text_prompts": [
        {"text": "a man jumping off the mountain" },
    ],
    "cfg_scale": 7,
    "height": 1024,
    "width": 1024,
    "samples": 1,
    "steps": 30,
}

try:
    response = requests.post(API_URL, json=data, headers=headers, timeout=60)
except requests.RequestException as exc:
    raise SystemExit(f"Request failed: {exc}")

print("Status code:", response.status_code)

if response.status_code == 200:
    try:
        payload = response.json()
    except ValueError:
        raise SystemExit("Expected JSON response but received non-JSON content.")

    print("Response JSON keys:", list(payload.keys()))
    images_data = payload.get("artifacts", [])
    if not images_data:
        raise SystemExit("No artifacts found in the response.")

    for i, img_data in enumerate(images_data):
        image_bytes = BytesIO(base64.b64decode(img_data.get("base64", "")))
        img = Image.open(image_bytes)
        out_path = f"output_{i}.png"
        img.save(out_path)
        print(f"Saved {out_path}")
        try:
            img.show()
        except Exception:
            pass
else:
    print("Error body:", response.text)
    response.raise_for_status()
