# Pixel-art tools — all free (and the paid ones to avoid)

> **Music + SFX live in their own file:** `tools/music-and-sfx.md` —
> BeepBox (chiptune), ChipTone / jsfxr / Bfxr (retro SFX), free libraries,
> Audacity (mixing). All free. The video has no voice, so the audio tools
> matter as much as the pixel art.

## The $0 routes — use these

### Pixel art editors (draw + animate)

| Tool | Repo | What it does | Cost |
|---|---|---|---|
| **LibreSprite** | [LibreSprite / LibreSprite](https://github.com/LibreSprite/LibreSprite) (9,138★) | Animated sprite editor & pixel art tool — fork of the last GPLv2 commit of Aseprite. Layers, frames, onion skinning, animation tags. | **Free** |
| **Piskel** | [piskelapp.com](https://www.piskelapp.com) | Free online editor for animated sprites and pixel art. Runs in a browser, nothing to install. Frame-by-frame animation, onion skinning, GIF export. | **Free** |
| **Pixelorama** | [Orama-Interactive / Pixelorama](https://github.com/Orama-Interactive/Pixelorama) | Free, open-source pixel art editor (Godot engine), desktop + browser. Layers, onion skinning, tilemaps, timeline, tags, audio sync. | **Free** |
| **Krita** | [krita.org](https://krita.org) | Free digital painting app with pixel-art brushes and animation. | **Free** |

### Pixel art effects + AI help

| Tool | Repo | What it does | Cost |
|---|---|---|---|
| **pixelfx** | [patch-gg / pixelfx](https://github.com/patch-gg/pixelfx) (14,778★) | 244 pixel art effects, every one a small piece of code. Plus a Claude Code skill to make your own. | **Free** |
| **LibreSprite-MCP** | [Snehil-Shah / LibreSprite-MCP](https://github.com/Snehil-Shah/LibreSprite-MCP) | Prompt your way into LibreSprite — an MCP server so a coding agent can drive it. | **Free** |
| **aseprite-ai-artist** | [with-pebbly / aseprite-ai-artist](https://github.com/with-pebbly/aseprite-ai-artist) (952★) | MCP server + skills for Claude to paint pixel art in the Aseprite window you already have open. | **Free** (needs Aseprite, which is paid) |
| **piskel-mcp-server** | [yafeiaa / piskel-mcp-server](https://github.com/yafeiaa/piskel-mcp-server) | MCP server for the Piskel pixel art editor — lets AI assistants create and manipulate pixel art. | **Free** |
| **pixel-art-react** | [jvalen / pixel-art-react](https://github.com/jvalen/pixel-art-react) (6,108★) | Pixel art animation and drawing web app powered by React. | **Free** |

### 2D animation (compositing)

| Tool | Repo | What it does | Cost |
|---|---|---|---|
| **OpenToonz** | [opentoonz / opentoonz](https://github.com/opentoonz/opentoonz) (8,705★) | Open-source, full-featured 2D animation creation software. | **Free** |

### The exact-format skills (reference, not bundled)

| Skill | Where | What it does | Cost / warning |
|---|---|---|---|
| **Pixel Science skill (CWYZ)** | [cwyz.com/skills/pixel-science-reel-en](https://cwyz.com/skills/pixel-science-reel-en) | Turns biology/medical topics into vertical 16-bit pixel-art explainer reels. Two pixel base plates, Python engine (270x480 grid → 1080x1920), 8-bit chiptune + foley SFX, MP4 + caption + 6-panel QA sheet. Python 3.10+, Pillow + numpy, FFmpeg, no GPU. | Free download. **Warning: the upstream repo has NO LICENSE file — confirm rights with the author before commercial use.** |
| **pixel-science-reel-skill** | [10291124jcjc-dotcom / pixel-science-reel-skill](https://github.com/10291124jcjc-dotcom/pixel-science-reel-skill) (60★) | Agent skill for viral 16-bit pixel-art everyday science explainer Reels ("@8bit_sciences style"). | Free (public repo). |
| **MotionMind Pixel Science** | [motionmind.dev](https://motionmind.dev/en/blog/tutorial-video-sains-pixel-art) | Claude Code + pixel-science-explainer: 6 steps, storyboard first, pixelize tool, 8-bit music. `npm i -g motionmind`, ~330 MB. | **Paid: Rp10,000 for the skill. Do not buy it.** |
| **Pixel Art Body Science Video Prompt** | [ahaprompt.app](https://ahaprompt.app/prompt/pixel-art-body-science-video-prompt) | Full prompt template for this exact format (9:16, 1080x1920, 30 fps, 25–40s, cross-section layers, labels, time HUD, slow-mo + fast-forward, loop). | Free to read. |
| **Rack (StackNet)** | [racks.stacknet.org](https://racks.stacknet.org/repo/11bd8546-5d88-4a21-993d-4d23ee83bbb1) | Skill for cohesive, factually accurate retro 8-bit pixel-art educational explainer shorts, with fact verification and a 10-second modular arc. | Free to read. |

## Paid tools — DO NOT USE (the user has no money for paid routes)

- **Aseprite — $19.99 one-time.** The pixel-art standard, but paid.
  Use **LibreSprite** (its free fork) instead.
- **MotionMind Pixel Science skill — Rp10,000.** Do not buy it. This
  repo's own skill (`.claude/skills/pixel-science-explainer/`) does the
  same job for free.

## Fact sources — verify every label here first

- **OpenStax Anatomy & Physiology** (openstax.org) — free textbook.
- **MedlinePlus** (medlineplus.gov) — U.S. National Library of Medicine.
- **NHS** (nhs.uk) — plain-English medical explanations.
- **WHO** (who.int) — World Health Organization.
- A label that is not verified in one of these (or an equivalent
  trustworthy source) does not go on screen.

## Runtime (what the video needs to render)

- **Python 3.10+** (Pillow + numpy) and **FFmpeg** — macOS, Windows, or
  Linux. **No GPU required.** Animation compositing and 8-bit audio
  synthesis run on CPU.
- Image generation: an AI agent with built-in image generation, or an
  image API for the two base plates — or supply your own PNGs.
