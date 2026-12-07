# NOVA — The Last Starkeeper

[![Astral Age Sprint: One Minute of Star Magic](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/muherilobak-web/nova-last-starkeeper/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/muherilobak-web/nova-last-starkeeper/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

Pilot for an 80s New Age space magic fantasy series: in sixty seconds, Nova —
the Last Starkeeper — carries the last star in a teardrop glass lantern
across eight small worlds (a fading star map, a crystal field, a mirror sea,
a sleeping chrome city, a temple of sigils, the Sky Gate) and releases it
back into the sky as a new constellation.

- **Video:** `video.mp4` — vertical 1080×1920, 60 seconds, H.264 + AAC.
  Every frame, every character and every note is original: the eight
  keyframe paintings were generated for this entry, animated with slow
  camera moves, crossfades and a breathing lantern glow, and the
  soundtrack is a synth pad synthesised from scratch with numpy.
- **Stills sheet:** `keyframes.jpg` — the 8 stills the judge sees, made
  from `video.mp4` with the exact commands from the competition kit.
- **Program:** `build_video.py` makes the video (keyframes → animated
  shots → 60 s MP4 with synthesised audio). `main.py` (stdlib only)
  hands in the sheet.

## How it was made

1. Eight original keyframe paintings, one per world, with Nova kept
   identical in every shot: deep-violet robe fading to neon magenta,
   hood, two pale-gold eyes, teardrop glass lantern, turquoise sash.
2. `build_video.py` animates each painting for 7.5 seconds (slow dolly,
   drifting pan, pulsing lantern light, film grain), crossfades between
   worlds, and mixes a 60-second synth-pad score (drone, detuned pads,
   arpeggio, bell shimmer) written in numpy.
3. `keyframes.jpg` is sampled from the finished video at the kit's
   eight mid-shot times, so every still is a frame of a shot that
   really plays.

## Files

| File | What it is |
| --- | --- |
| `video.mp4` | The 60 s vertical pilot (H.264 + AAC) |
| `keyframes.jpg` | 8-still sheet (1004×886) the judge sees |
| `main.py` | Stdlib-only entry program (copies the sheet to `$MAKEFUN_OUTPUT_DIR/entry.png`) |
| `build_video.py` | The program that made the video |
| `shot-1.png` … `shot-8.png` | The eight original keyframe paintings |
| `audio.wav` | The synthesised 60 s soundtrack (intermediate) |

## License

MIT — see `LICENSE`.
