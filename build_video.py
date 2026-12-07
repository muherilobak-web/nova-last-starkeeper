#!/usr/bin/env python3
"""Build the NOVA - The Last Starkeeper pilot video (60 s, 1080x1920).

Written from scratch for the Astral Age Sprint bounty. It takes the eight
keyframe paintings shot-1.png .. shot-8.png (each one a world Nova walks
through), animates each with a slow camera move and a breathing lantern
glow, crossfades between the worlds, and synthesises a 60-second
synth-pad soundtrack with numpy. The result is video.mp4 plus audio.wav.

Requires: ffmpeg/ffprobe on PATH, numpy. Run from the repo root:
    python3 build_video.py
"""

import math
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
WIDTH, HEIGHT = 1080, 1920
SHOT_LEN = 8.0          # seconds per shot clip (0.5 s overlaps the next)
XFADE = 0.5             # crossfade seconds between shots
N_SHOTS = 8
DURATION = 60.0
SR = 44100              # audio sample rate

SHOTS = [os.path.join(HERE, "shot-%d.png" % (i + 1)) for i in range(N_SHOTS)]


# ---------------------------------------------------------------- audio ----
# Four arcs matching the picture: dark drone (0-15 s), opening shimmer
# (15-30 s), fullest climb (30-45 s), bright gate and soft release
# (45-60 s). Chords in A minor colour: Am - F - C - G, one per 7.5 s shot,
# with a low root drone, a detuned pad, a slow arpeggio and a high bell
# shimmer. Everything is summed sines with smooth raised-cosine envelopes;
# no samples, nothing borrowed.

def _tone(freq, t, attack=0.4, release=0.6, dur=None):
    """A sine with a smooth fade in and out over the given time base."""
    env = np.ones_like(t)
    n = len(t)
    a = max(1, int(attack * SR))
    env[:a] = 0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a)
    if dur is not None:
        r = max(1, int(release * SR))
        env[-r:] = 0.5 + 0.5 * np.cos(np.pi * np.arange(r) / r)
    return np.sin(2.0 * np.pi * freq * t) * env


def synth_soundtrack(path):
    total = int(DURATION * SR)
    t_all = np.arange(total, dtype=np.float64) / SR
    mix = np.zeros(total, dtype=np.float64)

    # Chord roots per shot (Hz): A2 F2 C3 G2, then A2 F2 C3 E3 for the lift.
    roots = [110.0, 87.31, 130.81, 98.0, 110.0, 87.31, 130.81, 164.81]
    # Chord tones above each root (ratios of a minor/major triad + colour).
    tones = [1.0, 1.189, 1.498, 2.0, 2.378, 2.996]

    for shot in range(N_SHOTS):
        start = int(shot * 7.5 * SR)
        end = min(total, int((shot + 1) * 7.5 * SR) + int(0.6 * SR))
        n = end - start
        if n <= 0:
            continue
        t = np.arange(n, dtype=np.float64) / SR
        root = roots[shot]
        # Arc loudness: quiet dark start, fullest at shots 5-6, soft release.
        arc = [0.55, 0.62, 0.75, 0.85, 1.0, 1.0, 0.9, 0.7][shot]
        seg = np.zeros(n, dtype=np.float64)

        # Low drone: root and its fifth, very slow swell.
        for f, g in ((root / 2, 0.30), (root * 0.75, 0.16)):
            seg += g * _tone(f, t, attack=2.0, release=1.5, dur=n / SR)
        # Pad: chord tones, slightly detuned pairs for a warm chorus.
        for ratio in tones:
            for det in (0.998, 1.002):
                seg += 0.055 * _tone(root * ratio * det, t,
                                     attack=1.5, release=1.2, dur=n / SR)
        # Arpeggio: one plucked note per half second, cycling the triad,
        # brighter as the journey opens up.
        arp_notes = [1.0, 1.189, 1.498, 2.0, 2.378, 2.996, 2.0, 1.498]
        step = int(0.5 * SR)
        for k, ratio in enumerate(arp_notes):
            s0 = k * step
            if s0 >= n:
                break
            ln = min(step, n - s0)
            tt = np.arange(ln, dtype=np.float64) / SR
            decay = np.exp(-tt * 2.2)
            freq = root * 2.0 * ratio
            note = np.sin(2.0 * np.pi * freq * tt) * decay
            note += 0.4 * np.sin(2.0 * np.pi * freq * 2.0 * tt) * decay
            seg[s0:s0 + ln] += 0.10 * note * (0.6 + 0.4 * shot / 7.0)
        # High bell shimmer on the gate and release shots.
        if shot >= 6:
            for ratio in (4.0, 4.76, 6.0):
                seg += 0.03 * _tone(root * ratio, t,
                                    attack=2.5, release=2.0, dur=n / SR)
        # Crossfade the segment edges into its neighbours.
        fade = int(0.6 * SR)
        seg[:fade] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(fade) / fade)
        seg[-fade:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(fade) / fade)
        mix[start:end] += arc * seg

    # Gentle stereo: a slow wandering delay gives width without phasing.
    delay = int(0.012 * SR)
    left = mix.copy()
    right = np.zeros_like(mix)
    right[delay:] = mix[:-delay] * 0.92
    right[:delay] = mix[:delay] * 0.5
    stereo = np.stack([left, right], axis=1)

    # Normalise to -3 dBFS peak and write 16-bit PCM WAV.
    peak = np.max(np.abs(stereo))
    stereo = stereo / peak * 0.70
    pcm = (stereo * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print("wrote %s (%.1f s)" % (path, DURATION))


# ---------------------------------------------------------------- video ----
def run(cmd):
    print(" ".join(cmd))
    subprocess.run(cmd, check=True)


def build_video():
    frames = int(SHOT_LEN * FPS)
    tmpdir = os.path.join(HERE, ".build")
    os.makedirs(tmpdir, exist_ok=True)

    # One clip per shot: slow camera move (zoom in on odd shots, out on
    # even ones, with a tiny sideways drift) plus a breathing lantern glow
    # (a slow brightness pulse) and a whisper of film grain.
    clips = []
    for i, shot in enumerate(SHOTS):
        clip = os.path.join(tmpdir, "clip-%d.mp4" % i)
        clips.append(clip)
        if i % 2 == 0:
            zoom = "1+0.05*on/%d" % (frames - 1)          # dolly in
        else:
            zoom = "1.05-0.05*on/%d" % (frames - 1)        # dolly out
        drift = "12*sin(2*PI*on/%d)" % (frames * 2)
        vf = (
            "scale=1080:1920,"
            "zoompan=z='%s':x='(iw-iw/zoom)/2+%s':y='(ih-ih/zoom)/2':"
            "d=%d:s=1080x1920:fps=%d,"
            "eq=brightness='0.018*sin(2*PI*t/3.75)',"
            "noise=alls=5:allf=t,format=yuv420p"
            % (zoom, drift, frames, FPS)
        )
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", shot,
             "-vf", vf, "-frames:v", str(frames),
             "-c:v", "libx264", "-preset", "medium", "-crf", "18",
             "-r", str(FPS), clip])

    # Crossfade the eight clips into one 60-second timeline.
    inputs = []
    for c in clips:
        inputs += ["-i", c]
    parts = []
    cur = "[0:v]"
    offset = 0.0
    for i in range(1, N_SHOTS):
        offset += SHOT_LEN - XFADE
        parts.append("%s[%d:v]xfade=transition=fade:duration=%.1f:offset=%.3f[v%d]"
                     % (cur, i, XFADE, offset, i))
        cur = "[v%d]" % i
    filt = ";".join(parts) + ";%sformat=yuv420p[vout]" % cur

    out = os.path.join(HERE, "video.mp4")
    audio = os.path.join(HERE, "audio.wav")
    run(["ffmpeg", "-v", "error", "-y"] + inputs +
        ["-i", audio, "-filter_complex", filt,
         "-map", "[vout]", "-map", "%d:a" % N_SHOTS,
         "-t", "%.1f" % DURATION,
         "-c:v", "libx264", "-preset", "medium", "-crf", "21",
         "-maxrate", "3000k", "-bufsize", "6000k",
         "-c:a", "aac", "-b:a", "160k",
         "-movflags", "+faststart", out])
    print("wrote %s" % out)


def main():
    for shot in SHOTS:
        if not os.path.exists(shot):
            sys.exit("missing keyframe painting: %s" % shot)
    synth_soundtrack(os.path.join(HERE, "audio.wav"))
    build_video()


if __name__ == "__main__":
    main()
