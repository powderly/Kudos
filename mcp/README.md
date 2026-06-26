# Heroic Kudos — MCP server

Exposes the heroic-kudos skill as **MCP tools**, so any MCP-capable agent
(Claude Code, Kiro, Amazon Q Developer, Cursor, …) can make kudos — not just
Claude Code. It wraps the same standalone scripts the skill uses, so behavior is
identical everywhere.

## Tools

| Tool | When |
|---|---|
| `read_kudos_wiki()` | **Before** brainstorming — pulls every past kudos so you don't repeat concepts. |
| `generate_kudos(prompt, out, input_images, model, aspect_ratio)` | Render the image with Nano Banana (Gemini); composites real faces from `input_images`. |
| `append_kudos(honorees, accomplishment, concept, tagline, author, prompt)` | **After** finalizing — record it to the shared wiki. |

The server also ships **instructions** (the condensed playbook), so the host agent knows the full workflow.

## Requirements

- **Python 3.10+** and the MCP SDK: `pip install mcp`
- **A Gemini API key** for `generate_kudos` — set `GEMINI_API_KEY` in your environment, or save it to `~/.config/heroic-kudos/api_key`. **Do not put the key in the MCP config JSON below** — the server reads it from the environment / that file and never logs or stores it.
- **git** (for the shared wiki). Point it at your repo by setting `repo_url` in `../scripts/wiki_config.json`, or via the `KUDOS_WIKI_REPO` env var. Unconfigured/unreachable → it degrades gracefully.

## Register it

All hosts use the same stdio MCP shape — point `command`/`args` at this file (use the **absolute path**).

**Claude Code** (CLI):
```bash
claude mcp add heroic-kudos -- python3 /ABSOLUTE/PATH/TO/Kudos/mcp/server.py
```

**Kiro** — `.kiro/settings/mcp.json` (workspace) or `~/.kiro/settings/mcp.json` (user):
```json
{
  "mcpServers": {
    "heroic-kudos": {
      "command": "python3",
      "args": ["/ABSOLUTE/PATH/TO/Kudos/mcp/server.py"],
      "env": { "KUDOS_WIKI_REPO": "" }
    }
  }
}
```

**Amazon Q Developer** — `~/.aws/amazonq/mcp.json` (global) or `.amazonq/mcp.json` (workspace): same `mcpServers` block as above.

> Set `KUDOS_WIKI_REPO` to your shared kudos repo if you want shared memory (leave empty to run without it). Keep your **Gemini API key out of this file** — use the environment or `~/.config/heroic-kudos/api_key`.

## Run it directly (debug)

```bash
python3 server.py   # stdio transport; Ctrl-C to stop
```

Restart your agent after registering, and it'll discover `read_kudos_wiki`, `generate_kudos`, and `append_kudos`.
