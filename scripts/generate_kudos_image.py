#!/usr/bin/env python3
"""
generate_kudos_image.py — Generate a kudos image with Google's "Nano Banana"
(Gemini native image models) via the Gemini API generateContent endpoint.

Why this exists: the heroic-kudos workflow usually composites real teammate
faces into a cinematic scene. Nano Banana does image *editing* and multi-subject
composition, so you can pass one or more reference face photos with --input-image
and the model will place those people into the generated scene. With no input
images it works as plain text-to-image.

Requirements:
  - Env var GEMINI_API_KEY (get one from Google AI Studio).
  - Network egress to generativelanguage.googleapis.com.
  - Python 3.8+ (uses only the standard library — no pip install needed).

Examples:
  # Text-to-image, default model:
  python generate_kudos_image.py \
      --prompt-file prompt.txt --out kudos.png

  # Composite two real faces into a group scene with the Pro model:
  python generate_kudos_image.py \
      --prompt "Two astronauts golfing on the moon, ..." \
      --input-image alice.jpg --input-image bob.jpg \
      --model nano-banana-pro --aspect-ratio 16:9 \
      --out realtime_park.png
"""

import argparse
import base64
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request

# Friendly aliases -> current Gemini image model IDs (verified June 2026).
# Nano Banana      = fast/cheap default
# Nano Banana 2    = newer, 4K, stronger in-image text
# Nano Banana Pro  = highest fidelity, up to ~14 input images / 5 subjects
MODEL_ALIASES = {
    "nano-banana": "gemini-2.5-flash-image",
    "nano-banana-2": "gemini-3.1-flash-image",
    "nano-banana-pro": "gemini-3-pro-image-preview",
}
DEFAULT_MODEL = "gemini-2.5-flash-image"

API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
EXT_BY_MIME = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp"}

# Persistent key location (so users "hardwire once" without editing shell profiles).
CONFIG_KEY_PATH = os.path.expanduser("~/.config/heroic-kudos/api_key")


def load_api_key() -> str:
    """Find the Gemini key from the env var first, then the persistent config file."""
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        return key.strip()
    if os.path.isfile(CONFIG_KEY_PATH):
        with open(CONFIG_KEY_PATH, "r", encoding="utf-8") as f:
            first_line = f.readline().strip()
        if first_line:
            return first_line
    sys.exit(
        "Error: no Gemini API key found — set it up FOR the user, don't make them do it.\n"
        "If you're running this via the heroic-kudos skill, follow its 'one-time API key step':\n"
        "create the empty key file for them and open it, then have THEM paste their key in.\n"
        f"  Create the file:  mkdir -p ~/.config/heroic-kudos && : > {CONFIG_KEY_PATH} && chmod 600 {CONFIG_KEY_PATH}\n"
        f"  Open for paste:   open -e {CONFIG_KEY_PATH}\n"
        "The key goes on the first line of that file (env var GEMINI_API_KEY also works).\n"
        "Get a key at https://aistudio.google.com/apikey (billing must be enabled).\n"
        "Never type or paste the raw key value yourself — only the user enters their own key."
    )


def resolve_model(model_arg: str) -> str:
    """Map a friendly alias to a model ID, or pass through a raw ID."""
    return MODEL_ALIASES.get(model_arg, model_arg)


def read_prompt(args) -> str:
    if args.prompt_file:
        with open(args.prompt_file, "r", encoding="utf-8") as f:
            return f.read().strip()
    if args.prompt:
        return args.prompt
    sys.exit("Error: provide --prompt or --prompt-file.")


def encode_image(path: str) -> dict:
    """Read an image file into a Gemini inlineData part."""
    if not os.path.isfile(path):
        sys.exit(f"Error: input image not found: {path}")
    mime, _ = mimetypes.guess_type(path)
    if mime is None or not mime.startswith("image/"):
        mime = "image/jpeg"  # reasonable default
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime, "data": data}}


def build_payload(prompt: str, input_images, aspect_ratio) -> dict:
    parts = [{"text": prompt}]
    for img in input_images or []:
        parts.append(encode_image(img))

    # responseModalities must include IMAGE; including TEXT too is the broadly
    # compatible choice (the base model can otherwise return only a text
    # explanation if it declines, which we surface to the user).
    generation_config = {"responseModalities": ["TEXT", "IMAGE"]}
    if aspect_ratio:
        generation_config["imageConfig"] = {"aspectRatio": aspect_ratio}

    return {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": generation_config,
    }


def call_api(model_id: str, api_key: str, payload: dict) -> dict:
    url = f"{API_BASE}/{model_id}:generateContent"
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")[:800]
        sys.exit(f"Gemini API HTTP {e.code} error:\n{detail}")
    except urllib.error.URLError as e:
        sys.exit(
            f"Network error reaching the Gemini API: {e.reason}\n"
            "If you're in a sandbox, generativelanguage.googleapis.com may be "
            "blocked by the egress allowlist — run this where that domain is allowed."
        )


def extract_image_and_text(response: dict):
    """Pull the first image part and any text parts from the response."""
    candidates = response.get("candidates") or []
    if not candidates:
        sys.exit(f"No candidates returned. Raw response:\n{json.dumps(response)[:800]}")
    parts = candidates[0].get("content", {}).get("parts", []) or []

    image_part = None
    texts = []
    for part in parts:
        inline = part.get("inlineData") or part.get("inline_data")
        if inline and inline.get("data"):
            image_part = inline
        elif "text" in part:
            texts.append(part["text"])

    return image_part, "\n".join(texts).strip()


def main():
    ap = argparse.ArgumentParser(description="Generate a kudos image with Nano Banana (Gemini).")
    ap.add_argument("--prompt", help="Prompt text (or use --prompt-file).")
    ap.add_argument("--prompt-file", help="Path to a file containing the prompt.")
    ap.add_argument("--out", default="kudos.png", help="Output image path (default: kudos.png).")
    ap.add_argument(
        "--model",
        default="nano-banana",
        help="Model: nano-banana | nano-banana-2 | nano-banana-pro, or a raw Gemini model ID. "
        "Use nano-banana-pro for group shots with several faces.",
    )
    ap.add_argument(
        "--input-image",
        action="append",
        help="Reference image to composite (e.g. a teammate's face). Repeat for multiple.",
    )
    ap.add_argument(
        "--aspect-ratio",
        help="Optional aspect ratio, e.g. 1:1, 16:9, 4:3, 3:4, 9:16.",
    )
    args = ap.parse_args()

    api_key = load_api_key()

    model_id = resolve_model(args.model)
    prompt = read_prompt(args)
    payload = build_payload(prompt, args.input_image, args.aspect_ratio)

    print(f"Generating with {model_id} ...", file=sys.stderr)
    response = call_api(model_id, api_key, payload)
    image_part, text = extract_image_and_text(response)

    if text:
        print(f"Model text: {text}", file=sys.stderr)

    if not image_part:
        sys.exit(
            "No image was returned. The model may have declined or only returned "
            "text (shown above). Try rephrasing the prompt."
        )

    # Pick an extension matching the returned mime type; respect --out if it
    # already has an image extension.
    mime = image_part.get("mimeType") or image_part.get("mime_type") or "image/png"
    out_path = args.out
    if not os.path.splitext(out_path)[1]:
        out_path += EXT_BY_MIME.get(mime, ".png")

    with open(out_path, "wb") as f:
        f.write(base64.b64decode(image_part["data"]))

    print(f"Saved: {out_path}")


if __name__ == "__main__":
    main()
