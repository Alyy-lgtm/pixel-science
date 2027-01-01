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
