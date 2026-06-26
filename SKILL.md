---
name: heroic-kudos
description: Create celebratory "hero kudos" — cinematic, pop-culture-themed image prompts (and optional matching video prompts) that recognize a teammate or team for specific work. Use this whenever someone wants to make a kudos, shoutout image, recognition graphic, "deepfake kudos," team-celebration image, or a funny/epic hero portrait of a colleague for an accomplishment — even if they only say "celebrate so-and-so" or "make an image for my coworker who did X." Also use it to brainstorm the concept, place real people into character roles, write the tagline, or turn a finished still into a first-frame video prompt. The skill produces a ready-to-paste image-generation prompt and can generate the image directly with Nano Banana (Gemini), compositing real teammate faces into the scene when photos are provided.
---

# Heroic Kudos

A kudos turns a teammate's real accomplishment into an epic, funny, or iconic scene — Sherlock Holmes for the person who hunted down a nasty bug, a moon-golf astronaut for the team that shipped the golf agent, Atlas straining under a glowing globe for the infra crew, the School of Athens for the people who wrote the strategy doc. The image is a gift: specific, affectionate, and a little absurd.

The craft is in the **match**. A generic superhero picture is forgettable; the right metaphor for *this* person's *specific* work lands every time. Your whole job is to find that match, refine it with the person, and hand back a prompt that's ready to generate.

## The workflow

1. **Read the shared memory** — pull the common wiki of past kudos so you don't repeat concepts and can build on what worked.
2. **Anchor to the work** — get the name(s) and what they actually did.
3. **Read the headcount** — solo, duo, trio, or a famous-group-of-N drives composition.
4. **Brainstorm concepts** — offer a menu grouped by genre, anchored to the work.
5. **Refine** — the person narrows fast; follow their taste, don't over-explain.
6. **Write the prompt** — full version + short version + tagline options.
7. **Generate or hand off** — generate the image directly with Nano Banana (compositing real faces if photos are given); otherwise the prompt is the deliverable.
8. **Append to the shared memory** — record the finished kudos so the next user inherits it.
9. **(Optional) Video** — turn the still into a first-frame animation prompt.

Move quickly and stay collaborative. People doing kudos iterate in short bursts ("do the Bond one," "make them wear short shorts," "tagline is X") — match that energy. Don't lecture, don't pad. One good question beats three.

## Onboarding flow (what happens when the skill is invoked)

Run the flow in this order so the person is hooked on the fun part before any setup:

1. **Read the shared wiki first.** Run `python3 scripts/kudos_wiki.py read` and actually read the output. It's the shared, append-only memory of every kudos anyone has made — use it to avoid repeating a concept ("Sherlock was already used for a bug fix"), to mine the tagline library, and to reuse prompt patterns that worked. If it prints "[shared wiki not configured]" or "[shared wiki unreachable…]", that's fine — proceed without it (mention once that shared memory isn't available) and never let it block the kudos.
2. **Intake the kudos.** Ask for three things together (one short prompt, not an interrogation): **who it's for**, **why** (what they did), and **who it's from** (the sender's name or team, for attribution). If any of these are already in the conversation, don't re-ask — just confirm.
3. **Develop the concept and prompt.** Brainstorm → refine → write the full prompt + short version + taglines, exactly as in the steps below. Steer away from concepts already in the shared wiki. This is the heart of the work; do it before touching the API key.
4. **Offer to generate.** When there's a prompt the person is happy with, ask if they want you to render it for real with Nano Banana — or if they'd rather just take the prompt and generate it elsewhere. Generating needs their own Gemini API key, so make this a genuine yes/no: if they say no, the finished prompt is a complete, valuable deliverable on its own. Don't pressure.
5. **One-time key setup (only if they said yes and no key is configured).** Check whether a Gemini key is already configured (see below). If it is, generate silently. If it isn't, **you do all the scaffolding for them** — create the config folder and key file, set permissions, and open the file — so their only task is pasting the key in. Once set, never ask again.
6. **Append to the shared wiki (automatic).** Once the kudos is finalized, record it without being asked — run the `append` command (see "Shared memory" below), then tell the person it was recorded. If the wiki is unconfigured or unreachable, skip silently; never let it block or error the kudos.

The key step is deliberately late and only happens once — see "Generating the image directly with Nano Banana."

## Shared memory (the common wiki)

The skill keeps a **shared, append-only memory** in a git repo so that every user builds on everyone who came before — no matter who runs it, they read the same history and write back to it. This is what makes kudos #200 better than kudos #1.

**One-time setup (per team, not per user):** the repo URL lives in `scripts/wiki_config.json` (`repo_url`). Set it once to your team's git repo and commit it, so every install of the skill points at the same shared wiki. A runtime override is available via the `KUDOS_WIKI_REPO` env var. The script uses the user's existing git credentials; it never handles or stores them, and **no API key ever goes in this repo**.

**Read before brainstorming:**
```bash
python3 scripts/kudos_wiki.py read
```
Prints the preamble plus every past entry (honoree, accomplishment, concept, tagline, and the full prompt when one was saved). Scan it so you don't repeat concepts and can build on what worked.

**Append after finalizing (automatic):**
```bash
python3 scripts/kudos_wiki.py append \
  --honorees "Alex & Sam" \
  --accomplishment "Shipped a real-time data tool" \
  --concept "'Dino Park' Jurassic gates, a T-Rex mascot leading pixel raptors out" \
  --tagline "Welcome to Dino Park" \
  --author <sender's name> \
  --prompt-file prompt.txt
```
Each kudos is written as its own file under `entries/`, so concurrent writes from many users never conflict; the script pulls, commits, and pushes for you. Record the **author** (the sender from intake) and pass the same `--prompt-file` you generated with, so the prompt joins the shared library. Append automatically once the kudos is done — don't ask permission, but do tell the person it was recorded. **Graceful by design:** if the repo is unconfigured or unreachable (no VPN/midway, missing git identity), the script prints a notice and exits cleanly — the kudos is never blocked.

## Step 1 — Anchor to the work (the most important step)

Before any concept, know two things: **who** (names, and any visual details they offer — but never require a photo) and **what they did** (the specific accomplishment). The accomplishment is the seed of the metaphor:

- Fixed a bug / resolved customer issues → detective, exterminator, firefighter, bomb squad
- Launched / shipped a feature → product launch, moon landing, food truck "serving it hot," unveiling
- Built infrastructure / a platform → Atlas, railway builders, power-plant engineers, blacksmiths
- Strategy / docs / planning → School of Athens, founding fathers, war room, Renaissance scholars
- Saved resources / efficiency → firefighter, leak-plugger, Marie Kondo, train-stopper
- Coordination / invisible glue work → puppet master, conductor, air-traffic control, stage manager
- Mentorship / onboarding → Mr. Rogers, sensei/student, Sherpa, Yoda & Luke
- Hard research problem → mad scientists building a "monster," chalkboard geniuses, sculptors
- Media / external presence → magazine covers, anchormen, press conference, talk-show hosts
- Migration / moving something → animal migration, Moses, Oregon Trail, Noah's ark

If the work suggests an obvious visual pun (a tool named "Summit" → a mountain peak; "Rex" → a T-Rex at "Dino Park"), lean into it — puns land hard in kudos. See `references/concept-library.md` for a deeper menu organized by accomplishment type.

## Step 2 — Read the headcount

Composition is driven by how many people are featured:

- **Solo** → a single hero portrait. One iconic figure, one clear pose, the work woven into the props/setting.
- **Duo** → a dynamic between two: back-to-back, mentor/student, buddy-cop, wingmen, rivals, a shared task.
- **Trio** → three complementary roles (e.g., bomb squad: one finds it, one defuses it, one analyzes to prevent recurrence).
- **Groups (4+)** → reach for a **famous group of exactly N**. This is the cleanest way to make a big team shot feel intentional. Map real people to the named members.

Famous groups by size (full table in `references/concept-library.md`):

| N | Go-to references |
|---|---|
| 3 | Three Musketeers, three amigos, power trio |
| 4 | Fantastic Four, TMNT, the Beatles, four horsemen (positive) |
| 5 | Power Rangers, the Avengers (core), Ocean's-style crew |
| 7 | Seven Samurai, Magnificent Seven, Snow White's dwarfs |
| 9 | Fellowship of the Ring, the Muses, Supreme Court |
| 10–13 | Kitchen brigade, Last Supper (13), Ocean's crew, sports team, Constitutional Convention (scales to colony count) |

When you place real people into a famous group, **map names to roles explicitly** in the prompt ("Kelsey as Plato pointing upward, Bryan as Aristotle gesturing forward") so the generator and the face-swap step both know who goes where. Honor traits the person gives you (e.g., a pregnant colleague rendered "with dignity in flowing robes," a bald teammate, a red beard).

## Step 3 — Brainstorm concepts

When asked for ideas, give a **menu grouped by genre**, each option a one-liner with a sample tagline. Genres that consistently work: action-hero, classic film, sci-fi/fantasy, mythological/historical, sports, comedy/absurdist, and (for the right audience) a workplace-contrast angle. Aim for 3–6 strong options across a couple of genres rather than an exhaustive dump; end by asking which direction fits.

Two recurring engines worth knowing:

- **Office-supplies-as-superpowers** — staplers that throw lightning, coffee-stream repulsor beams, USB-cable lassos, sticky-note mandalas, paper-airplane arrows, a MacBook as Captain America's shield. Great for tech-team group shots.
- **Epic-pose / mundane-setting contrast** — heroic Marvel stances in a normal office with Slack notifications and a forgotten lunch visible. The gap between the drama and the banality *is* the joke.

If the person already knows what they want, skip the menu and go straight to the prompt.

## Step 4 — Refine

Follow the person's lead. They'll request swaps ("not a movie poster," "make the wizard an Asian woman with long black hair"), wardrobe details, specific text, or character reassignments. Apply changes precisely and re-output the affected prompt. Keep a light, enthusiastic tone — this is fun work.

## Step 5 — Write the prompt

Always deliver in this shape:

```
**PROMPT:**
[One rich paragraph: subject(s) + named role mapping, specific poses/actions,
the work woven in via props/setting/labels, lighting, style/medium, mood,
any on-image text. Photorealistic + the reference film's cinematography is a
reliable default. Put quoted on-image text in quotes.]

**SHORTER VERSION:**
[A compressed 2–4 sentence version with the same essentials, for tools with
short prompt limits or quick iteration.]

**TAGLINE OPTIONS:**
- [3–6 options — see Step 6]
```

Prompt-writing notes that matter:
- **Name the medium and reference** ("Renaissance fresco in the style of Raphael's School of Athens," "1970s police-drama triptych," "Jurassic Park gate scene"). Generators anchor hard on a named look.
- **Spell out on-image text exactly**, including titles, screen contents, and signs ("the sign reads 'DINO PARK' in the Jurassic Park font").
- **Describe each person's placement** in group shots; give the headcount up front and a per-person trait list when provided.
- **Specify aspect ratio / format** when it's a poster (27×40 theatrical), triptych (16:9, three equal panels), or overhead flat-lay.
- **Leave face-swap room** — these flows usually composite real faces in afterward, so describe the figure and role rather than inventing a specific face.

## Step 6 — Taglines

The best taglines **collide the source material with the work**: "Licensed to Code" (Bond + engineer), "The metric dashboard has spoken" (Matrix Oracle + metrics), "Mechanism for Executive Approval" (dry corp-speak under a Ninja Warrior course), "One Small Swing for Humans… One Hole in One for the Golf Agent" (moon landing + golf agent). Offer a few registers — epic, playful, pun-forward — and let the person pick or remix. When they hand you the tagline, drop it into the prompt verbatim as on-image text.

## Step 7 — Optional video prompt

If the person wants motion, write a **first-frame video prompt**: the generated still is frame one, and the prompt describes how it animates. Keep motion continuous and looping-friendly, animate each element briefly (the coffee stream keeps pouring, the sticky notes orbit faster, butterflies flow left-to-right following a gesture), hold any on-image text static, and specify a short duration (5–8s). State explicitly that the still is the starting frame.

## Generating the image directly with Nano Banana

This skill ships a script that renders the kudos using Google's **Nano Banana** (Gemini native image models). Always write the prompt first — the person usually wants to tweak it — then offer to generate.

**The script:** `scripts/generate_kudos_image.py` (standard library only; no `pip install` needed).

### The one-time API key step

Each person uses their **own** Gemini API key. The script finds the key in two places, checked in order: the `GEMINI_API_KEY` environment variable, then a persistent config file at `~/.config/heroic-kudos/api_key`. Either one means it's "hardwired" and you never ask again.

**Do as much as possible FOR the person.** The only thing you genuinely cannot do is type their secret key (see the safety rule below) — so do *everything else* yourself and leave them exactly one action: paste the key and save.

**Step A — Ask first whether they even want to generate.** Before any setup, confirm they want a real rendered image (vs. just taking the prompt elsewhere). Explain briefly *why* a key is needed:

> To render the image I use **Nano Banana Pro** (Google's Gemini image model) — it's what composites real teammate faces into the scene. It needs your own Gemini API key. It's not free (~$0.04/image and up, billing must be enabled). You can grab one in a minute at https://aistudio.google.com/apikey.

If they **don't** want to, that's completely fine — stop here and hand over the finished prompt. Don't push.

**Step B — Check whether a key is already configured (never prints the secret):**

```bash
if [ -n "$GEMINI_API_KEY" ] || [ -f ~/.config/heroic-kudos/api_key ]; then echo "key: configured"; else echo "key: missing"; fi
```

- **If `configured`** → go straight to generating. Say nothing about keys.
- **If `missing`** and they said yes → do the scaffolding in Step C.

**Step C — You build everything; they only paste.** Ask permission ("Want me to set up the key file for you?"), then run this yourself — it creates the folder, creates an empty key file, locks down permissions, and opens the file in their editor:

```bash
mkdir -p ~/.config/heroic-kudos && \
: > ~/.config/heroic-kudos/api_key && \
chmod 600 ~/.config/heroic-kudos/api_key && \
open -e ~/.config/heroic-kudos/api_key
```

Then tell them: *"I've created and opened the key file. Paste your key from https://aistudio.google.com/apikey as the first line, save (⌘S), and tell me when it's done."* When they confirm, re-run the Step B check (which never prints the value) to verify it's now `configured`, then generate. If `open -e` isn't available (non-Mac), fall back to telling them the exact file path to paste into, or offer the env-var route (`export GEMINI_API_KEY=...` in their shell profile).

**Critical safety rule — never handle the raw key yourself.** The key is a credential, and limiting your own access to it is the point. Create the *empty* file for them, but the *person* types/pastes the key. Never transcribe, echo, print, `printf`, or otherwise write the raw key value yourself; never save it into Claude's memory; never commit it. If they paste the key into chat, do **not** write it to the file for them — point them back to the opened file and have them paste it there. Verify only via the existence check above, which never reveals the value.

### Why Nano Banana fits kudos

It does image *editing and multi-subject composition*, not just text-to-image. You can pass real teammate face photos with `--input-image` and the model composites those people into the scene — the whole point of a kudos. With no input images it's plain text-to-image.

### Usage

```bash
# Text-to-image:
python3 scripts/generate_kudos_image.py --prompt-file prompt.txt --out kudos.png

# Composite real faces into the scene (the typical kudos case):
python3 scripts/generate_kudos_image.py \
  --prompt-file prompt.txt \
  --input-image alice.jpg --input-image bob.jpg \
  --model nano-banana-pro --aspect-ratio 16:9 \
  --out kudos.png
```

Write the long prompt to a file and pass `--prompt-file` (cleaner than shell-escaping a paragraph). Collect any face photos the person provides into `--input-image` flags, mapping them to the roles you named in the prompt.

### Model choice

- `nano-banana` (`gemini-2.5-flash-image`) — fast, cheap, the default for a single subject or quick iteration.
- `nano-banana-2` (`gemini-3.1-flash-image`) — newer; better in-image text rendering and 4K. Good when the tagline/title text must render crisply.
- `nano-banana-pro` (`gemini-3-pro-image-preview`) — highest fidelity; handles many input images and several subjects at once. **Use it for group shots** where multiple real faces are composited.

After generating, present the saved image file and offer to iterate (tweak the prompt, swap a face, change the tagline) and regenerate. If the script errors on the key, network, or billing, relay the message plainly and fall back to handing over the prompt text — don't claim an image was made when it wasn't.

## Guardrails — keep it celebratory

Kudos are affectionate recognition. Keep concepts flattering and good-natured:

- **Never degrading or dehumanizing.** No cages, captivity, violence directed at the honoree, or imagery that mocks rather than celebrates. If a "funny" idea would embarrass or demean the person, redirect to something that still lands the joke through *elevation* (the Severance "melon party" works because it satirizes corporate ritual, not the people).
- **Real people get heroic, consensual framing.** You're placing colleagues into flattering roles. Don't generate compromising, intimate, or defamatory scenes of real individuals, and don't attach real public figures to invented quotes or endorsements beyond light, obviously-affectionate parody.
- **Respect traits people share** (pregnancy, baldness, etc.) with dignity, never as the punchline.
- **Mind minors.** These are workplace-colleague celebrations; keep everything appropriate for a professional audience.

If a request crosses into demeaning territory, say so briefly and offer a celebratory alternative — that's almost always what the person actually wants.

## Reference files

- `references/concept-library.md` — deeper menu of concepts organized by accomplishment type, the full famous-groups-by-headcount table, recurring comedic devices, and worked examples of work→metaphor→tagline.
- `scripts/generate_kudos_image.py` — generates the kudos image via Nano Banana (Gemini); supports compositing real faces with `--input-image` and model/aspect-ratio selection. See "Generating the image directly with Nano Banana" above.
- `scripts/kudos_wiki.py` + `scripts/wiki_config.json` — the shared, append-only memory (git-backed): `read` before brainstorming, `append` after finalizing. Set `repo_url` once per team. Degrades gracefully when unconfigured or unreachable. See "Shared memory (the common wiki)" above.
