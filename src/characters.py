# -*- coding: utf-8 -*-
"""
Personnages vectoriels expressifs : Oran, Nilo, Mila, Nilo adulte.

Chaque personnage est un groupe SVG réutilisable construit en couches
(ombre, jambes, manteau, bras, tête, cheveux, visage). Les traits du visage
sont animés :
  - clignements des yeux (ry animé)
  - sourcils selon l'émotion
  - bouche synchronisée sur le texte réellement prononcé (visèmes)
  - respiration, balancement, gestes de bras pendant les répliques
"""
import math
import re

VOWELS = set("aeiouyàâäéèêëîïôöùûüœæ")

EMO_FACE = {
    # brow_y (offset), brow_rot, eye_ry (facteur), mouth_rest (ouverture)
    "neutral":     (0, 0, 1.0, 0.10),
    "warm":        (0, 0, 0.95, 0.16),
    "soft":        (-1, 0, 0.9, 0.14),
    "happy":       (-2, -2, 0.8, 0.32),
    "joyful":      (-3, -3, 0.72, 0.36),
    "playful":     (-2, -2, 0.8, 0.30),
    "brave":       (-1, -3, 1.0, 0.18),
    "curious":     (-2, 1, 1.1, 0.14),
    "stern":       (2, 5, 0.85, 0.10),
    "angry":       (3, 7, 0.8, 0.14),
    "sad":         (2, -4, 0.75, 0.12),
    "dark":        (1, -2, 0.85, 0.10),
    "grave":       (1, 2, 0.9, 0.10),
    "light":       (-2, -1, 1.0, 0.2),
    "hope":        (-2, -2, 1.0, 0.2),
    "strained":    (2, 2, 0.7, 0.2),
    "realization": (1, -1, 1.2, 0.24),
    "gentle":      (-1, -2, 0.9, 0.18),
    "tender":      (-1, -1, 0.9, 0.16),
    "determined":  (0, 3, 1.0, 0.14),
    "moved":       (1, -3, 0.85, 0.22),
    "proud":       (-2, -2, 0.95, 0.26),
    "curious2":    (-2, 1, 1.1, 0.14),
}


# ---------------------------------------------------------------------------
# SYNCHRO LABIALE
# ---------------------------------------------------------------------------
def visemes(text):
    """Suite d'ouvertures de bouche (0..1) dérivée des sons du texte."""
    out = []
    for ch in text.lower():
        if ch in VOWELS:
            out.append((1.0 if ch in "aàâoôeéèê" else 0.7, 1))
        elif ch.isalpha():
            out.append((0.3, 1))
        elif ch in " ,;:":
            out.append((0.05, 2))
        elif ch in ".!?…":
            out.append((0.05, 3))
        else:
            out.append((0.1, 1))
    return out


def lip_sync(uid, lines, t0=0, max_open=1.0):
    """Anime la bouche uniquement pendant les répliques (elle reste fermée sinon)."""
    frames_t, frames_v = [t0], [0.0]
    for ln in lines:
        text, start, dur = ln["text"], ln["start"], ln["duration"]
        vs = visemes(text)
        weights = [w * d for w, d in vs]
        total = sum(weights) or 1
        acc = 0.0
        # attaque et retour au repos autour de la réplique
        frames_t.append(start - 0.05)
        frames_v.append(0.0)
        for (w, _d) in vs:
            acc += w
            frac = acc / total
            openness = min(1.0, w * 0.85 + 0.12) * max_open
            frames_t.append(start + frac * dur)
            frames_v.append(round(openness, 2))
        frames_t.append(start + dur + 0.06)
        frames_v.append(0.0)
    frames_t.append(t0 + 400)
    frames_v.append(0.0)
    # tri + dédoublonnage des instants
    pairs = sorted(zip(frames_t, frames_v), key=lambda p: p[0])
    clean = []
    for t, v in pairs:
        if clean and abs(t - clean[-1][0]) < 1e-3:
            clean[-1] = (t, max(v, clean[-1][1]))
        else:
            clean.append((t, v))
    values = ";".join(str(v) for _t, v in clean)
    keytimes = ";".join("%.4f" % ((t - clean[0][0]) / max(1e-3, clean[-1][0] - clean[0][0]))
                       for t, _v in clean)
    dur = clean[-1][0] - clean[0][0]
    return ('<animate attributeName="ry" values="%s" keyTimes="%s" dur="%ss" begin="%ss" fill="freeze"/>'
            % (values, keytimes, _n(dur), _n(clean[0][0])))


def blink(uid, t0=0, seed=0, dur=5.2, r=1.0):
    return ('<animate attributeName="ry" values="%s;%s;%s;%s;%s" keyTimes="0;0.9;0.94;0.98;1" '
            'dur="%ss" begin="%ss" repeatCount="indefinite"/>'
            % (_n(r), _n(r), _n(r * 0.12), _n(r), _n(r), _n(dur), _n(t0 + (seed * 1.37) % dur)))


def _n(v):
    if isinstance(v, int) or (isinstance(v, float) and v == int(v)):
        return str(int(v))
    return ("%.2f" % v).rstrip("0").rstrip(".")


# ---------------------------------------------------------------------------
# VISAGE (commun aux personnages, paramétré)
# ---------------------------------------------------------------------------
def face(uid, cx, cy, r, spec, emotion="neutral", lines=(), t0=0, eye_dy=None):
    """Yeux, sourcils, bouche et joues ; identifiants uniques par instance."""
    brow_y, brow_rot, eye_k, mouth_rest = EMO_FACE.get(emotion, EMO_FACE["neutral"])
    ex = r * 0.38
    ey = eye_dy if eye_dy is not None else -r * 0.06
    ew = r * 0.16
    eh = r * 0.20 * eye_k
    skin = spec["skin"]
    ink = spec.get("ink", "#3a2a22")

    eyes = ""
    for side, sx in (("l", -1), ("r", 1)):
        x = cx + sx * ex
        eyes += (
            '<g class="eye-%s-%s">'
            '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#ffffff"/>'
            '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s">%s</ellipse>'
            '<circle cx="%s" cy="%s" r="%s" fill="#ffffff" opacity="0.9"/>'
            '<path d="M %s %s q %s %s %s 0" stroke="%s" stroke-width="%s" fill="none" stroke-linecap="round"/>'
            '</g>'
            % (uid, side, _n(x), _n(cy + ey), _n(ew), _n(eh), _n(x), _n(cy + ey), _n(ew * 0.62),
               _n(eh * 0.9), spec["iris"], blink(uid + side, t0, 0 if side == "l" else 2, r=eh),
               _n(x - ew * 0.25), _n(cy + ey - eh * 0.25), _n(ew * 0.18),
               _n(x - ew), _n(cy + ey - eh * 1.1), _n(ew), _n(-eh * 0.2), _n(ew), ink, _n(max(1.6, r * 0.05))))

    brows = ""
    for side, sx in (("l", -1), ("r", 1)):
        x = cx + sx * ex
        by = cy + ey - eh * 1.5 + brow_y * r * 0.05
        rot = brow_rot * (1 if sx > 0 else -1)
        brows += ('<path d="M %s %s q %s %s %s %s" stroke="%s" stroke-width="%s" fill="none" '
                  'stroke-linecap="round" transform="rotate(%s %s %s)"/>'
                  % (_n(x - ew * 1.1), _n(by + 1), _n(ew * 1.1), _n(-2), _n(ew * 2.2), _n(2),
                     spec["hair"], _n(max(2.4, r * 0.085)), _n(rot), _n(x), _n(by)))

    my = cy + r * 0.42
    mw = r * 0.20
    # bouche : lèvre + intérieur dont la hauteur suit les visèmes
    mouth = (
        '<g class="mouth-%s" transform="translate(%s %s)">'
        '<path d="M %s 0 Q 0 %s %s 0 Q 0 %s %s 0 Z" fill="%s"/>'
        '<ellipse cx="0" cy="%s" rx="%s" ry="%s" fill="%s">%s</ellipse>'
        '<path d="M %s 0 Q 0 %s %s 0" stroke="%s" stroke-width="%s" fill="none" stroke-linecap="round"/>'
        '</g>'
        % (uid, _n(cx), _n(my), _n(-mw), _n(mw * 0.55 + r * mouth_rest * 0.3), _n(mw),
           _n(mw * 0.5 + r * mouth_rest * 0.2), _n(-mw), spec["lip"],
           _n(r * 0.02), _n(mw * 0.72), _n(r * 0.05 + r * mouth_rest * 0.35), "#5a2a2e",
           lip_sync(uid, lines, t0),
           _n(-mw * 1.1), _n(mw * 0.5), _n(mw * 1.1), ink, _n(max(1.4, r * 0.045))))

    cheeks = ('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#e88a8a" opacity="0.28"/>'
              '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#e88a8a" opacity="0.28"/>'
              % (_n(cx - r * 0.62), _n(cy + r * 0.26), _n(r * 0.2), _n(r * 0.12),
                 _n(cx + r * 0.62), _n(cy + r * 0.26), _n(r * 0.2), _n(r * 0.12)))

    nose = ('<path d="M %s %s q %s %s %s %s" stroke="%s" stroke-width="%s" fill="none" '
            'stroke-linecap="round" opacity="0.55"/>'
            % (_n(cx), _n(cy + r * 0.12), _n(r * 0.1), _n(r * 0.12), _n(-r * 0.02), _n(r * 0.18),
               skin[1] if isinstance(skin, list) else "#b97a5a", _n(max(1.5, r * 0.05))))

    return eyes + brows + nose + cheeks + mouth


# ---------------------------------------------------------------------------
# PERSONNAGES
# ---------------------------------------------------------------------------
def poly(points, fill, opacity=None):
    """Forme fermée lissée à partir de points (aucun risque de décalage de formatage)."""
    d = smooth_d(points)
    return '<path d="%s" fill="%s"%s/>' % (d, fill, (' opacity="%s"' % _n(opacity)) if opacity else "")


def smooth_d(points):
    p = list(points)
    p = [p[-1]] + p + [p[0], p[1]]
    d = "M %s %s" % (_n(p[1][0]), _n(p[1][1]))
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0)
        d += " C %s %s %s %s %s %s" % (_n(c1[0]), _n(c1[1]), _n(c2[0]), _n(c2[1]), _n(p2[0]), _n(p2[1]))
    return d + " Z"


def character(uid, x, y, s, spec, emotion="neutral", lines=(), t0=0, facing=1,
              pose="stand", age=0.0, walk=None):
    """
    Construit un personnage complet.
    x, y : position des pieds au sol ; s : échelle ; pose : stand | walk | sit | help | kneel
    age : 0 (jeune) -> 1 (très âgé) : barbe et cheveux blanchissent, dos se courbe.
    walk : (start, dur) pour une marche animée.
    """
    flip = -1 if facing < 0 else 1
    head_r = spec["head_r"]
    body_h = spec["body_h"]
    hip_y = -spec["leg_h"]
    shoulder_y = hip_y - body_h * 0.78
    head_cy = hip_y - body_h - head_r * 0.55
    hunch = age * 6
    hair_col = spec["hair"]
    if spec.get("grey_hair"):
        hair_col = _mix(spec["hair"], "#e8e8ea", min(1.0, age * 1.4))
    beard = ""
    if spec.get("beard"):
        bl = spec["beard_len"] * (1 + age * 0.5)
        beard = ('<path d="M %s %s C %s %s %s %s %s %s C %s %s %s %s %s %s Z" fill="%s" opacity="0.95"/>'
                 % (_n(-head_r * 0.95), _n(head_cy + head_r * 0.25),
                    _n(-head_r * 1.15), _n(head_cy + head_r * 1.15),
                    _n(-head_r * 0.4), _n(head_cy + head_r * 1.35 + bl),
                    _n(0), _n(head_cy + head_r * 1.1 + bl),
                    _n(head_r * 0.4), _n(head_cy + head_r * 1.35 + bl),
                    _n(head_r * 1.15), _n(head_cy + head_r * 1.15),
                    _n(head_r * 0.95), _n(head_cy + head_r * 0.25),
                    _mix(hair_col, "#ffffff", 0.12)))

    hair = ""
    if spec.get("hair_style") == "curly":
        curls = "".join(
            '<circle cx="%s" cy="%s" r="%s" fill="%s"/>'
            % (_n(dx), _n(head_cy + dy), _n(rr), hair_col)
            for dx, dy, rr in [(-head_r * 0.7, -head_r * 0.75, head_r * 0.42),
                               (-head_r * 0.2, -head_r * 0.95, head_r * 0.46),
                               (head_r * 0.35, -head_r * 0.9, head_r * 0.44),
                               (head_r * 0.75, -head_r * 0.6, head_r * 0.38),
                               (-head_r * 0.85, -head_r * 0.25, head_r * 0.32)])
        hair = curls
    elif spec.get("hair_style") == "braid":
        hair = ('<path d="M %s %s C %s %s %s %s %s %s L %s %s C %s %s %s %s %s %s Z" fill="%s"/>'
                '<g class="braid"><animateTransform attributeName="transform" type="rotate" '
                'values="-2 %s %s;3 %s %s;-2 %s %s" dur="3.6s" begin="%ss" repeatCount="indefinite"/>'
                '<path d="M %s %s q %s %s %s %s q %s %s %s %s" stroke="%s" stroke-width="%s" fill="none" stroke-linecap="round"/>'
                '<circle cx="%s" cy="%s" r="%s" fill="#d94f6a"/></g>'
                % (_n(-head_r), _n(head_cy - head_r * 0.3), _n(-head_r * 1.1), _n(head_cy + head_r * 0.9),
                   _n(head_r * 1.1), _n(head_cy + head_r * 0.9), _n(head_r), _n(head_cy - head_r * 0.3),
                   _n(head_r * 0.8), _n(head_cy + head_r * 0.2), _n(head_r * 1.05), _n(head_cy + head_r * 0.6),
                   _n(head_r * 0.2), _n(head_cy + head_r * 0.8), _n(-head_r * 0.5), _n(head_cy + head_r * 0.4),
                   hair_col, _n(head_r * 0.6), _n(head_cy + head_r * 0.4), _n(head_r * 0.6), _n(head_cy + head_r * 0.4),
                   _n(head_r * 0.6), _n(head_cy + head_r * 0.4), _n(t0),
                   _n(head_r * 0.5), _n(head_cy + head_r * 0.7), _n(head_r * 0.3), _n(head_r * 0.5),
                   _n(-head_r * 0.2), _n(head_r * 0.9), _n(-head_r * 0.3), _n(head_r * 0.4),
                   _n(0), _n(head_r * 0.8), hair_col, _n(head_r * 0.24),
                   _n(head_r * 0.45), _n(head_cy + head_r * 1.25), _n(head_r * 0.12)))
    else:
        hair = ('<path d="M %s %s C %s %s %s %s %s %s C %s %s %s %s %s %s Z" fill="%s"/>'
                % (_n(-head_r * 0.98), _n(head_cy - head_r * 0.05),
                   _n(-head_r * 1.05), _n(head_cy - head_r * 0.95),
                   _n(head_r * 0.9), _n(head_cy - head_r * 1.05),
                   _n(head_r * 0.98), _n(head_cy - head_r * 0.1),
                   _n(head_r * 0.4), _n(head_cy - head_r * 0.55),
                   _n(-head_r * 0.2), _n(head_cy - head_r * 0.5),
                   _n(-head_r * 0.98), _n(head_cy - head_r * 0.05), hair_col))

    hat = ""
    if spec.get("hat"):
        hat = ('<path d="M %s %s q %s %s %s %s q %s %s %s %s Z" fill="#8a6a3a"/>'
               '<ellipse cx="0" cy="%s" rx="%s" ry="%s" fill="#7a5a2e"/>'
               % (_n(-head_r * 0.8), _n(head_cy - head_r * 0.7), _n(head_r * 0.1), _n(-head_r * 0.55),
                  _n(head_r * 1.6), _n(0), _n(head_r * 0.2), _n(head_r * 0.25),
                  _n(head_r * 0.8), _n(0), _n(head_cy - head_r * 0.62), _n(head_r * 1.25), _n(head_r * 0.18)))

    # --- corps selon le type ---
    if spec["kind"] == "dress":
        torso = poly([(-spec["shoulder_w"], shoulder_y + 6),
                      (-spec["shoulder_w"] * 0.2, shoulder_y - 10),
                      (spec["shoulder_w"], shoulder_y + 2),
                      (spec["hip_w"] * 1.5, hip_y + 26),
                      (0, hip_y + 34),
                      (-spec["hip_w"] * 1.5, hip_y + 26)], spec["coat"])
        torso += poly([(-spec["shoulder_w"] * 0.7, shoulder_y + 6),
                       (0, shoulder_y - 2),
                       (spec["shoulder_w"] * 0.7, shoulder_y + 6),
                       (spec["hip_w"] * 0.9, hip_y + 20),
                       (0, hip_y + 28),
                       (-spec["hip_w"] * 0.9, hip_y + 20)], spec["coat_dark"], 0.75)
    else:
        torso = poly([(-spec["shoulder_w"], shoulder_y + 6),
                      (-spec["shoulder_w"] * 0.2, shoulder_y - 10),
                      (spec["shoulder_w"], shoulder_y + 2),
                      (spec["hip_w"], hip_y + 8),
                      (spec["hip_w"] * 1.05, hip_y + spec.get("coat_extra", 30)),
                      (spec["hip_w"] * 0.4, hip_y + spec.get("coat_extra", 30) + 12),
                      (-spec["hip_w"] * 0.5, hip_y + spec.get("coat_extra", 30) + 6),
                      (-spec["hip_w"] * 1.05, hip_y + spec.get("coat_extra", 30) - 4),
                      (-spec["hip_w"] * 0.9, hip_y + 4),
                      (-spec["shoulder_w"] * 0.95, shoulder_y + 30),
                      (0, shoulder_y + 26)], spec["coat"])
        torso += poly([(0, shoulder_y), (spec["shoulder_w"] * 0.25, hip_y + 10),
                       (0, hip_y + 20), (-spec["shoulder_w"] * 0.4, hip_y - 10),
                       (-spec["shoulder_w"] * 0.2, shoulder_y + 10)], spec["coat_dark"], 0.6)

    scarf = ""
    if spec.get("scarf"):
        scarf = ('<path d="M %s %s q %s %s %s %s q %s %s %s %s Z" fill="%s"/>'
                 '<path d="M %s %s q %s %s %s %s l %s %s q %s %s %s %s Z" fill="%s"/>'
                 % (_n(-spec["shoulder_w"] * 0.9), _n(shoulder_y - 6), _n(spec["shoulder_w"] * 0.2), _n(-8),
                    _n(spec["shoulder_w"] * 1.7), _n(4), _n(spec["shoulder_w"] * 0.15), _n(10),
                    _n(-spec["shoulder_w"] * 0.95), _n(8), spec["scarf"],
                    _n(spec["shoulder_w"] * 0.45), _n(shoulder_y + 4), _n(6), _n(26),
                    _n(-6), _n(44), _n(-10), _n(2), _n(-9), _n(-40), _n(0), _n(-2), spec["scarf"]))

    # jambes : repos ou marche
    legs = ""
    for side, sx in (("l", -1), ("r", 1)):
        lx = sx * spec["hip_w"] * 0.45
        if walk:
            ws, wd = walk
            shift = math.sin((ws - t0) / max(wd, 0.1) * 2 * math.pi * max(1, wd / 1.2)) * 6
            legs += ('<g><animateTransform attributeName="transform" type="rotate" '
                     'values="%s %s %s;%s %s %s;%s %s %s" dur="%ss" begin="%ss" repeatCount="indefinite"/>'
                     '<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"/>'
                     '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"/></g>'
                     % (_n(-8 * sx), _n(lx), _n(hip_y), _n(8 * sx), _n(lx), _n(hip_y),
                        _n(-8 * sx), _n(lx), _n(hip_y), _n(0.9), _n(ws), _n(lx - spec["leg_w"] / 2),
                        _n(hip_y), _n(spec["leg_w"]), _n(spec["leg_h"] - 12), _n(spec["leg_w"] * 0.3),
                        spec["trousers"], _n(lx), _n(hip_y + spec["leg_h"] - 8), _n(spec["leg_w"] * 0.9),
                        _n(spec["leg_w"] * 0.4), spec["shoes"]))
        else:
            legs += ('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"/>'
                     '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"/>'
                     % (_n(lx - spec["leg_w"] / 2), _n(hip_y), _n(spec["leg_w"]), _n(spec["leg_h"] - 12),
                        _n(spec["leg_w"] * 0.3), spec["trousers"],
                        _n(lx), _n(hip_y + spec["leg_h"] - 8), _n(spec["leg_w"] * 0.9),
                        _n(spec["leg_w"] * 0.4), spec["shoes"]))

    # bras : gestes pendant les répliques
    arms = ""
    arm_len = body_h * 0.62
    for side, sx in (("l", -1), ("r", 1)):
        ax = sx * spec["shoulder_w"] * 0.95
        gesture = ""
        if lines:
            g_frames = [(t0, 0)]
            for ln in lines:
                amp = 18 if ln["emotion"] in ("angry", "stern", "brave", "joyful", "proud") else 10
                g_frames += [(ln["start"], 0), (ln["start"] + 0.4, amp * sx), (ln["start"] + ln["duration"] * 0.7, amp * sx * 0.7),
                             (ln["start"] + ln["duration"] + 0.3, 0)]
            g_frames.sort()
            values = ";".join("%s %s %s" % (v, _n(ax), _n(shoulder_y + 8)) for _t, v in g_frames)
            keytimes = ";".join("%.4f" % ((t - g_frames[0][0]) / max(1e-3, g_frames[-1][0] - g_frames[0][0]))
                                for t, _v in g_frames)
            gesture = ('<animateTransform attributeName="transform" type="rotate" values="%s" keyTimes="%s" '
                       'dur="%ss" begin="%ss" fill="freeze"/>'
                       % (values, keytimes, _n(g_frames[-1][0] - g_frames[0][0]), _n(g_frames[0][0])))
        arms += ('<g><animateTransform attributeName="transform" type="rotate" values="0 %s %s;%s %s %s;0 %s %s" '
                 'dur="4.2s" begin="%ss" repeatCount="indefinite"/>%s'
                 '<path d="M %s %s Q %s %s %s %s" stroke="%s" stroke-width="%s" fill="none" stroke-linecap="round"/>'
                 '<circle cx="%s" cy="%s" r="%s" fill="%s"/></g>'
                 % (_n(ax), _n(shoulder_y), _n(3 * sx), _n(ax), _n(shoulder_y), _n(ax), _n(shoulder_y),
                    _n(t0 + (0.5 if side == "r" else 0)), gesture,
                    _n(ax), _n(shoulder_y + 6), _n(ax + 10 * sx), _n(shoulder_y + arm_len * 0.55),
                    _n(ax + 16 * sx), _n(shoulder_y + arm_len), spec["coat_dark"], _n(spec["arm_w"]),
                    _n(ax + 16 * sx), _n(shoulder_y + arm_len + 6), _n(spec["arm_w"] * 0.45), spec["skin"]))

    head = (
        '<g class="head-%s"><animateTransform attributeName="transform" type="rotate" '
        'values="0 %s %s;%s %s %s;0 %s %s" dur="6.5s" begin="%ss" repeatCount="indefinite"/>'
        '<ellipse cx="0" cy="%s" rx="%s" ry="%s" fill="%s"/>'
        '<ellipse cx="0" cy="%s" rx="%s" ry="%s" fill="%s" opacity="0.25"/>'
        '%s%s%s%s</g>'
        % (uid, _n(0), _n(head_cy + head_r * 0.6), _n(2.5), _n(0), _n(head_cy + head_r * 0.6),
           _n(0), _n(head_cy + head_r * 0.6), _n(t0 + 0.3),
           _n(head_cy), _n(head_r), _n(head_r * 1.12), spec["skin"],
           _n(head_cy + head_r * 0.55), _n(head_r * 0.8), _n(head_r * 0.5), spec["skin_shadow"],
           hair, beard, hat,
           face(uid, 0, head_cy, head_r, spec, emotion, lines, t0)))

    shadow = ('<ellipse cx="0" cy="4" rx="%s" ry="%s" fill="#000000" opacity="0.22"/>'
              % (_n(spec["hip_w"] * 2.2), _n(spec["hip_w"] * 0.5)))

    hunch_tf = ('<animateTransform attributeName="transform" type="rotate" values="0 0 %s;%s 0 %s;0 0 %s" '
                'dur="7s" begin="%ss" repeatCount="indefinite"/>'
                % (_n(hip_y), _n(hunch * 0.4), _n(hip_y), _n(hip_y), _n(t0))) if hunch else ""

    breathe = ('<animateTransform attributeName="transform" type="scale" '
               'values="1 1;1.006 0.996;1 1" dur="4.6s" begin="%ss" repeatCount="indefinite"/>' % _n(t0))

    return ('<g class="character char-%s" id="char-%s" transform="translate(%s %s) scale(%s %s)">'
            % (spec["name"], uid, _n(x), _n(y), _n(s * flip), _n(s))
            + shadow + hunch_tf + '<g>' + breathe + legs + torso + scarf + arms + head + '</g></g>')


def _mix(a, b, k):
    a = a.lstrip("#")
    b = b.lstrip("#")
    ca = [int(a[i:i + 2], 16) for i in (0, 2, 4)]
    cb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    c = [int(round(ca[i] + (cb[i] - ca[i]) * k)) for i in range(3)]
    return "#%02x%02x%02x" % tuple(c)


# --- profils ---------------------------------------------------------------
ORAN = dict(name="oran", kind="coat", skin="#e8b48c", skin_shadow="#c98f68", iris="#5a3a22",
            hair="#5c4030", grey_hair=True, beard=True, beard_len=26, hat=False,
            hair_style="short", lip="#c47a6a", ink="#3a2a22",
            coat="#2f5238", coat_dark="#24402b", trousers="#3a3a32", shoes="#2e261e",
            scarf=None, shoulder_w=96, hip_w=80, leg_w=44, leg_h=190, body_h=230, head_r=78,
            arm_w=34, coat_extra=70)

NILO = dict(name="nilo", kind="coat", skin="#f2c49c", skin_shadow="#d9a172", iris="#4a3322",
            hair="#4a2f1e", grey_hair=False, beard=False, hat=False, hair_style="curly",
            lip="#d98a7a", ink="#3a2a22",
            coat="#b8352f", coat_dark="#8f2723", trousers="#4a4038", shoes="#4a3020",
            scarf="#d99a3c", shoulder_w=40, hip_w=34, leg_w=24, leg_h=88, body_h=100, head_r=44,
            arm_w=18, coat_extra=36)

MILA = dict(name="mila", kind="dress", skin="#f4c9a4", skin_shadow="#dca67c", iris="#3f2a1e",
            hair="#5a3a22", grey_hair=False, beard=False, hat=False, hair_style="braid",
            lip="#d9867a", ink="#3a2a22",
            coat="#e8b33c", coat_dark="#c8952a", trousers="#f0e6d8", shoes="#6a4a32",
            scarf=None, shoulder_w=44, hip_w=36, leg_w=22, leg_h=92, body_h=106, head_r=42,
            arm_w=17)

NILO_ADULT = dict(NILO, name="nilo-adulte", shoulder_w=52, hip_w=42, leg_w=28, leg_h=120,
                  body_h=140, head_r=46, arm_w=22, coat="#7a6a4a", coat_dark="#5e5238",
                  scarf="#d99a3c", beard=True, beard_len=8, hair_style="short")


def char_oran(uid, x, y, s, emotion="neutral", lines=(), t0=0, facing=1, age=0.0, walk=None):
    return character(uid, x, y, s, ORAN, emotion, lines, t0, facing, age=age, walk=walk)


def char_nilo(uid, x, y, s, emotion="neutral", lines=(), t0=0, facing=1, walk=None):
    return character(uid, x, y, s, NILO, emotion, lines, t0, facing, walk=walk)


def char_mila(uid, x, y, s, emotion="neutral", lines=(), t0=0, facing=1, walk=None):
    return character(uid, x, y, s, MILA, emotion, lines, t0, facing, walk=walk)


def char_nilo_adult(uid, x, y, s, emotion="neutral", lines=(), t0=0, facing=1, age=0.2, walk=None):
    return character(uid, x, y, s, NILO_ADULT, emotion, lines, t0, facing, age=age, walk=walk)
