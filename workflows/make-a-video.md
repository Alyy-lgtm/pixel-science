# Make a video — the workflow, from topic to finished MP4

> The user picks ONE topic. You make the whole readymade video. Follow
> these steps in order. Do not skip the storyboard or the QA.

## Step 0 — The topic (the user picks it)

The topic must be a body mechanism that can be shown on **two time
scales**: ultra slow-motion (milliseconds) and fast-forward (minutes,
days, weeks). Good topics: a mosquito bite, a blister healing, a splinter,
a bruise, a burn, a paper cut, a vaccine, a bee sting, a broken bone.
Bad topics: anything that cannot be shown as a cross-section + a healing
time-lapse.

**Your prompt to the user (if they have not picked one):**

> Pick one topic — a mosquito bite, a blister, a splinter, a bruise, a
> burn, a paper cut, or anything that happens under the skin. I will make
> the whole video from it.

## Step 1 — Verify every fact

Before scripting, verify the mechanism with trustworthy sources:
**OpenStax Anatomy & Physiology, MedlinePlus, NHS, WHO.** One fact
becomes one label, and one label becomes one scene. A fact you cannot
verify does not go on screen. Write down each fact with its source.

## Step 2 — Storyboard FIRST (show the user, get their yes)

Build a storyboard (an HTML page the user opens in their browser) that
shows every scene with its text, timing, and source. The storyboard is
drawn by the same engine as the video, so what the user approves is what
they get. **Do not render anything before the user says yes to the
storyboard.** Changes are cheapest here.

The storyboard has one row per beat (see `format/video-format.md`):
hook → cross-section → rewind → slow-mo → damage → clotting → cleanup →
rebuilding → finishing → payoff → loop. Each row: time, time marker,
label, what is on screen, and the source for the fact.

## Step 3 — Two base plates (macro + micro)

Make **two text-free pixel base plates**:

1. **Macro plate** — the outdoor "real world" scene: the body part, a
   simple background, one light source. Text-free.
2. **Micro plate** — the anatomical cross-section: skin, fat, muscle,
   vessels, nerves, bone. Every layer clearly drawn. Text-free.

Draw them in LibreSprite, Piskel, or Pixelorama (all free). Or generate
them with an image model and pixelize them (shrink, cut the background,
reduce the colors). A plate works best with a plain background, one
subject, and a shape that is easy to recognize when small.

## Step 4 — Pixel art

- **16-bit pixel art.** Detailed, crisp pixels, no blur, no
  anti-aliasing. Limited, rich palette: warm skin tones, deep reds for
  muscle, golden yellow for fat and bone marrow, cool blues and purples
  for backgrounds and veins.
- **Realistic proportions for the outside world**, drawn in pixel art
  with dithering for shading.
- **Inside scene:** a circular cross-section (like a microscope view) of
  skin, fat, muscle, vessels, nerves, and bone. Every layer clearly
  drawn: skin = thin pink outer ring; fat = golden cell pattern; muscle
  = red fibres; blood vessels = red (arteries) and blue (veins) tubes;
  nerves = thin yellow lines; bone = cream circle with yellow marrow.

## Step 5 — Animate

- **Frame by frame** in the pixel editor, or with a **Python engine**
  (Pillow + numpy, FFmpeg, no GPU): animate cells, swelling, and tissue
  regrowth on a **270x480 grid upscaled to 1080x1920**.
- **Slow-motion:** everything moves almost frame by frame.
- **Fast-forward:** cells move quickly, small particles flow, tissue
  rebuilds in visible steps.
- **Camera:** fixed in every shot. No camera moves. (One exception: a
  slow zoom-in from the outside scene into the cross-section, and a final
  zoom-out back to the outside scene showing the healed result — if the
  video uses it, keep it slow and smooth.)

## Step 6 — Labels + time HUD

- **One pixel font**, small white, for everything.
- **Time HUD (top-left, small pixel label in a dark box):** the time
  label changes with every beat (`◀◀ REWIND`, `▶ SLOW`, `▶▶ MINUTES`,
  `▶▶ HOURS`, `▶▶ DAYS`, `▶▶ WEEKS`, `▶▶ MONTHS`, `▶▶ MONTHS LATER`).
- **Anatomical labels:** small pixel-font labels with a thin pointer
  line to the part. Each label **types in letter by letter**, stays
  **1–2 seconds**, one at a time. Labels are **uppercase English only**
  (A–Z, 0–9, spaces, hyphens, periods) — keep them short.

## Step 7 — Music + SFX (no voice)

- **8-bit chiptune music** — make the track in **BeepBox** (free,
  browser, no account; export WAV) — three short loops: a tense hook
  loop, a slow eerie loop for the slow-mo, a warm rising loop for the
  healing time-lapse. Deeper control: **Furnace** or **FamiTracker**.
  Full tool list in `tools/music-and-sfx.md`.
- **Foley SFX** — generate them in **ChipTone** (free, CC0 — first
  choice), **jsfxr** (free, fastest), or **Bfxr** (free, widest range):
  impact, rewind glitch, slow-mo, squelch, cell movement. Ready-made
  sounds only from **Freesound** (check each license), **Pixabay**, or
  **Mixkit** — and only when you cannot generate the sound.
- **Mix in Audacity** (free) — music bed under SFX at all times, duck it
  when an SFX plays.
- **Real recorded sounds (the 3-tool pipeline):** **Openverse** finds CC0
  sounds (free API, no key), **Earshot** checks which one fits (Claude
  can't hear — Earshot listens and scores them), **Real SFX** puts each
  one on the exact frame. Full detail in `tools/music-and-sfx.md`. Our
  video has no voice, so Real SFX's job here is frame-exact placement
  only.
- **No voice, no narration, ever.** Continuous bed, no silent gaps.
  Loudest at the hook and at the slow-mo penetration.
- SFX are sparse — one sound per beat, never overlapping the music.

## Step 8 — Export

- **1080x1920, 30 fps, MP4, 25–40 seconds.** Ready to post. No
  watermark.
- **Seamless loop:** the last frame cuts back to the opening impact
  frame. No end card, no CTA, no subscribe text.
- Also export the **social caption** for the post.

## Step 9 — QA before delivery (never skip)

- Export a **6-panel QA contact sheet** and check every frame yourself:
  every label spelled right, every label pointing at the right part,
  every time marker in the right order, the loop seamless, no blur, no
  broken pixels, no silent gaps in the audio.
- **Never send a video you know is flawed.** Fix first, send only after
  your own verification passes. The user does the verdict, never the QC.
- If a frame is wrong, fix it and re-check. New filename per fixed
  delivery.
