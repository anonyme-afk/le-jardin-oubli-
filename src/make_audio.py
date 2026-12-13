# -*- coding: utf-8 -*-
"""
Musique originale + bruitages, entièrement synthétisés localement (numpy),
puis bande-son complète mixée en 48 kHz stéréo.

Aucun fichier externe, aucune licence tierce : tout est généré par ce script.
Sorties :
  audio/musique/musique.wav
  audio/bruitages/<effet>_<n>.wav
  audio/soundtrack.wav   (bande-son complète : voix + musique + bruitages)
  audio/soundtrack.mp3
  audio/mix_manifest.json
"""
import json
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES, MUSIC, SFX, TOTAL_DURATION  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(ROOT, "audio")
SR = 48000
N = int(TOTAL_DURATION * SR)
rng = np.random.default_rng(1234)

NOTE = {}
_names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
_ENHARMONIC = {"Bb": "A#", "Eb": "D#", "Ab": "G#", "Db": "C#", "Gb": "F#"}
for octave in range(0, 8):
    for i, n in enumerate(_names):
        NOTE["%s%d" % (n, octave)] = 440.0 * 2 ** ((octave - 4) + (i - 9) / 12.0)
for octave in range(0, 8):
    for flat, sharp in _ENHARMONIC.items():
        NOTE["%s%d" % (flat, octave)] = NOTE["%s%d" % (sharp, octave)]


# --------------------------------------------------------------------------
# synthèse de base
# --------------------------------------------------------------------------
def t_arr(dur):
    return np.arange(int(dur * SR)) / SR


def env_adsr(n, a=0.01, d=0.1, s=0.7, r=0.2, sustain_len=None):
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    s_n = n - a_n - d_n - r_n if sustain_len is None else int(sustain_len * SR)
    s_n = max(0, min(s_n, n - a_n - d_n - r_n))
    e = np.zeros(n)
    idx = 0
    if a_n:
        e[idx:idx + a_n] = np.linspace(0, 1, a_n, endpoint=False); idx += a_n
    if d_n:
        e[idx:idx + d_n] = np.linspace(1, s, d_n, endpoint=False); idx += d_n
    if s_n:
        e[idx:idx + s_n] = s; idx += s_n
    if r_n and idx < n:
        e[idx:] = np.linspace(s, 0, n - idx)
    return e


def piano(freq, dur, vel=0.5):
    """Piano : harmoniques légèrement inharmoniques + attaque percussive."""
    t = t_arr(dur)
    out = np.zeros_like(t)
    for k in range(1, 9):
        f = freq * k * (1 + 0.0004 * k * k)
        if f > SR / 2:
            break
        amp = (1.0 / k ** 1.6) * np.exp(-t * (1.6 + 0.9 * k))
        out += amp * np.sin(2 * np.pi * f * t + rng.uniform(0, 0.2))
    out *= np.exp(-t * 1.6) * (1 - np.exp(-t * 400))
    return out * vel * 0.5


def strings(freq, dur, vel=0.4):
    """Cordes : 3 voix légèrement désaccordées, vibrato lent, attaque douce."""
    t = t_arr(dur)
    out = np.zeros_like(t)
    for det in (-0.006, 0.0, 0.006):
        vib = 1 + 0.0035 * np.sin(2 * np.pi * 5.2 * t + rng.uniform(0, 6))
        ph = 2 * np.pi * freq * (1 + det) * np.cumsum(vib) / SR
        out += np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    out /= 3.0
    return out * env_adsr(len(t), a=0.35, d=0.2, s=0.75, r=min(0.6, dur / 4)) * vel * 0.35


def flute(freq, dur, vel=0.35):
    t = t_arr(dur)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t)
    ph = 2 * np.pi * freq * np.cumsum(vib) / SR
    out = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph)
    breath = rng.normal(0, 0.05, len(t)) * np.exp(-t * 3)
    return (out + breath) * env_adsr(len(t), a=0.12, d=0.1, s=0.8, r=min(0.35, dur / 3)) * vel * 0.3


def bell(freq, dur, vel=0.3):
    t = t_arr(dur)
    out = np.zeros_like(t)
    for k, (r, a) in enumerate([(1, 1), (2.76, 0.5), (5.4, 0.25), (8.9, 0.12)], 1):
        out += a * np.sin(2 * np.pi * freq * r * t) * np.exp(-t * (2 + k))
    return out * vel * 0.3


def pad_swell(freq, dur, vel=0.3):
    t = t_arr(dur)
    out = np.zeros_like(t)
    for h in (1, 2, 3, 4, 5):
        out += np.sin(2 * np.pi * freq * h * t + rng.uniform(0, 6)) / h ** 1.3
    e = np.minimum(1, t / (dur * 0.35)) * np.minimum(1, (dur - t) / (dur * 0.3))
    return out * e * vel * 0.25


# --------------------------------------------------------------------------
# bruitages
# --------------------------------------------------------------------------
def lp_fast(x, cutoff):
    """Passe-bas un pôle, calculé par convolution FFT (réponse impulsionnelle
    exponentielle tronquée quand elle devient négligeable)."""
    a = np.exp(-2 * np.pi * cutoff / SR)
    L = min(len(x), int(np.log(1e-6) / np.log(a)) + 1)
    h = (1 - a) * a ** np.arange(L)
    n = len(x) + L - 1
    nfft = 1 << (n - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(h, nfft), nfft)
    return y[:len(x)]


def bp(x, lo, hi):
    return lp_fast(x, hi) - lp_fast(x, lo)


def noise(dur):
    return rng.normal(0, 1, int(dur * SR))


def chorus_birds(dur, gain=1.0):
    """Oiseaux : chirps FM courts, en groupes, sur fond de feuillage."""
    n = int(dur * SR)
    out = np.zeros(n)
    pos = 0.0
    while pos < dur - 0.2:
        f0 = rng.uniform(2200, 4200)
        sweep = rng.uniform(-1500, 2200)
        L = rng.uniform(0.05, 0.16)
        t = t_arr(L)
        f = f0 + sweep * (t / L)
        chirp = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(len(t))
        i0 = int(pos * SR)
        out[i0:i0 + len(chirp)] += chirp[:max(0, min(len(chirp), n - i0))] * rng.uniform(0.15, 0.4)
        pos += L + rng.uniform(0.03, 0.28)
        if rng.random() < 0.15:
            pos += rng.uniform(0.3, 0.9)
    leaves = bp(noise(dur), 1800, 7000) * 0.05
    out = out + leaves
    return out * gain * 0.35


def wind(dur, gain=1.0, base=380):
    n = int(dur * SR)
    t = np.arange(n) / SR
    w = bp(noise(dur), base * 0.4, base * 2.2)
    mod = 0.55 + 0.45 * np.sin(2 * np.pi * 0.09 * t + 1.3) * np.sin(2 * np.pi * 0.037 * t)
    e = np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 2.0)
    return w * mod * e * gain * 0.32


def winter_wind(dur):
    return wind(dur, 1.1, base=520) + 0.5 * wind(dur, 0.7, base=260)


def kids_laugh(dur):
    """Rires d'enfants : petites vocalisations aiguës en salves."""
    n = int(dur * SR)
    out = np.zeros(n)
    pos = 0.0
    while pos < dur - 0.35:
        L = rng.uniform(0.07, 0.13)
        f0 = rng.uniform(420, 620)
        t = t_arr(L)
        f = f0 * (1 + 0.18 * np.sin(np.pi * t / L))
        v = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(f) / SR)
        v *= np.hanning(len(t))
        i0 = int(pos * SR)
        out[i0:i0 + len(v)] += v[:max(0, min(len(v), n - i0))] * 0.22
        pos += L + rng.uniform(0.04, 0.12)
        if rng.random() < 0.25:
            pos += rng.uniform(0.15, 0.45)
    return out


def footsteps(dur, heaviness=1.0):
    n = int(dur * SR)
    out = np.zeros(n)
    pos = 0.3
    while pos < dur - 0.3:
        L = 0.16 * heaviness
        t = t_arr(L)
        thud = np.sin(2 * np.pi * (70 / heaviness) * t) * np.exp(-t * 22)
        grit = bp(noise(L), 400, 2400) * np.exp(-t * 30) * 0.5
        i0 = int(pos * SR)
        s = (thud + grit)[:max(0, min(len(thud), n - i0))]
        out[i0:i0 + len(s)] += s * 0.5
        pos += rng.uniform(0.42, 0.52) * heaviness
    return out


def stones(dur):
    n = int(dur * SR)
    out = np.zeros(n)
    pos = 0.0
    while pos < dur - 0.4:
        L = rng.uniform(0.18, 0.35)
        t = t_arr(L)
        hit = np.sin(2 * np.pi * rng.uniform(90, 180) * t) * np.exp(-t * 12)
        crunch = bp(noise(L), 250, 3200) * np.exp(-t * 9)
        i0 = int(pos * SR)
        s = (hit * 0.5 + crunch * 0.5)[:max(0, min(len(hit), n - i0))]
        out[i0:i0 + len(s)] += s * rng.uniform(0.25, 0.6)
        pos += rng.uniform(0.25, 0.7)
    return out


def hammer(dur):
    n = int(dur * SR)
    out = np.zeros(n)
    pos = 0.4
    while pos < dur - 0.3:
        L = 0.3
        t = t_arr(L)
        hit = np.sin(2 * np.pi * 320 * t) * np.exp(-t * 20) + np.sin(2 * np.pi * 1240 * t) * np.exp(-t * 26) * 0.4
        i0 = int(pos * SR)
        out[i0:i0 + len(hit)] += hit * 0.6
        pos += rng.uniform(0.75, 1.05)
    return out


def creak(dur, gain=1.0, base=180):
    t = t_arr(dur)
    f = base + 40 * np.sin(2 * np.pi * 0.7 * t) + 18 * rng.normal(0, 1, len(t)).cumsum() / len(t)
    s = np.sin(2 * np.pi * np.cumsum(np.abs(f)) / SR)
    s *= np.sin(np.pi * t / dur) ** 1.5
    grit = bp(noise(dur), 600, 3000) * 0.15 * np.sin(np.pi * t / dur)
    return (s * 0.35 + grit) * gain


def gate_close(dur):
    t = t_arr(dur)
    clang = (np.sin(2 * np.pi * 180 * t) + 0.6 * np.sin(2 * np.pi * 330 * t) + 0.3 * np.sin(2 * np.pi * 720 * t))
    clang *= np.exp(-t * 6)
    thud = np.sin(2 * np.pi * 60 * t) * np.exp(-t * 14)
    return (clang * 0.35 + thud * 0.7) * np.minimum(1, t / 0.01)


def window_snap(dur):
    t = t_arr(dur)
    return (bp(noise(dur), 300, 4000) * np.exp(-t * 12) * 0.7 +
            np.sin(2 * np.pi * 140 * t) * np.exp(-t * 18) * 0.5)


def fireplace(dur):
    n = int(dur * SR)
    out = bp(noise(dur), 120, 1400) * 0.12
    for _ in range(int(dur * 12)):
        pos = rng.uniform(0, dur - 0.05)
        L = 0.03
        t = t_arr(L)
        crack = bp(noise(L), 900, 5000) * np.exp(-t * 120)
        i0 = int(pos * SR)
        out[i0:i0 + len(crack)] += crack * rng.uniform(0.2, 0.6)
    e = np.minimum(1, t_arr(dur) / 1.0) * np.minimum(1, (dur - t_arr(dur)) / 1.5)
    return out * e


def snow_soft(dur):
    t = t_arr(dur)
    s = bp(noise(dur), 3000, 9000) * 0.08
    return s * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * t)) * np.minimum(1, (dur - t) / 1.5)


def sobbing(dur):
    n = int(dur * SR)
    out = np.zeros(n)
    pos = 0.2
    while pos < dur - 0.6:
        L = rng.uniform(0.35, 0.55)
        t = t_arr(L)
        f = rng.uniform(260, 330) * (1 - 0.12 * t / L)
        v = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
        v *= np.hanning(len(t))
        i0 = int(pos * SR)
        out[i0:i0 + len(v)] += v[:max(0, min(len(v), n - i0))] * 0.25
        pos += L + rng.uniform(0.25, 0.5)
    return out


def heartbeat(dur):
    n = int(dur * SR)
    out = np.zeros(n)
    pos = 0.2
    while pos < dur - 0.5:
        for off, g in ((0.0, 0.8), (0.28, 0.5)):
            L = 0.18
            t = t_arr(L)
            beat = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 18)
            i0 = int((pos + off) * SR)
            out[i0:i0 + len(beat)] += beat * g
        pos += 0.92
    return out


def stairs(dur):
    n = int(dur * SR)
    out = np.zeros(n)
    pos = 0.2
    while pos < dur - 0.3:
        L = 0.22
        t = t_arr(L)
        step = np.sin(2 * np.pi * 110 * t) * np.exp(-t * 16) + bp(noise(L), 300, 1800) * np.exp(-t * 20) * 0.4
        i0 = int(pos * SR)
        out[i0:i0 + len(step)] += step * 0.45
        pos += 0.62
    return out


def door_creak(dur):
    out = creak(dur, 1.2, base=140)
    thud = gate_close(min(0.6, dur))
    out[:len(thud)] += thud * 0.3
    return out


def magic(dur, base=880, gain=1.0):
    """Étincelles : arpège de cloches cristallines qui montent."""
    n = int(dur * SR)
    out = np.zeros(n)
    pos = 0.0
    scale = [0, 4, 7, 11, 12, 16, 19, 23]
    k = 0
    while pos < dur - 0.8:
        f = base * 2 ** (scale[k % len(scale)] / 12.0) * (1 if k < len(scale) else 2)
        b = bell(f, 1.4, vel=0.30)
        i0 = int(pos * SR)
        out[i0:i0 + len(b)] += b[:max(0, min(len(b), n - i0))]
        pos += rng.uniform(0.18, 0.34)
        k += 1
    return out * gain


def water(dur):
    t = t_arr(dur)
    w = bp(noise(dur), 500, 3500) * 0.1
    mod = 0.6 + 0.4 * np.sin(2 * np.pi * 1.7 * t) * np.sin(2 * np.pi * 0.31 * t + 2)
    return w * mod * np.minimum(1, (dur - t) / 1.0)


def leaves(dur):
    t = t_arr(dur)
    return bp(noise(dur), 1500, 6500) * 0.09 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.6 * t + 1)) * np.minimum(1, (dur - t) / 1.0)


def rabbits(dur):
    return butterflies(dur)


def butterflies(dur):
    n = int(dur * SR)
    out = np.zeros(n)
    for _ in range(int(dur * 2)):
        pos = rng.uniform(0, dur - 0.6)
        L = 0.35
        t = t_arr(L)
        flap = np.sin(2 * np.pi * 9 * t) * 0.5 + 0.5
        s = bp(noise(L), 700, 2600) * flap * np.exp(-t * 4) * 0.12
        i0 = int(pos * SR)
        out[i0:i0 + len(s)] += s
    return out


def seasons_swell(dur):
    t = t_arr(dur)
    return (wind(dur, 0.5) + 0.6 * wind(dur, 0.4, base=900)) * np.minimum(1, t / 3) * np.minimum(1, (dur - t) / 3)


def single_bird(dur):
    t = t_arr(dur)
    f = 2600 + 900 * np.sin(2 * np.pi * 2.2 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(len(t)) * 0.3


def branch_creak(dur):
    return creak(dur, 0.8, base=110)


def dig(dur):
    n = int(dur * SR)
    out = np.zeros(n)
    pos = 0.2
    while pos < dur - 0.3:
        L = 0.25
        t = t_arr(L)
        d = bp(noise(L), 150, 1600) * np.exp(-t * 10) + np.sin(2 * np.pi * 120 * t) * np.exp(-t * 14) * 0.4
        i0 = int(pos * SR)
        out[i0:i0 + len(d)] += d * 0.45
        pos += 0.55
    return out


def magic_grow(dur):
    return magic(dur, base=660, gain=0.8) + pad_swell(NOTE["A3"], dur, 0.2)


def snow_melt(dur):
    t = t_arr(dur)
    drip = np.zeros(len(t))
    pos = 0.0
    while pos < dur - 0.3:
        L = 0.09
        tt = t_arr(L)
        d = np.sin(2 * np.pi * (1600 - 900 * tt / L) * tt) * np.exp(-tt * 30) * 0.25
        i0 = int(pos * SR)
        drip[i0:i0 + len(d)] += d
        pos += rng.uniform(0.2, 0.5)
    return drip + bp(noise(dur), 2000, 6000) * 0.03


def kids_run(dur):
    n = int(dur * SR)
    out = np.zeros(n)
    pos = 0.0
    while pos < dur - 0.2:
        L = 0.12
        t = t_arr(L)
        s = bp(noise(L), 300, 2600) * np.exp(-t * 28) * 0.5
        i0 = int(pos * SR)
        out[i0:i0 + len(s)] += s
        pos += 0.17
    return out


def kids_stop(dur):
    return kids_run(min(dur, 1.0)) * np.linspace(1, 0, int(min(dur, 1.0) * SR))


def gate_soft(dur):
    return creak(dur, 0.6, base=160)


SFX_FUNCS = {
    "birds": lambda d: chorus_birds(d, 1.0),
    "bird_single": single_bird,
    "wind_soft": lambda d: wind(d, 0.8),
    "winter_wind": winter_wind,
    "kids_laugh": kids_laugh,
    "kids_run": kids_run,
    "kids_stop": kids_stop,
    "leaves": leaves,
    "gate_creak": lambda d: creak(d, 1.0, base=170),
    "gate_soft": gate_soft,
    "gate_close": gate_close,
    "footsteps": lambda d: footsteps(d, 1.6),
    "stones": stones,
    "stones_fall": stones,
    "hammer": hammer,
    "snow": snow_soft,
    "window": window_snap,
    "fireplace": fireplace,
    "sobbing": sobbing,
    "branch_creak": branch_creak,
    "heart": heartbeat,
    "stairs": stairs,
    "door": door_creak,
    "magic_bloom": lambda d: magic(d, 880, 1.0),
    "magic_grow": magic_grow,
    "butterflies": butterflies,
    "water": water,
    "seasons": seasons_swell,
    "snow_melt": snow_melt,
    "digging": dig,
}


# --------------------------------------------------------------------------
# musique : une couleur par séquence, composée procéduralement
# --------------------------------------------------------------------------
CHORDS = {
    # mood : (suite d'accords, instruments)
    "dawn":      [["F", "A", "C", "E"], ["G", "B", "D", "F"], ["A", "C", "E", "G"], ["C", "E", "G", "B"]],
    "tense":     [["D", "F", "A"], ["Bb", "D", "F"], ["G", "Bb", "D"], ["A", "C#", "E"]],
    "building":  [["D", "F", "A"], ["F", "A", "C"], ["G", "Bb", "D"], ["A", "C#", "E"]],
    "winter":    [["A", "C", "E"], ["F", "A", "C"], ["D", "F", "A"], ["E", "G#", "B"]],
    "hope":      [["C", "E", "G"], ["A", "C", "E"], ["F", "A", "C"], ["G", "B", "D"]],
    "emotional": [["E", "G", "B"], ["C", "E", "G"], ["A", "C", "E"], ["B", "D#", "F#"]],
    "joy":       [["C", "E", "G"], ["F", "A", "C"], ["G", "B", "D"], ["C", "E", "G"]],
    "years":     [["F", "A", "C"], ["C", "E", "G"], ["D", "F", "A"], ["Bb", "D", "F"]],
    "final":     [["C", "E", "G", "B"], ["A", "C", "E", "G"], ["F", "A", "C", "E"], ["G", "B", "D", "F"]],
    "ending":    [["C", "E", "G", "B"], ["F", "A", "C", "E"]],
}
INSTR = {
    "dawn":      ["piano", "flute"],
    "tense":     ["strings", "piano"],
    "building":  ["strings", "piano"],
    "winter":    ["strings", "bell"],
    "hope":      ["piano", "flute"],
    "emotional": ["strings", "piano"],
    "joy":       ["piano", "flute", "bell"],
    "years":     ["piano", "strings"],
    "final":     ["strings", "piano", "flute"],
    "ending":    ["piano", "bell"],
}
BASSNOTE = {"C": "C2", "D": "D2", "E": "E2", "F": "F2", "G": "G2", "A": "A2", "Bb": "Bb1", "B": "B1"}


def chord_freqs(ch):
    return [NOTE[n + "4"] for n in ch]


def compose_music():
    buf = np.zeros(N)
    manifest = []
    for start, end, mood, intensity in MUSIC:
        chords = CHORDS[mood]
        instrs = INSTR[mood]
        seg_len = end - start
        bar = max(2.0, seg_len / 4.0)
        pos = start
        k = 0
        while pos < end - 0.5:
            ch = chords[k % len(chords)]
            freqs = chord_freqs(ch)
            length = min(bar, end - pos)
            # nappe d'accords
            for f in freqs:
                if "strings" in instrs:
                    s = strings(f, length + 0.4, vel=0.30 * intensity)
                    i0 = int(pos * SR)
                    buf[i0:i0 + len(s)] += s[:max(0, min(len(s), N - i0))]
                else:
                    s = pad_swell(f, length + 0.2, vel=0.18 * intensity)
                    i0 = int(pos * SR)
                    buf[i0:i0 + len(s)] += s[:max(0, min(len(s), N - i0))]
            # basse
            bass = strings(NOTE[BASSNOTE.get(ch[0], "C2")], length + 0.3, vel=0.28 * intensity)
            i0 = int(pos * SR)
            buf[i0:i0 + len(bass)] += bass[:max(0, min(len(bass), N - i0))]
            # arpèges piano / flûte / cloche
            steps = 4
            for s_i in range(steps):
                f = freqs[s_i % len(freqs)] * (2 if s_i >= len(freqs) else 1)
                t0 = pos + s_i * (length / steps)
                if "piano" in instrs:
                    s = piano(f, 1.8, vel=0.42 * intensity)
                elif "flute" in instrs:
                    s = flute(f * 2, 1.2, vel=0.30 * intensity)
                else:
                    s = bell(f * 2, 1.6, vel=0.22 * intensity)
                i0 = int(t0 * SR)
                buf[i0:i0 + len(s)] += s[:max(0, min(len(s), N - i0))]
            # mélodie flûte sur les moods lumineux
            if "flute" in instrs and k % 2 == 1:
                mel = freqs[-1] * 2
                s = flute(mel, 1.6, vel=0.30 * intensity)
                i0 = int((pos + 0.3) * SR)
                buf[i0:i0 + len(s)] += s[:max(0, min(len(s), N - i0))]
            pos += length
            k += 1
        manifest.append({"start": start, "end": end, "mood": mood, "intensity": intensity})

    # fondu global et normalisation douce
    t = np.arange(N) / SR
    fade = np.minimum(1, t / 0.8) * np.minimum(1, (TOTAL_DURATION - t) / 3.0)
    buf *= fade
    peak = np.max(np.abs(buf)) or 1
    buf = buf / peak * 0.7
    os.makedirs(os.path.join(AUDIO, "musique"), exist_ok=True)
    write_wav(os.path.join(AUDIO, "musique", "musique.wav"), buf)
    return buf, manifest


# --------------------------------------------------------------------------
# I/O
# --------------------------------------------------------------------------
def write_wav(path, mono):
    data = np.clip(mono, -1, 1)
    pcm = (data * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def read_wav_mono(path):
    with wave.open(path, "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        sw = w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if sw == 2:
        x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    else:
        x = np.frombuffer(raw, dtype="<i4").astype(np.float64) / 2147483648.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    if sr != SR:
        idx = np.arange(int(len(x) * SR / sr)) * (sr / SR)
        x = np.interp(idx, np.arange(len(x)), x)
    return x


def add_at(buf, sig, start, gain=1.0):
    i0 = int(start * SR)
    if i0 >= len(buf):
        return
    seg = sig[:len(buf) - i0] * gain
    buf[i0:i0 + len(seg)] += seg


def generate_sfx():
    buf = np.zeros(N)
    os.makedirs(os.path.join(AUDIO, "bruitages"), exist_ok=True)
    used = {}
    manifest = []
    for start, kind, dur, gain in SFX:
        fn = SFX_FUNCS.get(kind)
        if fn is None:
            print("effet inconnu :", kind)
            continue
        sig = fn(dur)
        peak = np.max(np.abs(sig)) or 1
        sig = sig / peak
        used[kind] = used.get(kind, 0) + 1
        path = os.path.join(AUDIO, "bruitages", "%s_%02d.wav" % (kind, used[kind]))
        write_wav(path, sig * 0.9)
        add_at(buf, sig, start, gain * 0.55)
        manifest.append({"start": start, "kind": kind, "duration": dur, "gain": gain,
                         "file": os.path.relpath(path, ROOT).replace("\\", "/")})
    return buf, manifest


def mix():
    print("musique...")
    music, music_manifest = compose_music()
    print("bruitages...")
    sfx, sfx_manifest = generate_sfx()

    print("voix...")
    with open(os.path.join(AUDIO, "voice_manifest.json"), encoding="utf-8") as f:
        voice_manifest = json.load(f)

    voices = np.zeros(N)
    duck_env = np.zeros(N)
    for line in voice_manifest["lines"]:
        sig = read_wav_mono(os.path.join(ROOT, line["file"]))
        add_at(voices, sig, line["start"], 1.15)
        # enveloppe de ducking : la musique baisse sous les voix et remonte doucement
        i0, i1 = int(line["start"] * SR), int(min(TOTAL_DURATION, line["end"] + 0.5) * SR)
        duck_env[i0:i1] = np.maximum(duck_env[i0:i1], 1.0)

    # enveloppe lissée : attaque rapide, relâchement lent.
    # On travaille à 100 Hz (23,7 M d'échantillons seraient trop lents) puis on interpole.
    rate = 100
    step = SR // rate
    small = duck_env[::step]
    a_att = np.exp(-1 / (0.05 * rate))
    a_rel = np.exp(-1 / (1.1 * rate))
    smoothed = np.empty_like(small)
    acc = 0.0
    for i, v in enumerate(small):
        acc = v + (acc - v) * (a_att if v > acc else a_rel)
        smoothed[i] = acc
    env = np.interp(np.arange(N), np.arange(len(smoothed)) * step, smoothed)
    music_gain = 1.0 - 0.62 * env

    mixbuf = voices * 1.0 + music * 0.9 * music_gain + sfx

    # master : saturation douce + normalisation à -1 dBFS
    mixbuf = np.tanh(mixbuf * 1.1)
    peak = np.max(np.abs(mixbuf)) or 1
    mixbuf = mixbuf / peak * 0.89

    write_wav(os.path.join(AUDIO, "soundtrack.wav"), mixbuf)

    # stéréo (léger élargissement) pour la vidéo
    left = mixbuf
    right = np.concatenate([np.zeros(int(0.012 * SR)), mixbuf[:-int(0.012 * SR)]])
    stereo = np.stack([left, right * 0.9 + left * 0.1], axis=1)
    pcm = (np.clip(stereo, -1, 1) * 32767).astype("<i2")
    with wave.open(os.path.join(AUDIO, "soundtrack_stereo.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())

    with open(os.path.join(AUDIO, "mix_manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"music": music_manifest, "sfx": sfx_manifest,
                   "voices": voice_manifest["lines"]}, f, ensure_ascii=False, indent=1)
    print("bande-son écrite : audio/soundtrack.wav + audio/soundtrack_stereo.wav")
    print("RMS voix %.4f | musique %.4f | bruitages %.4f" % (
        np.sqrt(np.mean(voices ** 2)), np.sqrt(np.mean(music ** 2)), np.sqrt(np.mean(sfx ** 2))))


if __name__ == "__main__":
    mix()
