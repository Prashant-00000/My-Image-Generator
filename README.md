# Stability Image Generator (Streamlit)

A simple Streamlit frontend for Stability AI text-to-image (SDXL). Generate, preview, and download images.

## Setup

1) Python 3.9+ is recommended.
2) Install deps:

```
pip install -r requirements.txt
```

3) Provide your API key (pick one):
- .env file: copy `.env.example` to `.env` and set `STABILITY_API_KEY`.
- Streamlit secrets: copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and set `STABILITY_API_KEY`.
- Hardcode in code: open `app.py` and set `KEY_FROM_CODE = "sk-..."` (not recommended for sharing).
- Or set an environment variable:
  - PowerShell: `$env:STABILITY_API_KEY = "sk-..."`

## Run

```
streamlit run app.py
```

## Notes
- Default engine: `stable-diffusion-xl-1024-v1-0`. You can change it in the sidebar.
- Do not commit your real API key to a public repo.
"# My-Image-Generator" 
"# My-Image-Generator" 
"# My-Image-Generator" 
