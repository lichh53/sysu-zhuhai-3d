"""Original 16-bar miniature for struck strings, bowed pads, bass and waves."""

import wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt, oaconvolve

root = Path(__file__).resolve().parents[1]
out = root / ".work"
out.mkdir(exist_ok=True)
fs = 48000
rng = np.random.default_rng(3241)
beat = 60 / 96
tau = 2 * np.pi


def tone(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def filt(x, b, typ="lowpass"):
    return sosfilt(butter(2, b, btype=typ, fs=fs, output="sos"), x)


def stereo(signal, pan):
    return signal[:, None] * np.sqrt([0.5 - pan * 0.5, 0.5 + pan * 0.5])


def mix(at, x, pan):
    n = int(fs * at)
    take = min(len(track) - n, len(x))
    if take > 0:
        track[n : n + take] += stereo(x[:take], pan)


def piano(at, note, vol, dur, pan=0.0):
    """Paired detuned strings, longer decay in the bass and a short felt transient."""
    t = np.arange(int(fs * (dur + 0.9))) / fs
    hz = tone(note)
    a = tau * hz * t
    wave0 = 0
    for k, amp in enumerate([1, 0.39, 0.21, 0.061, 0.067, 0.021, 0.009], 1):
        f = a * k * (1 + 0.000105 * k * k)
        wave0 += (
            amp
            * (np.sin(f) + 0.59 * np.sin(f * 1.0009))
            * np.exp(-t * (0.56 + k * 0.29) * ((hz / 350) ** 0.36))
        )
    env = (1 - np.exp(-t * 255)) * np.exp(-7 * np.maximum(0, t - dur))
    wave0 += filt(rng.normal(size=len(t)), 2400) * np.exp(-t * 41) * 0.078
    mix(at, wave0 * env * vol, pan)


def pad(at, chord, vol, duration):
    t = np.arange(int(fs * duration)) / fs
    env = np.sin(np.pi * t / duration) ** 1.14
    for j, m in enumerate(chord):
        for side in [-1, 1]:
            angle = tau * tone(m) * t * (1 + rng.uniform(0.0004, 0.0025) * side)
            ph = angle + np.sin(t * 29 + 0.3 * j) * 0.085 + np.sin(2.4 * t + side * j) * 0.32
            w = np.sin(ph) + 0.29 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph) + 0.039 * np.sin(4 * ph)
            mix(at, w * env * vol * (0.92 + 0.08 * np.sin(t * 2 + j)), side * 0.63)


def shore(seconds):
    t = np.arange(len(track)) / fs
    # Slightly different breakers and surf in the two channels.
    for sign in [-1, 1]:
        surf = filt(rng.normal(size=len(t)), [480, 3200], "bandpass")
        deep = filt(rng.normal(size=len(t)), [65, 410], "bandpass")
        amp = 0.004 + 0.029 * np.exp(-t * 0.46) + 0.014 * np.exp(-(((t - seconds + 1) / 2.2) ** 2))
        amp *= 0.71 + 0.29 * np.sin(t * 1.71 + sign * 0.9)
        mix(0, (surf + deep * 3.4) * amp, sign * 0.78)


def pulse(at, vol):
    t = np.arange(24000) / fs
    mix(at, vol * np.sin(tau * (56 * t + 1.1 * (1 - np.exp(-t * 35)))) * np.exp(-t * 10.5), 0)


def mixdown(seconds, name):
    n = round(fs * seconds)
    t = np.arange(n) / fs
    for k in range(2):
        r = np.arange(fs * 2) / fs
        ir = filt(rng.normal(size=len(r)), 5400) * np.exp(-r * 3.3)
        ir[:1550] = 0
        ir = ir / np.linalg.norm(ir)
        x = track[:, k]
        track[:, k] += 0.18 * oaconvolve(x, ir)[: len(x)]
    shore(seconds)
    y = track[:n]
    y *= np.clip(np.minimum(t / 0.25, (seconds - t) / 1.64), 0, 1)[:, None]
    y = np.tanh(0.122 * y / np.sqrt((y**2).mean()))
    y *= 0.88 / max(0.88, float(np.abs(y).max()))
    with wave.open(str(out / name), "wb") as f:
        f.setparams((2, 2, fs, 0, "NONE", ""))
        f.writeframes(np.array(y * 32760, dtype="<i2").tobytes())


# One bar per chord. Each pair of bars belongs to one camera shot.
chords = [
    [38, 50, 57, 61, 66, 69],
    [33, 49, 52, 59, 64, 69],
    [35, 47, 54, 57, 62, 66],
    [31, 47, 50, 54, 57, 62],
    [38, 50, 57, 61, 66, 69],
    [37, 49, 52, 57, 64, 69],
    [35, 47, 54, 57, 62, 66],
    [31, 47, 50, 54, 59, 62],
    [40, 52, 55, 59, 62, 66],
    [33, 45, 52, 57, 59, 64],
    [30, 45, 49, 54, 57, 64],
    [35, 47, 54, 57, 62, 66],
    [31, 47, 50, 54, 57, 62],
    [33, 45, 52, 55, 61, 64],
    [38, 45, 50, 54, 57, 64],
    [38, 50, 57, 61, 64, 66],
]
melody = [
    [(0, 69), (1.5, 73), (2, 74)],
    [(0, 76), (2, 73), (3, 69)],
    [(0, 71), (1, 74), (2.5, 78)],
    [(0, 76), (1, 74), (2, 71)],
    [(0, 69), (1, 73), (1.5, 74), (3, 78)],
    [(0, 81), (2.5, 76)],
    [(0, 78), (1, 74), (2.5, 71)],
    [(0, 69), (2, 67), (3, 66)],
    [(0, 64), (1.5, 67), (2, 71), (3, 74)],
    [(0, 76), (1, 74), (2.5, 73)],
    [(0, 69), (1.5, 73), (2, 76), (3, 81)],
    [(0, 78), (2.5, 74)],
    [(0, 79), (1, 78), (2, 74), (3, 71)],
    [(0, 76), (2, 73), (3, 69)],
    [(0, 74), (1.5, 78), (2, 81)],
    [(0, 74)],
]
for brief in [False, True]:
    seq = [0, 3, 13, 15] if brief else range(16)
    seconds = 2.5 * len(seq)
    track = np.zeros((int(fs * (seconds + 2)), 2), dtype="f")
    for bar, j in enumerate(seq):
        at = bar * 4 * beat
        c = chords[j]
        pad(max(0, at - 0.52), c[1:5], 0.026 if j < 8 else 0.035, 4.25)
        piano(at, c[0], 0.106, 2.2, -0.07)
        for k, idx in enumerate([1, 2, 4, 3, 5, 2, 4, 3]):
            if j == 15 and k > 2:
                break
            if (j < 2 or j in [6, 7, 14]) and k % 2:
                continue
            piano(
                at + k * beat / 2 + rng.uniform(0.004, 0.029),
                c[idx],
                rng.uniform(0.037, 0.063),
                1.38,
                -0.27 + idx * 0.035,
            )
        for q, m in melody[j]:
            piano(at + q * beat + 0.027, m, 0.122 if q == 0 else 0.095, 1.6, 0.15)
        if j in [2, 4, 8, 10, 12, 14]:
            piano(at + 0.033, melody[j][0][1] + 12, 0.027, 2.5, 0.38)
        if j in (4, 5, 8, 9, 10, 11, 12, 13):
            for q in [0, 2.5]:
                pulse(at + q * beat, 0.09)
    mixdown(seconds, "short.wav" if brief else "score.wav")
