#!/usr/bin/env python3
"""
Heroic Kudos — MCP server.

Exposes the heroic-kudos skill to ANY MCP-capable agent (Claude Code, Kiro,
Amazon Q Developer, Cursor, ...). It wraps the same standalone scripts the
Claude Code skill uses, so behavior is identical everywhere:

  - read_kudos_wiki   -> the shared, append-only memory of past kudos
  - generate_kudos    -> render the image with Nano Banana (Gemini)
  - append_kudos      -> record a finished kudos back to the shared wiki

Requirements: Python 3.10+, the `mcp` package, and (for generation) a
GEMINI_API_KEY in the environment or at ~/.config/heroic-kudos/api_key.
The API key is read by the child script from the environment; this server
never logs, prints, stores, or transmits it.

Run:  python3 server.py        (stdio transport)
"""

import os
import subprocess
import sys
import tempfile

from mcp.server.fastmcp import FastMCP

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "scripts")  # ../scripts
PY = sys.executable
HOME = os.path.expanduser("~")

INSTRUCTIONS = """\
Heroic Kudos turns a teammate's real accomplishment into a cinematic, funny, or
iconic hero image — a gift that makes them feel seen. Workflow:

1. Call read_kudos_wiki FIRST — read every past kudos so you don't repeat a
   concept and can reuse taglines/prompts that worked.
2. Get the essentials: who it's for, what they specifically did, who it's from.
3. Brainstorm a metaphor matched to THAT work (the match is everything). Let the
   headcount drive composition: solo portrait / duo dynamic / trio / famous
   group-of-N for big teams.
4. Write a rich image prompt (subject + named roles, poses, the work woven into
   props/labels, lighting, style/medium, on-image text) plus tagline options.
5. Call generate_kudos with the prompt and any face-photo paths to composite real
   people in (needs GEMINI_API_KEY). Use model "nano-banana-pro" for groups.
6. Call append_kudos to record the finished kudos so the next person inherits it.

Keep it specific, keep it kind, make it rip."""

mcp = FastMCP("heroic-kudos", instructions=INSTRUCTIONS)


def _run(args):
    """Run a bundled script with the inherited environment (so GEMINI_API_KEY /
    git credentials flow through). Returns the CompletedProcess."""
    return subprocess.run(
        [PY] + args, cwd=SCRIPTS, capture_output=True, text=True,
        env=os.environ.copy(),
    )


def _abs(path):
    """Expand ~ and make absolute. Relative paths resolve under the home dir so
    output lands somewhere predictable regardless of the server's cwd."""
    p = os.path.expanduser(path)
    return p if os.path.isabs(p) else os.path.join(HOME, p)


@mcp.tool()
def read_kudos_wiki() -> str:
    """Read the shared, append-only wiki of past kudos. Run this BEFORE
    brainstorming so you avoid repeating concepts and can reuse what worked.
    Degrades gracefully (returns a notice) if the wiki repo is unconfigured or
    unreachable."""
    p = _run(["kudos_wiki.py", "read"])
    out = (p.stdout or "").rstrip()
    note = (p.stderr or "").strip()
    if note:
        out = (out + "\n\n[notice] " + note).strip()
    return out or "(no output)"


@mcp.tool()
def append_kudos(
    honorees: str,
    accomplishment: str,
    concept: str,
    tagline: str = "",
    author: str = "",
    prompt: str = "",
) -> str:
    """Append a finished kudos to the shared wiki (call AFTER the image is done).

    honorees: who it's for. accomplishment: what they did. concept: short
    description of the visual concept. tagline: the on-image tagline (optional).
    author: who made it / the sender. prompt: the full image prompt to archive
    (optional but recommended). Skips gracefully if the wiki isn't configured."""
    args = ["kudos_wiki.py", "append",
            "--honorees", honorees,
            "--accomplishment", accomplishment,
            "--concept", concept]
    if tagline:
        args += ["--tagline", tagline]
    if author:
        args += ["--author", author]
    pf = None
    try:
        if prompt:
            fd, pf = tempfile.mkstemp(suffix=".txt", prefix="kudos-prompt-")
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(prompt)
            args += ["--prompt-file", pf]
        p = _run(args)
    finally:
        if pf and os.path.exists(pf):
            os.remove(pf)
    return ((p.stdout or "") + (p.stderr or "")).strip() or "(no output)"


@mcp.tool()
def generate_kudos(
    prompt: str,
    out: str = "kudos.png",
    input_images: list[str] | None = None,
    model: str = "nano-banana-pro",
    aspect_ratio: str = "16:9",
) -> str:
    """Generate the kudos image with Nano Banana (Gemini). Requires a Gemini API
    key in the environment (GEMINI_API_KEY) or at ~/.config/heroic-kudos/api_key.

    prompt: the full image prompt. out: output path (relative paths save under
    the home directory). input_images: paths to face photos to composite real
    people into the scene. model: nano-banana | nano-banana-2 | nano-banana-pro
    (use -pro for several faces). aspect_ratio: e.g. 16:9, 1:1, 9:16.

    Returns the saved file path on success, or the model's message if it
    declined (which can happen intermittently — try again or rephrase)."""
    out_path = _abs(out)
    fd, pf = tempfile.mkstemp(suffix=".txt", prefix="kudos-prompt-")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(prompt)
    args = ["generate_kudos_image.py", "--prompt-file", pf,
            "--out", out_path, "--model", model, "--aspect-ratio", aspect_ratio]
    for img in (input_images or []):
        args += ["--input-image", _abs(img)]
    try:
        p = _run(args)
    finally:
        os.remove(pf)
    msg = ((p.stdout or "") + "\n" + (p.stderr or "")).strip()
    if p.returncode == 0 and os.path.exists(out_path):
        return f"Saved: {out_path}\n{msg}".strip()
    return msg or "Generation failed (no output)."


if __name__ == "__main__":
    mcp.run()
