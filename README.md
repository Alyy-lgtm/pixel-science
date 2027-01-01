# Pixel Science — make viral 16-bit pixel-art body-science explainer videos with Claude Code

Pick a topic. Get a readymade video. Same format as the arrow-healing
video: a shocking hook, a rewind, a slow-motion cross-section, labeled
anatomy, a time-lapse of the body healing itself, a small scar, and a
seamless loop — all in 16-bit pixel art, with no voice at all.

## The idea

"How X Works" explainers work because they start on something familiar
on the skin, cut beneath it, and return to the same body part with a new
meaning. This format does it in pixel art: one fixed cross-section frame,
one label at a time, and a time HUD that changes with every beat — so the
viewer keeps watching to see what happens next. The whole story is told
with labels, time markers, and a music/SFX bed. No narrator. No captions.
No end card.

## What's in here

| Folder / file | What it is |
|---|---|
| `CLAUDE.md` | **Read first.** The master instruction: pick a topic → make the same video as the reference. No voice, no 3D, no skipping steps. |
| `format/video-format.md` | The exact format — dimensions, duration, structure, label system, time HUD, palette, camera, audio, loop. |
| `format/arrow-healing-reference.md` | The worked example — the arrow video, beat by beat, all 12 labels and 8 time markers. |
| `workflows/make-a-video.md` | The step-by-step workflow with the prompts, from topic to finished MP4. |
| `tools/pixel-art-tools.md` | The tools — all free — plus the paid ones to avoid, and the fact sources. |
| `tools/music-and-sfx.md` | **The music + SFX tools** — BeepBox (chiptune), ChipTone / jsfxr / Bfxr (retro SFX), free libraries, Audacity (mixing). All free. |
| `.claude/skills/pixel-science-explainer/SKILL.md` | The skill Claude follows to make a video from a topic. |

## How Claude uses it

1. Read `CLAUDE.md` first.
2. Read `format/video-format.md` and `format/arrow-healing-reference.md`
   — know the exact target before anything else.
3. Take ONE topic from the user.
4. Verify every fact (OpenStax, MedlinePlus, NHS, WHO).
5. Storyboard first — show it to the user and get their yes.
6. Two base plates (macro + micro cross-section), pixel art, animate,
   labels + time HUD, 8-bit music + SFX.
7. Export 1080x1920, 30 fps, MP4, 25–40 seconds, seamless loop.
8. QA every frame before delivery.

## The format in one paragraph

9:16, 1080x1920, 30 fps, 25–40 seconds. Hook (0–2s, the impact itself)
→ cross-section (~2s) → REWIND → SLOW (slow-motion penetration, layer
by layer) → damage in minutes → clotting in minutes → cleanup in
hours/days → rebuilding in weeks → finishing in months → payoff months
later (small scar) → seamless loop back to the impact. Two scenes only:
an outdoor "real world" scene and an anatomical cross-section on a
near-black background. Fixed camera in every shot. One pixel font.
Time markers top-left. Labels type in letter by letter with a thin
leader line, one at a time. Music/SFX only — no voice.

## The reference video

A broadhead arrow hits a leg → REWIND → SLOW → the arrow penetrates the
skin layers, cracks the bone (MICRO-FRACTURE), plugs a vessel (PLUGGED
VESSEL), barbs hook tissue (BARBS) → MINUTES: platelets gather
(PLATELETS), fibrin mesh spreads (FIBRIN) → HOURS/DAYS: macrophages
clean (MACROPHAGES), osteoclasts work the bone (OSTEOCLASTS) → WEEKS:
bone repair (BONE REPAIR), new muscle (NEW MUSCLE) → MONTHS: new skin
(NEW SKIN) → MONTHS LATER: a small scar (SMALL SCAR) → the arrow flies
in again. 36.8 seconds. Full breakdown in
`format/arrow-healing-reference.md`.

## Sources

- **The reference video** (36.8s, 720x1280, 30 fps, no voice, no
  creator shown) — every beat, label, and time marker in this repo comes
  from a frame-by-frame analysis of it.
- **Pixel Science skill (CWYZ)** — the same format as a skill: two pixel
  base plates, Python engine, 8-bit chiptune + SFX, no GPU.
- **MotionMind Pixel Science** — Claude Code + pixel-science-explainer,
  storyboard first, pixelize tool.
- **Pixel Art Body Science Video Prompt (AhaPrompt)** — the prompt
  template for this exact format.
- **Rack (StackNet)** — retro 8-bit pixel-art educational explainer
  shorts, with fact verification.
- **Zack D Films** — the "How X Works" explainer DNA this format shares
  (hook → cross-section → labels → time-lapse → payoff), in 3D with a
  voice; this format is the same DNA in 2D pixel art with no voice.

## Notes

- The reference video shows no creator name, handle, or watermark — this
  repo does not attribute it to any channel. The skill repos call the
  genre "@8bit_sciences style".
- Labels are uppercase English only (the pixel font covers A–Z, 0–9,
  spaces, hyphens, periods).
- The CWYZ Pixel Science upstream repo has no LICENSE file declared —
  confirm rights with the author before commercial use.
- Aseprite ($19.99) and the MotionMind skill (Rp10,000) are paid — this
  repo uses the free routes (LibreSprite, Piskel, Pixelorama) instead.
