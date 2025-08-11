import os
import base64
from io import BytesIO
from typing import List, Optional

import requests
import streamlit as st
from PIL import Image

# Load environment variables from .env if present
try:
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
except Exception:
    pass

API_HOST = "https://api.stability.ai"
DEFAULT_ENGINE_ID = "stable-diffusion-xl-1024-v1-0"
ENV_VAR_NAME = "STABILITY_API_KEY"
TITLE_ENV_NAME = "APP_TITLE"
TITLE_DEFAULT = "My Image Generator "

# Optional fallback: paste your API key here to prefill the UI
KEY_FROM_CODE: Optional[str] = None  # e.g., "sk-..."


def generate_images(
    *,
    prompt: str,
    negative_prompt: Optional[str],
    cfg_scale: int,
    width: int,
    height: int,
    steps: int,
    samples: int,
    seed: Optional[int],
    api_key: str,
    engine_id: str = DEFAULT_ENGINE_ID,
) -> List[Image.Image]:
    """Call Stability text-to-image API and return generated PIL Images.

    Raises requests.HTTPError on non-200 responses.
    """
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    text_prompts = [{"text": prompt}]
    if negative_prompt:
        text_prompts.append({"text": negative_prompt, "weight": -1})

    payload = {
        "text_prompts": text_prompts,
        "cfg_scale": cfg_scale,
        "height": height,
        "width": width,
        "samples": samples,
        "steps": steps,
    }
    if seed is not None:
        payload["seed"] = seed

    url = f"{API_HOST}/v1/generation/{engine_id}/text-to-image"
    response = requests.post(url, json=payload, headers=headers, timeout=60)

    if response.status_code != 200:
        # Let caller show a friendly error
        try:
            details = response.json()
        except ValueError:
            details = {"error": response.text}
        http_err = requests.HTTPError(
            f"{response.status_code} {response.reason}: {details}"
        )
        raise http_err

    data = response.json()
    artifacts = data.get("artifacts", [])
    images: List[Image.Image] = []
    for artifact in artifacts:
        b64_data = artifact.get("base64", "")
        if not b64_data:
            continue
        image_bytes = BytesIO(base64.b64decode(b64_data))
        images.append(Image.open(image_bytes))

    return images


def main() -> None:
    try:
        secrets_title = st.secrets.get(TITLE_ENV_NAME)  # type: ignore[attr-defined]
    except Exception:
        secrets_title = None
    app_title = secrets_title or os.getenv(TITLE_ENV_NAME, TITLE_DEFAULT)
    st.set_page_config(page_title=app_title, page_icon="🎨", layout="centered")
    st.title(app_title)
    st.caption("Powered by Stable Diffusion XL via Stability AI")

    with st.sidebar:
        st.subheader("API Settings")
        # priority: streamlit secrets -> env var -> hardcoded fallback -> empty
        try:
            secrets_val: Optional[str] = st.secrets.get(ENV_VAR_NAME)  # type: ignore[attr-defined]
        except Exception:
            secrets_val = None
        default_key = secrets_val or os.getenv(ENV_VAR_NAME, KEY_FROM_CODE or "")
        api_key = st.text_input(
            "Stability API Key",
            type="password",
            value=default_key,
            help=f"Read from Streamlit secrets or env var {ENV_VAR_NAME} if set.",
        )
        engine_id = st.text_input("Engine ID", value=DEFAULT_ENGINE_ID)
        st.markdown("---")
        st.subheader("Generation Settings")
        width = st.selectbox("Width", options=[512, 768, 1024], index=2)
        height = st.selectbox("Height", options=[512, 768, 1024], index=2)
        cfg_scale = st.slider("CFG Scale", min_value=0, max_value=20, value=7)
        steps = st.slider("Steps", min_value=10, max_value=60, value=30)
        samples = st.slider("Samples", min_value=1, max_value=4, value=1)
        seed_enabled = st.checkbox("Set seed", value=False)
        seed: Optional[int] = None
        if seed_enabled:
            seed = st.number_input("Seed", min_value=0, max_value=2**31 - 1, value=0, step=1)

    st.markdown("## Enter your prompt")
    prompt = st.text_area(
        "Prompt",
        placeholder="A hyperrealistic photo of a red vintage car parked under cherry blossoms, golden hour lighting",
        height=100,
    )
    negative_prompt = st.text_input(
        "Negative prompt (optional)",
        placeholder="blurry, low quality, deformed, watermark",
    )

    generate = st.button("Generate", type="primary")

    if generate:
        if not api_key:
            st.error("Please provide your Stability API key in the sidebar.")
            st.stop()
        if not prompt.strip():
            st.error("Please enter a prompt.")
            st.stop()

        with st.spinner("Generating images..."):
            try:
                images = generate_images(
                    prompt=prompt.strip(),
                    negative_prompt=(negative_prompt or None),
                    cfg_scale=int(cfg_scale),
                    width=int(width),
                    height=int(height),
                    steps=int(steps),
                    samples=int(samples),
                    seed=seed,
                    api_key=api_key,
                    engine_id=engine_id,
                )
            except requests.HTTPError as http_err:
                st.error(f"Request failed: {http_err}")
                st.stop()
            except requests.RequestException as req_err:
                st.error(f"Network error: {req_err}")
                st.stop()

        if not images:
            st.warning("No images returned by the API.")
            st.stop()

        st.success(f"Generated {len(images)} image(s)")
        cols = st.columns(min(3, len(images)))
        for idx, img in enumerate(images):
            col = cols[idx % len(cols)]
            with col:
                st.image(img, caption=f"Image {idx+1}", use_container_width=True)
                # Prepare download
                buf = BytesIO()
                img.save(buf, format="PNG")
                buf.seek(0)
                st.download_button(
                    label="Download PNG",
                    data=buf,
                    file_name=f"stability_image_{idx+1}.png",
                    mime="image/png",
                    key=f"dl-{idx}",
                )

    with st.expander("Prompt tips"):
        st.markdown(
            "- Be specific about subject, style, lighting, and mood.\n"
            "- Add quality terms like 'high detail', '8k', 'photorealistic'.\n"
            "- Use negative prompts to avoid issues like blur or artifacts."
        )


if __name__ == "__main__":
    main()
