# Music + SFX — the audio tools for this format

> This video has **no voice, no narration, ever**. The whole story is
> told with labels, time markers, and a music/SFX bed. So the audio tools
> matter as much as the pixel art. Everything here is **free**.

## The audio rules (from the format)

- **8-bit chiptune music** — three moods per video (hook / slow-mo /
  healing), or one local MP3/WAV track with the mixer auto-ducking it
  behind SFX.
- **Foley SFX** — impact, rewind glitch, slow-mo, squelch, cell
  movement. One sound per beat, sparse, never overlapping the music.
- **Continuous bed, no silent gaps.** Loudest at the opening impact and
  at the slow-mo penetration.
- **No voice, no narration, ever.** No AI voice, no real voice, no
  whisper, no hum.

## Make the music — 8-bit chiptune (free)

| Tool | Where | What it does | Cost |
|---|---|---|---|
| **BeepBox** | [beepbox.co](https://beepbox.co) — GitHub: [johnnesky / BeepBox](https://github.com/johnnesky/BeepBox) (1,200+★, MIT) | Free, open-source, browser-based chiptune maker. Click notes on a grid (square, triangle, sawtooth, FM, noise channels), hear it instantly. No account, no install. The whole song lives in the URL — copy it to save it. Export WAV / MP3 / MIDI / JSON. **This is the first choice for this format.** | **Free** |
| **JummBox** | [jummbus.bitbucket.io](https://jummbus.bitbucket.io) | The best-known BeepBox fork — same idea, more waveforms and effects. | **Free** |
| **Furnace** | GitHub: [tildearrow / furnace](https://github.com/tildearrow/furnace) (4,023★) | Free, open-source multi-system chiptune tracker (NES, Game Boy, Sega, and more). Deeper than BeepBox when you want real tracker control. | **Free** |
| **FamiTracker** | [famitracker.com](https://famitracker.com) | Free NES chiptune tracker (Windows). Classic 8-bit sound, exports WAV. | **Free** |

**How to use them for this video:** make three short loops in BeepBox —
a tense hook loop (0–2s), a slow eerie loop for the slow-mo penetration,
and a warm rising loop for the healing time-lapse. Export as WAV, mix in
Audacity.

## Make the SFX — retro 8-bit sound effects (free)

| Tool | Where | What it does | Cost / license |
|---|---|---|---|
| **ChipTone** | [sfbgames.itch.io / chiptone](https://sfbgames.itch.io/chiptone) (browser, Windows, macOS) | Free retro SFX synth by SFB Games. Eight starting presets (Coin, Zap, Boom, Jump, 1UP, Lose, Hurt, Blip), 10 wave shapes, pitch/volume envelopes, piano keyboard to play any note. Most control of the three. **First choice for this format.** | **Free. All sounds CC0** — free for any purpose, commercial included. |
| **jsfxr** | [sfxr.me](https://sfxr.me) (browser) | Free browser port of the original sfxr. Press a preset (Pickup/Coin, Laser/Shoot, Explosion, Powerup, Hit/Hurt, Jump, Blip/Select), keep pressing until one sounds close, mutate, export WAV. Fastest of the three. | **Free tier: unrestricted commercial use**, WAV export. A paid Pro ($3/mo) adds MP3/OGG export — **do not buy it, the free WAV export is enough.** |
| **Bfxr** | [bfxr.net](https://bfxr.net) (browser) | Free, open-source (MIT) descendant of sfxr with the widest range — 23 synths, including footsteps and a mixer for layering two sounds. Export WAV. | **Free** |
| **sfxr** (original) | [drpetter.se](https://drpetter.se) | The original 2007 retro SFX maker (Windows, MIT). | **Free** |

**Which SFX each beat needs:**

| Beat | Sound | Make it with |
|---|---|---|
| Hook (impact) | Sharp hit + blood burst | ChipTone "Boom" / jsfxr "Explosion" |
| Rewind | Glitch / reverse sweep | ChipTone "Zap" with falling pitch |
| Slow-mo | Deep stretch / whoosh | Bfxr slow sweep, low pitch |
| Damage (crack, plug, tear) | Crack, squelch | ChipTone "Hurt" + "Blip" |
| Clotting | Soft bubbling / dots | jsfxr "Blip" at low volume |
| Cleanup | Gentle movement | Bfxr soft sweep |
| Rebuilding | Rising chime | ChipTone "1UP" / "Coin" |
| Payoff (scar) | Soft pop | jsfxr "Blip" |

## The 3-tool SFX pipeline — Openverse → Earshot → Real SFX

> These three tools work as a pipeline, from a viral creator reel
> (artem.novitckii, Dec 2026): **Openverse finds the sounds, Earshot
> checks which one fits, and Real SFX puts it on the exact frame.** All
> three are free and open source. Exact names, exactly as in the reel.

| # | Tool | Repo | What it does | Cost |
|---|---|---|---|---|
| 1 | **Openverse** | [WordPress / openverse](https://github.com/WordPress/openverse) (1,505★) | WordPress's search engine for openly licensed media. Indexes **5M+ audio files** (Wikimedia Commons, Jamendo, Freesound). **Free public API, no key needed:** `https://api.openverse.org/v1/audio/?q=SEARCH_WORDS&license=cc0` (anonymous: 20 requests a minute, 200 a day). Claude searches and downloads the files on its own. **Always use `license=cc0`** — CC0 needs no attribution; other licenses do. | **Free** |
| 2 | **Earshot** | [Leonxlnx / earshot](https://github.com/Leonxlnx/earshot) (8,376★, MIT) | "Sound effects for coding agents: ask in plain words and earshot renders the sound in code. CPU-only, no audio files." Two jobs: **`listen`** — runs two listening models on your laptop and scores each downloaded sound against a plain description like "a short airy swipe whoosh", because Claude can't hear; **`forge` / `sfx` / `kit`** — renders a sound in code (252-sound bank) or a whole sound kit at once when nothing fits. Install: `npx skills add Leonxlnx/earshot` + MCP `earshot[listen,mcp] @ git+https://github.com/Leonxlnx/earshot`, or git clone + Python .venv + `pip install -e .`. Needs Python 3.10+ and ffmpeg / ffprobe. | **Free** |
| 3 | **Real SFX** | [Clipwing / skills](https://github.com/Clipwing/skills) (452★) — folder `skills/real-sfx` | A free Claude Code skill. Finds the moments in your video that need a sound, puts each one on the **exact frame**, keeps your voice and music, and lowers the effects while you're talking. Ships with **78 CC0 UI sounds**; bring your own library for the rest. Scripts MIT, bundled UI sounds CC0. Install: `git clone https://github.com/Clipwing/skills.git clipwing-skills`, then copy `skills/real-sfx` into `~/.claude/skills/real-sfx` and restart Claude Code. | **Free** |

**How the pipeline runs for one video:**

1. **Openverse finds** — Claude searches the API for each beat's sound
   (`q=whoosh&license=cc0`, `q=impact&license=cc0`…) and downloads the
   CC0 files into `sfx/`.
2. **Earshot checks the fit** — `listen` scores every downloaded file
   against the beat's plain description and keeps only the best fit. If
   nothing fits, `forge` renders the sound in code.
3. **Real SFX puts it on the frame** — it reads the timeline, places
   each picked sound on its exact frame, and hands back a new MP4 + a
   separate SFX WAV + a report of which sound went where.

**Two things to know for OUR format:**

- **Our video has no voice** — so Real SFX's "duck while you're
  talking" does not apply. Its job here is frame-exact placement only;
  the ducking rule stays "music ducks under SFX", done in Audacity.
- **Do not confuse the names:** the earshot repo also has a skill called
  **real-sound** (same job, from Leonxlnx/earshot). The reel says
  **Real SFX** (Clipwing/skills) — use that one.

## Ready-made SFX + music libraries (free, no subscription)

| Library | Where | What it is | License |
|---|---|---|---|
| **Freesound** | [freesound.org](https://freesound.org) | 500,000+ sound samples from a worldwide community. Search "squelch", "blood", "impact", "glitch", "heartbeat". | CC licenses — **check each sound's license** (some need attribution). |
| **Pixabay** | [pixabay.com / sound-effects](https://pixabay.com/sound-effects/) + [pixabay.com / music](https://pixabay.com/music/) | Free sound effects and music, no account needed. | Free, **no attribution required**. |
| **Mixkit** | [mixkit.co](https://mixkit.co/free-sound-effects/) | Free sound effects and music, curated. | Free license, no attribution. |

**Rule:** generated sounds (ChipTone / jsfxr / Bfxr) are yours outright
and always fit the 8-bit sound. Use libraries only when you cannot
generate the sound — and check the license on every downloaded file.

## Mix it — free audio editor

| Tool | Where | What it does | Cost |
|---|---|---|---|
| **Audacity** | [audacityteam.org](https://www.audacityteam.org) | Free, open-source audio editor. Mix the chiptune track + SFX, duck the music behind SFX, cut to the exact beat timings, export the final bed. | **Free** |

**Mixing checklist:** music bed under SFX at all times (duck it when an
SFX plays) · loudest at the hook and the slow-mo · no silent gaps · no
voice anywhere · final bed matches the video length (25–40s) exactly.

## Paid audio — DO NOT USE

- **jsfxr Pro ($3/month)** — adds MP3/OGG export and cloud saves. The
  free WAV export is enough. Do not buy it.
- **Suno, Splice, Epidemic Sound, Artlist** — subscriptions. Do not use
  them. BeepBox + ChipTone + Audacity cover the whole format for $0.
