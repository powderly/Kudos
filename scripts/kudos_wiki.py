#!/usr/bin/env python3
"""
kudos_wiki.py — shared, append-only memory for the heroic-kudos skill.

Every kudos anyone makes is appended to a shared git repo so future kudos can
build on past work: avoid repeating concepts, grow the tagline library, and see
prompts that worked. All users of the skill point at the SAME repo (configured
once in wiki_config.json), so kudos #200 benefits from the 199 before it.

Design: each kudos is written as its OWN file under entries/, with a unique
filename (timestamp + author + honoree + random suffix). Because no two writers
ever touch the same path, concurrent appends from many users never conflict in
git. The `read` command assembles all entries into one view.

Two modes:
  read    -> pull latest, print the preamble + every past entry (run this BEFORE
             brainstorming so you know what's already been done)
  append  -> pull latest, add a new entry file, commit, push (run this AFTER a
             kudos is finalized)

Config: scripts/wiki_config.json (repo_url, branch, local_dir, entries_subdir).
Runtime overrides: env KUDOS_WIKI_REPO, KUDOS_WIKI_LOCAL_DIR.
Auth: uses the user's existing git credentials (SSH / credential helper / midway).
Requirements: git on PATH; Python 3.8+ (standard library only).

Examples:
  python kudos_wiki.py read
  python kudos_wiki.py append \
      --honorees "Alex & Sam" \
      --accomplishment "Shipped a real-time data tool" \
      --concept "'Dino Park' Jurassic gates, a T-Rex mascot leading pixel raptors out" \
      --tagline "Welcome to Dino Park" \
      --author powder \
      --prompt-file prompt.txt
"""

import argparse
import datetime
import json
import os
import re
import secrets
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(HERE, "wiki_config.json")

PREAMBLE = """# Heroic Kudos — Shared Wiki

Shared, append-only memory for the heroic-kudos skill. Every kudos made by anyone
using the skill is recorded here so future kudos can build on past work — avoid
repeating concepts, grow the tagline library, and reuse prompt patterns that worked.

Read this whole page before brainstorming a new kudos. Entries live in the
`entries/` directory, one file per kudos, shown below in chronological order.
Don't edit past entries; the skill appends new ones automatically.
"""


def load_config():
    cfg = {
        "repo_url": "",
        "branch": "main",
        "local_dir": "~/.cache/heroic-kudos/wiki",
        "entries_subdir": "entries",
    }
    if os.path.isfile(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            disk = json.load(f)
        for k in cfg:
            if k in disk and disk[k]:
                cfg[k] = disk[k]
    # runtime overrides
    cfg["repo_url"] = os.environ.get("KUDOS_WIKI_REPO", cfg["repo_url"])
    cfg["local_dir"] = os.environ.get("KUDOS_WIKI_LOCAL_DIR", cfg["local_dir"])
    cfg["local_dir"] = os.path.expanduser(cfg["local_dir"])
    return cfg


def git(args, cwd, check=False):
    """Run a git command; return (rc, stdout, stderr)."""
    proc = subprocess.run(
        ["git"] + args, cwd=cwd, capture_output=True, text=True
    )
    if check and proc.returncode != 0:
        sys.exit(
            f"git {' '.join(args)} failed (rc={proc.returncode}):\n{proc.stderr.strip()}"
        )
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def not_configured_notice():
    print(
        "[shared wiki not configured]\n"
        "Set repo_url in scripts/wiki_config.json (or the KUDOS_WIKI_REPO env var) "
        "to your git repo so the skill can share memory across users. "
        "Proceeding without shared memory is fine.",
        file=sys.stderr,
    )


def unreachable_notice(detail=""):
    """A configured repo we couldn't reach/clone/push. Skip memory; never block a kudos."""
    first = (detail or "").strip().splitlines()[0] if (detail or "").strip() else ""
    print(
        "[shared wiki unreachable — skipping memory step]\n"
        "Couldn't reach the shared wiki repo (e.g. no network/VPN/midway, missing git "
        "credentials, or no commit identity). The kudos is unaffected — proceeding without "
        "shared memory." + (f"\nDetail: {first}" if first else ""),
        file=sys.stderr,
    )


def repo_has_commits(local_dir):
    rc, _, _ = git(["rev-parse", "--verify", "HEAD"], cwd=local_dir)
    return rc == 0


def clone_or_pull(cfg):
    """Ensure a local clone exists and is up to date. Returns the local dir."""
    local = cfg["local_dir"]
    branch = cfg["branch"]
    git_dir = os.path.join(local, ".git")

    if not os.path.isdir(git_dir):
        os.makedirs(os.path.dirname(local) or ".", exist_ok=True)
        # Clone (works for empty remotes too, just yields an empty working tree).
        rc, _, err = git(["clone", cfg["repo_url"], local], cwd=".")
        if rc != 0:
            sys.exit(f"Could not clone shared wiki repo:\n{err}")
    else:
        if repo_has_commits(local):
            # Integrate others' entries; autostash guards any stray local changes.
            git(["pull", "--rebase", "--autostash", "origin", branch], cwd=local)

    # Make sure we're on the configured branch (handles fresh/empty clones).
    if repo_has_commits(local):
        git(["checkout", branch], cwd=local)
    else:
        git(["checkout", "-B", branch], cwd=local)
    return local


def ensure_preamble(local_dir):
    readme = os.path.join(local_dir, "README.md")
    if not os.path.isfile(readme):
        with open(readme, "w", encoding="utf-8") as f:
            f.write(PREAMBLE)
        git(["add", "README.md"], cwd=local_dir)


def slug(text, maxlen=40):
    s = re.sub(r"[^a-zA-Z0-9]+", "-", (text or "").strip().lower()).strip("-")
    return s[:maxlen] or "kudos"


def cmd_read(cfg):
    if not cfg["repo_url"]:
        not_configured_notice()
        return 0
    # A configured repo we can't reach must never block the kudos flow: any
    # clone/pull/filesystem failure degrades to a warning + success exit.
    try:
        local = clone_or_pull(cfg)
        readme = os.path.join(local, "README.md")
        if os.path.isfile(readme):
            with open(readme, "r", encoding="utf-8") as f:
                print(f.read().rstrip())
        else:
            print(PREAMBLE.rstrip())

        entries_dir = os.path.join(local, cfg["entries_subdir"])
        files = []
        if os.path.isdir(entries_dir):
            files = sorted(fn for fn in os.listdir(entries_dir) if fn.endswith(".md"))
        print(f"\n## Archive ({len(files)} entries)\n")
        if not files:
            print("_No kudos recorded yet — this one will be the first._")
        for fn in files:
            with open(os.path.join(entries_dir, fn), "r", encoding="utf-8") as f:
                print(f.read().rstrip())
            print("\n---")
    except (SystemExit, Exception) as e:
        unreachable_notice(str(e))
    return 0


def cmd_append(cfg, args):
    if not cfg["repo_url"]:
        not_configured_notice()
        return 0
    # Recording memory is best-effort: if the repo is unreachable, git identity is
    # unset, or the push can't land, warn and skip — the kudos itself is already done.
    try:
        return _append_impl(cfg, args)
    except (SystemExit, Exception) as e:
        unreachable_notice(str(e))
        return 0


def _append_impl(cfg, args):
    local = clone_or_pull(cfg)
    ensure_preamble(local)

    entries_dir = os.path.join(local, cfg["entries_subdir"])
    os.makedirs(entries_dir, exist_ok=True)

    author = args.author or os.environ.get("USER") or "unknown"
    now = datetime.datetime.now(datetime.timezone.utc)
    stamp = now.strftime("%Y-%m-%dT%H%M%SZ")
    fname = f"{stamp}-{slug(author,20)}-{slug(args.honorees,30)}-{secrets.token_hex(2)}.md"
    fpath = os.path.join(entries_dir, fname)

    lines = [
        f"### {args.honorees} — {now.strftime('%Y-%m-%d')} ({author})",
        f"- **Accomplishment:** {args.accomplishment}",
        f"- **Concept:** {args.concept}",
        f"- **Tagline:** {args.tagline}" if args.tagline else "- **Tagline:** —",
    ]
    if args.prompt_file and os.path.isfile(args.prompt_file):
        with open(args.prompt_file, "r", encoding="utf-8") as f:
            prompt_text = f.read().strip()
        lines += ["", "<details><summary>Full prompt</summary>", "", "```", prompt_text, "```", "</details>"]
    with open(fpath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    git(["add", "--", fpath], cwd=local, check=True)
    # README may also be newly staged by ensure_preamble.
    rc, _, err = git(
        ["commit", "-m", f"kudos: {args.honorees} ({author})"], cwd=local
    )
    if rc != 0:
        sys.exit(
            "git commit failed. If it mentions identity, set it once:\n"
            "  git config --global user.name 'Your Name'\n"
            "  git config --global user.email 'you@example.com'\n"
            f"\n{err}"
        )

    # Push with pull-rebase retry. Because entries are unique files, rebases are
    # clean (no two writers share a path), so this converges quickly.
    branch = cfg["branch"]
    for attempt in range(3):
        rc, _, err = git(["push", "-u", "origin", branch], cwd=local)
        if rc == 0:
            print(f"Appended and pushed: {cfg['entries_subdir']}/{fname}")
            return 0
        git(["pull", "--rebase", "--autostash", "origin", branch], cwd=local)
    sys.exit(f"Could not push to shared wiki after retries:\n{err}")


def main():
    ap = argparse.ArgumentParser(description="Shared append-only wiki for heroic-kudos.")
    sub = ap.add_subparsers(dest="mode", required=True)

    sub.add_parser("read", help="Print the shared wiki (run before brainstorming).")

    ap_app = sub.add_parser("append", help="Append a kudos and push (run after finalizing).")
    ap_app.add_argument("--honorees", required=True, help="Who the kudos is for.")
    ap_app.add_argument("--accomplishment", required=True, help="What they did.")
    ap_app.add_argument("--concept", required=True, help="Short concept description.")
    ap_app.add_argument("--tagline", default="", help="The tagline used.")
    ap_app.add_argument("--author", help="Who made the kudos (defaults to $USER).")
    ap_app.add_argument("--prompt-file", help="Optional file with the full prompt to embed.")

    args = ap.parse_args()
    cfg = load_config()
    if args.mode == "read":
        sys.exit(cmd_read(cfg))
    elif args.mode == "append":
        sys.exit(cmd_append(cfg, args))


if __name__ == "__main__":
    main()
