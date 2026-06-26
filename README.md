# Heroic Kudos

A [Claude Code](https://claude.com/claude-code) skill that turns a teammate's **real accomplishment** into a cinematic, funny, or iconic **hero image** — a "kudos." Sherlock Holmes for the person who hunted a nasty bug, moon-golf astronauts for the team that shipped the golf agent, Atlas straining under a glowing globe for the infra crew. The image is a gift: specific, affectionate, and a little absurd.

Images are generated with Google's **Nano Banana** (Gemini native image models), which can composite a real person's face into the scene.

![Example kudos](examples/example-kudos.png)

*A going-away kudos in the* Back to the Future *"Johnny B. Goode" moment.*

## What it does

- **Finds the match.** Given a person and what they did, it brainstorms a metaphor that fits *that* work, writes a ready-to-paste image prompt, and proposes taglines.
- **Generates the image.** With your own Gemini API key, it renders the kudos and composites in real faces from photos you provide.
- **Remembers (optional).** A small git-backed shared wiki lets a team build an append-only archive of past kudos, so new ones avoid repeating concepts and reuse what worked.

## Two ways to make a kudos

Same method either way — what decides whether you do it by hand is **how many people are in the kudos**:

- **1–3 people → let the skill do it (Option 1).** It composites the faces well on its own. Fastest path.
- **Bigger groups (~3+) → consider doing it by hand (Option 2)** in Figma Weave, where you can **face-swap** to fix one or more individual faces.

### Option 1 — let the skill do it

Run `/heroic-kudos` in Claude Code. It reads any shared memory, brainstorms the concept, writes the prompt, generates with Nano Banana, and (if you've set up the wiki) records it.

| | |
|---|---|
| ![Start the skill](tutorial/skill-1.png) **1. Start** — run `/heroic-kudos`. | ![It asks who/what/from](tutorial/skill-2.png) **2. It asks** who it's for, what they did, and who it's from. |
| ![It writes the prompt](tutorial/skill-3.png) **3. It writes the prompt** — full paragraph, short version, and taglines. | ![It generates and records](tutorial/skill-4.png) **4. It generates** the image and (optionally) records the kudos. |

### Option 2 — do it yourself in Figma Weave

Take the prompt the skill wrote and build the image yourself in [Figma Weave](https://weave.figma.com/), a node-based AI workflow builder. You'll need a Weave account and some credits. Every step is a node on the canvas.

#### Part 1 — build the pipeline and generate

**1. Add a Prompt node and paste your prompt.**

![Prompt node with the pasted prompt](tutorial/p1-1-prompt-node.png)

**2. Add a Nano Banana node.** Type **"Nano Banana"** in the node search — it autocompletes. Pick **Nano Banana Pro** for the best face fidelity.

![Adding the Nano Banana node](tutorial/p1-2-add-nano-banana.png)

**3. Drag in the face photo.** Find a clear photo from your company directory, LinkedIn, or the web — avoid blurry shots or avatars. To use more than one face, click **"Add Another Image Input"** on the node.

![Dragging the face photo onto the canvas](tutorial/p1-3-drag-face.png)

**4. Wire it up, set quality, and generate.** Connect the Prompt node and the image node into the Nano Banana node. Click the node to set **4K resolution** and **16:9 aspect ratio**, then generate. *Sometimes it takes a few tries to land the right one.*

![Wiring the nodes together](tutorial/gif-wire.gif)

#### Part 2 — advanced outputs (fixing faces)

Use this part when an image is great **but the face doesn't quite resemble the person** — common in group shots. It starts from the generated output and adds a few nodes to swap a clean face in.

**5. Crop the result to just the face.** Add a **Crop** node and frame it tight to the face.

![Cropping to just the face](tutorial/p2-1-crop-face.png)

**6. Swap the face.** Add a **Face Swap** node — feed it the crop plus a clean photo of the person's face. You can swap in *any* face — below we drop in Jeff Bezos to show it off.

![Face Swap node](tutorial/p2-2-face-swap.png)

![The face swap resolving](tutorial/gif-faceswap.gif)

**7. Composite the face back in** with a **Compositor** node (Background + Layer).

![Compositing the swapped face](tutorial/p2-3-composite.png)

**8. Export and download.** Wire the Compositor into an **Export** node and download the finished kudos.

![Export node](tutorial/p2-4-export.png)

**Same scene, any face.** Because the face is swapped in last, you can put anyone in the frame:

| | |
|---|---|
| ![With the creator's face](examples/farewell-james.png) **The creator** | ![With Jeff Bezos, parody](examples/farewell-bezos.png) **Jeff Bezos, parody** |

## Install

Copy the skill into your Claude Code skills directory:

```bash
git clone https://github.com/powderly/Kudos /tmp/Kudos
mkdir -p ~/.claude/skills/heroic-kudos
cp -R /tmp/Kudos/SKILL.md /tmp/Kudos/scripts /tmp/Kudos/references ~/.claude/skills/heroic-kudos/
```

Then start a new Claude Code session and run `/heroic-kudos`.

## Requirements

- **Claude Code.**
- **A Google Gemini API key** for image generation — get one at [aistudio.google.com/apikey](https://aistudio.google.com/apikey) (billing must be enabled; Nano Banana is not free). Provide it via the `GEMINI_API_KEY` env var or a file at `~/.config/heroic-kudos/api_key`. The key stays on your machine; it is never logged, committed, or stored.
- **Python 3.8+** (standard library only — no `pip install`).

You can also run the generator directly:

```bash
python3 scripts/generate_kudos_image.py \
  --prompt-file prompt.txt \
  --input-image alice.jpg --input-image bob.jpg \
  --model nano-banana-pro --aspect-ratio 16:9 \
  --out kudos.png
```

## Optional: a shared kudos wiki

The skill can read/write a shared, append-only archive of past kudos in a git repo of your choice. Set `repo_url` in `scripts/wiki_config.json` to **any git repo you control**, and the skill will `read` it before brainstorming and `append` to it after each kudos. It degrades gracefully (skips silently) when unconfigured or unreachable. **Never put an API key in that repo.**

## Use it from other agents (MCP)

Not on Claude Code? The same capability is exposed as an **MCP server** in [`mcp/`](mcp/), so any MCP-capable agent — **Kiro, Amazon Q Developer, Cursor, Claude Code** — can read the wiki, generate a kudos, and append it. One wrapper, every host. See [`mcp/README.md`](mcp/README.md) to register it.

## Notes

The Jeff Bezos image is parody of a public figure. Keep kudos celebratory and good-natured — see the guardrails in `SKILL.md`.

## License

MIT — see [LICENSE](LICENSE). Created by James "Powder" Powderly.
