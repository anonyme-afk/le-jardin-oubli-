# -*- coding: utf-8 -*-
"""
Génération des dialogues et de la narration avec Piper TTS (local, gratuit, offline).

- une réplique = un fichier WAV indépendant, nommé et horodaté
- chaque personnage garde la même voix sur tout le film
- l'émotion module la vitesse, la respiration et le silence final
- produit audio/voice_manifest.json : timings réels utilisés par le mixage,
  les sous-titres et la synchronisation labiale du SVG
"""
import json
import os
import sys
import unicodedata
import wave

from piper import PiperVoice
from piper.config import SynthesisConfig

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES, SCENES, TOTAL_DURATION, VOICES  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE_DIR = os.path.join(ROOT, "tools", "voices")
OUT_DIR = os.path.join(ROOT, "audio")

# émotion -> (length_scale multiplicatif, silence de fin de phrase, volume)
EMOTIONS = {
    "warm":        (1.06, 0.30, 1.00),
    "soft":        (1.10, 0.35, 0.95),
    "grave":       (1.12, 0.30, 1.00),
    "neutral":     (1.05, 0.25, 1.00),
    "dark":        (1.14, 0.35, 0.95),
    "light":       (0.98, 0.22, 1.00),
    "hope":        (1.02, 0.25, 1.00),
    "playful":     (0.88, 0.15, 1.00),
    "brave":       (0.94, 0.20, 1.00),
    "stern":       (1.10, 0.25, 1.05),
    "angry":       (1.04, 0.20, 1.10),
    "sad":         (1.18, 0.40, 0.92),
    "strained":    (1.12, 0.30, 0.95),
    "realization": (1.16, 0.40, 0.95),
    "gentle":      (1.10, 0.30, 0.95),
    "happy":       (0.94, 0.20, 1.00),
    "tender":      (1.10, 0.32, 0.95),
    "determined":  (0.98, 0.22, 1.00),
    "moved":       (1.12, 0.35, 0.95),
    "proud":       (0.98, 0.22, 1.00),
    "curious":     (1.00, 0.25, 1.00),
    "joyful":      (0.94, 0.18, 1.00),
}


def slug(text):
    """Fichier lisible, sans accent ni espace : 'otan-01-que-faites-vous-ici'."""
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    t = "".join(c if c.isalnum() else "-" for c in t.lower())
    while "--" in t:
        t = t.replace("--", "-")
    return t.strip("-")[:42]


def scene_of(t):
    for num, _title, start, end in SCENES:
        if start <= t < end:
            return num
    return 9


def wav_duration(path):
    with wave.open(path, "rb") as w:
        return w.getnframes() / float(w.getframerate())


def main():
    models = {}
    for char, (model, _ls, _spk) in VOICES.items():
        if model not in models:
            print("chargement du modèle", model)
            models[model] = PiperVoice.load(os.path.join(VOICE_DIR, model + ".onnx"))

    manifest = []
    counters = {}
    prev_end = -99.0
    for idx, (start, kind, char, text, emotion) in enumerate(LINES, 1):
        model, ls, spk = VOICES[char]
        ls_mul, silence, volume = EMOTIONS.get(emotion, EMOTIONS["neutral"])

        if start is None:
            start = prev_end + 0.6
        # jamais deux répliques qui se chevauchent
        start = max(start, prev_end + 0.35)

        counters[char] = counters.get(char, 0) + 1
        scene = scene_of(start)
        if kind == "nar":
            sub = "narration"
        else:
            sub = "dialogues"
        fname = "%02d-%s-%02d-%s.wav" % (scene, char.lower(), counters[char], slug(text))
        rel = os.path.join(sub, fname).replace("\\", "/")
        out = os.path.join(OUT_DIR, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)

        cfg = SynthesisConfig(
            speaker_id=spk,
            length_scale=ls * ls_mul,
            noise_scale=0.667,
            noise_w_scale=0.8,
            normalize_audio=True,
            volume=volume,
            sentence_silence=silence,
        )
        with wave.open(out, "wb") as w:
            models[model].synthesize_wav(text, w, syn_config=cfg)

        dur = wav_duration(out)
        end = start + dur
        manifest.append({
            "index": idx,
            "start": round(start, 3),
            "end": round(end, 3),
            "duration": round(dur, 3),
            "kind": kind,
            "scene": scene,
            "character": char,
            "voice": model,
            "speaker": spk,
            "emotion": emotion,
            "text": text,
            "file": "audio/" + rel,
        })
        prev_end = end
        print("%6.2f -> %6.2f  %-9s %-9s %s" % (start, end, char, emotion, text[:60]))

    total = manifest[-1]["end"]
    print("\nfin de la dernière réplique : %.2f s (film %.0f s)" % (total, TOTAL_DURATION))
    if total > TOTAL_DURATION - 2:
        print("ATTENTION : la dernière réplique dépasse presque la durée du film")

    with open(os.path.join(OUT_DIR, "voice_manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"voices": VOICES, "lines": manifest}, f, ensure_ascii=False, indent=1)
    print("manifeste écrit : audio/voice_manifest.json")


if __name__ == "__main__":
    main()
