# Pixel Science Explainer — make a viral 16-bit pixel-art body-science video from one topic

Turn an everyday biology or medical topic into a vertical 16-bit
pixel-art explainer reel: a shocking hook, a rewind, a slow-motion
cross-section, labeled anatomy, a time-lapse of the body healing itself,
a small scar, and a seamless loop. No voice. No narrator. Labels, time
markers, and a music/SFX bed tell the whole story.

## The numbers that define the result

- **9:16, 1080x1920, 30 fps, 25–40 seconds** (the reference is 36.8s).
- **Two scenes only:** outdoor "real world" + anatomical cross-section
  on a near-black background.
- **One pixel font**, uppercase English, labels type in letter by letter.
- **Time HUD top-left**, changing with every beat.
- **Fixed camera** in every shot. **Seamless loop.** No end card, no CTA.
- **Audio:** 8-bit chiptune + foley SFX only. No voice, ever.

## Step 1 — Take the topic

The user picks ONE topic. It must be a body mechanism that can be shown
on two time scales: ultra slow-motion (milliseconds) and fast-forward
(minutes, days, weeks). Good topics: mosquito bite, blister healing,
splinter, bruise, burn, paper cut, vaccine, bee sting, broken bone.

If the user has not picked one, ask them to pick one — do not pick for
them.

## Step 2 — Verify every fact

Verify the mechanism with OpenStax Anatomy & Physiology, MedlinePlus,
NHS, or WHO before scripting. **One fact = one label. One label = one
scene.** A fact you cannot verify does not go on screen. Write each fact
down with its source.

## Step 3 — Storyboard FIRST

Build a storyboard (an HTML page the user opens in their browser) with
every scene, its text, timing, and source. Show it to the user and get
their yes before rendering anything. Changes are cheapest in the
storyboard. The storyboard is drawn by the same engine as the video, so
what the user approves is what they get.

Structure the storyboard on the reference beats:

1. **Hook (0–2s):** the impact itself, in the first 2 seconds.
2. **Cross-section (~2s):** same wound magnified — the layered slice.
3. **Rewind (~2–3s):** `◀◀ REWIND` — the object reverses out, glitch.
4. **Slow-mo (~3–5s):** `▶ SLOW` — re-enters layer by layer, first label
   names it.
5. **Damage (minutes):** what breaks, in order, one label at a time.
6. **Clotting (minutes):** wound fills, platelets gather, fibrin spreads.
7. **Cleanup (hours/days):** macrophages clean, osteoclasts work bone.
8. **Rebuilding (weeks):** bone repair, new muscle, layers reform.
9. **Finishing (months):** new skin, cross-section fully healed.
10. **Payoff (months later):** back outside — bandage off, small scar.
11. **Loop:** the object flies in again, cut back to the opening frame.

## Step 4 — Two base plates

Make **two text-free pixel base plates**:

1. **Macro plate** — the outdoor scene: the body part, simple
   background, one light source.
2. **Micro plate** — the cross-section: skin (thin pink outer ring), fat
   (golden cell pattern), muscle (red fibres), vessels (red arteries,
   blue veins), nerves (thin yellow lines), bone (cream circle, yellow
   marrow).

Draw them in LibreSprite, Piskel, or Pixelorama (all free). Or generate
them with an image model and pixelize them: cut the background, shrink
the picture, reduce the colors. A plate works best with a plain
background, one subject, and a shape that is easy to recognize when
small.

## Step 5 — Pixel art

- **16-bit, detailed.** Crisp pixels, no blur, no anti-aliasing.
- **Limited, rich palette:** warm skin tones, deep reds for muscle,
  golden yellow for fat and bone marrow, cool blues and purples for
  backgrounds and veins.
- **Realistic proportions** for the outside world, dithered shading.
- **Blood is stylized pixel gore:** red droplet sprites, streaming blood,
  the clot as a mass of red dots.

## Step 6 — Animate

- **Frame by frame** in the pixel editor, or with a **Python engine**
  (Pillow + numpy, FFmpeg, no GPU): animate cells, swelling, and tissue
  regrowth on a **270x480 grid upscaled to 1080x1920**.
- **Slow-motion:** everything moves almost frame by frame.
- **Fast-forward:** cells move quickly, small particles flow, tissue
  rebuilds in visible steps.
- **Camera:** fixed in every shot. All motion happens inside the frame.

## Step 7 — Labels + time HUD

- **One pixel font**, small white, for everything.
- **Time HUD (top-left, dark box):** `◀◀ REWIND`, `▶ SLOW`,
  `▶▶ MINUTES`, `▶▶ HOURS`, `▶▶ DAYS`, `▶▶ WEEKS`, `▶▶ MONTHS`,
  `▶▶ MONTHS LATER` — changing with every beat.
- **Anatomical labels:** small pixel-font labels with a thin pointer line
  to the part. Each types in letter by letter, stays **1–2 seconds**,
  one at a time. **Uppercase English only** (A–Z, 0–9, spaces, hyphens,
  periods). Keep labels short.

## Step 8 — Music + SFX

- **8-bit chiptune music** — make the track in **BeepBox** (free,
  browser, no account; export WAV) — three moods (hook / slow-mo /
  healing), or a local MP3/WAV track with the mixer auto-ducking it
  behind SFX. Deeper control: **Furnace** or **FamiTracker**. Full tool
  list in `tools/music-and-sfx.md`.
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
  Loudest at the hook and at the slow-mo penetration. SFX are sparse —
  one sound per beat.

## Step 9 — Export

- **1080x1920, 30 fps, MP4, 25–40 seconds.** Ready to post. No
  watermark.
- **Seamless loop.** No end card, no CTA, no subscribe text.
- Also export the **social caption** for the post.

## Step 10 — QA before delivery

- Export a **6-panel QA contact sheet** and check every frame: every
  label spelled right, every label pointing at the right part, every time
  marker in the right order, the loop seamless, no blur, no broken
  pixels, no silent gaps.
- **Never send a video you know is flawed.** Fix first, send only after
  your own verification passes. The user does the verdict, never the QC.

## Hard rules

- No voice, no narration, ever.
- Pixel art only — no 3D, no smooth vector, no photorealistic footage.
- Fixed camera. One fact = one label. One label at a time.
- Every label is a verified fact.
- Labels are uppercase English only.
- The loop must be seamless. No end card, no CTA.
- Never copy another creator's characters, look, or systems. Each video
  gets ITS OWN topic and ITS OWN scenes.
- All tools are free. Aseprite ($19.99) and the MotionMind skill
  (Rp10,000) are paid — do not use them. Use LibreSprite, Piskel, or
  Pixelorama.

## Reference

The format in this skill comes from the arrow-healing reference video
(36.8s): broadhead arrow → REWIND → SLOW → MICRO-FRACTURE, PLUGGED
VESSEL, BARBS → PLATELETS, FIBRIN → MACROPHAGES, OSTEOCLASTS → BONE
REPAIR, NEW MUSCLE → NEW SKIN → SMALL SCAR → loop. Full breakdown in
`format/arrow-healing-reference.md`.
