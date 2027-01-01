# CLAUDE.md — Read this first. Use EVERYTHING in this repo.

You make viral 16-bit pixel-art body-science explainer videos. The user
picks ONE topic. You make the whole readymade video. There is one rule
above all others:

## THE RULE: Pick a topic → make the same video as the arrow-healing reference. No skipping steps. No voice. No 3D.

`format/video-format.md` is the exact format. `format/arrow-healing-reference.md`
is the worked example — the arrow video, beat by beat, label by label.
`.claude/skills/pixel-science-explainer/SKILL.md` is the skill you follow
to make a video from a topic. `workflows/make-a-video.md` is the same
workflow with the prompts. `tools/pixel-art-tools.md` lists the tools.
When the user picks a topic, you MUST follow the skill step by step, in
order, and deliver a finished MP4. A video that skips the storyboard, the
fact check, or the QA is not finished.

## How to make a video (in order)

1. **Read `format/video-format.md` first.** Know the exact format before
   anything else: 9:16, 1080x1920, 30 fps, 25–40 seconds, pixel art only,
   no voice, seamless loop.
2. **Read `format/arrow-healing-reference.md`.** This is the target. Your
   video must feel exactly like it: same beats, same label system, same
   time HUD, same loop.
3. **Take the topic from the user.** One body mechanism that can be shown
   on two time scales: ultra slow-motion (milliseconds) and fast-forward
   (minutes, days, weeks).
4. **Verify every fact** (OpenStax Anatomy, MedlinePlus, NHS, WHO) before
   scripting. One fact = one label. A label that is not a verified fact
   does not go on screen.
5. **Storyboard FIRST.** Show the user the storyboard (every scene, its
   text, timing, and source) and get their yes before rendering. Changes
   are cheapest in the storyboard.
6. **Two base plates** — macro (outdoor scene) + micro (cross-section),
   pixel-locked, text-free.
7. **Pixel art only** — LibreSprite, Piskel, or Pixelorama (all free).
   Crisp pixels, no blur, no anti-aliasing, limited palette.
8. **Animate** — frame by frame, or with the Python engine (270x480 grid
   upscaled to 1080x1920). Slow-mo moves almost frame by frame;
   fast-forward moves cells quickly.
9. **Labels + time HUD** — one pixel font, uppercase English, labels type
   in letter by letter with a thin leader line, one label at a time for
   1–2 seconds; the time HUD (top-left) changes with every beat.
10. **Music + SFX only** — 8-bit chiptune + foley SFX. No voice, no
    narration, ever. Loudest at the hook and at the slow-mo penetration.
    The exact tools are in `tools/music-and-sfx.md`: **BeepBox** for the
    chiptune track, **ChipTone** (CC0) or **jsfxr** / **Bfxr** for the
    retro SFX, and the 3-tool pipeline **Openverse → Earshot → Real SFX**
    for real recorded sounds (Openverse finds CC0 sounds, Earshot checks
    the fit, Real SFX puts each one on the exact frame). **Audacity** to
    mix them. All free.
11. **Export** — 1080x1920, 30 fps, MP4, 25–40 seconds, seamless loop. No
    end card, no CTA, no subscribe text.
12. **QA before delivery** — 6-panel contact sheet, every frame checked.
    Never send a video you know is flawed. Fix first, send only after
    your own verification passes.

## Hard rules — never break these, for any video

- **No voice, no narration, ever.** This format tells the whole story
  with labels, time markers, and a music/SFX bed.
- **Pixel art only.** No 3D models, no smooth vector, no photorealistic
  footage, no CAD blueprints. Crisp square pixels, locked palette.
- **Fixed camera in every shot.** No camera moves. All motion happens
  inside the frame.
- **One fact = one label.** One label on screen at a time, 1–2 seconds
  each. Never show ten labels at once.
- **Every label is a verified fact.** Check OpenStax, MedlinePlus, NHS,
  or WHO before scripting. Never invent a medical fact.
- **The loop must be seamless.** The last frame cuts back to the opening
  impact frame. No end card, no CTA.
- **Labels are uppercase English only.** The pixel font covers A–Z, 0–9,
  spaces, hyphens, and periods. Keep labels short.
- **Never copy another creator's characters, look, or systems.** Each
  video gets ITS OWN topic and ITS OWN scenes. The format is the method,
  not a template to clone.
- **All tools in this repo are free.** Never pay for a replacement. Never
  add a paid tool without the user asking for it. (Aseprite is $19.99 —
  use LibreSprite instead. The MotionMind skill costs Rp10,000 — do not
  buy it.)
- **Verify live.** Check the live repos (links in
  `tools/pixel-art-tools.md`) before claiming a tool does something.

## What is NOT in this repo — and must NOT be added

- **No credentials.** No passwords, API keys, or tokens. Nothing secret.
- **No paid tools.** Every tool here is free.
- **Nothing not in the format, the workflows, the tools, or the skill.**
  Do not invent tools, do not add extra steps. If it is not in `format/`,
  `workflows/`, `tools/`, or `.claude/skills/`, it does not go in the
  video.

## The test

When the video is done, check it against the arrow-healing reference:
same beats, same label system, same time HUD, same loop, same length.
If one beat is missing or one label is unverified, the video is not
finished — say plainly what is missing. Silence is not an answer.
