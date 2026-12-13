# -*- coding: utf-8 -*-
"""
Direction artistique : palette évolutive, éléments de décor vectoriels,
personnages expressifs et primitives d'animation (keyframes -> SMIL).

Tout est du SVG pur : paths, gradients, filtres, symboles réutilisables.
"""
import math

# ---------------------------------------------------------------------------
# PALETTES : la couleur raconte l'émotion (chaud -> froid -> lumineux)
# ---------------------------------------------------------------------------
PALETTES = {
    "spring": {  # scène 1 : matin, chaleur dorée
        "sky_top": "#7fc4e8", "sky_mid": "#bfe4f2", "sky_low": "#ffe7b8",
        "sun": "#fff2c4", "sun_core": "#ffd166",
        "hill_far": "#c8d9a0", "hill_mid": "#a9c77e", "ground": "#8fb35a",
        "ground_light": "#b5d47a", "tree_dark": "#2f5a34", "tree_mid": "#4a7d42",
        "tree_light": "#7aab55", "blossom": "#ffd7e3", "blossom2": "#ffe9c7",
        "water": "#a8d8e8", "stone": "#c9c2b2", "stone_dark": "#9c9484",
        "wall": "#b9ad96", "wall_dark": "#8d8270",
        "accent": "#ffb347", "glow": "#fff4d6", "shadow": "#3a4a2a",
        "castle": "#d8cdb8", "castle_dark": "#a89b82", "roof": "#8c5a4a",
    },
    "tense": {  # scène 2 : retour d'Oran, lumière qui se durcit
        "sky_top": "#6da9cc", "sky_mid": "#a9cbd8", "sky_low": "#f2d59a",
        "sun": "#ffe9b0", "sun_core": "#f4b942",
        "hill_far": "#b9c98e", "hill_mid": "#99b26e", "ground": "#7f9e4f",
        "ground_light": "#a3c06a", "tree_dark": "#294d2d", "tree_mid": "#3f6b38",
        "tree_light": "#6b964a", "blossom": "#f2c8d4", "blossom2": "#f7dcb8",
        "water": "#94c4d4", "stone": "#bdb6a6", "stone_dark": "#8f8778",
        "wall": "#ac9f8a", "wall_dark": "#837764",
        "accent": "#e08a3c", "glow": "#ffe7b8", "shadow": "#2f3d26",
        "castle": "#cdc1ac", "castle_dark": "#9c8f78", "roof": "#7d5042",
    },
    "build": {  # scène 3 : la muraille monte, ciel couvert
        "sky_top": "#8c9aa6", "sky_mid": "#b8bfc4", "sky_low": "#d8cdb8",
        "sun": "#e8dcc0", "sun_core": "#c9b48a",
        "hill_far": "#a8b088", "hill_mid": "#8d9669", "ground": "#7c8a58",
        "ground_light": "#96a26c", "tree_dark": "#2a3f2b", "tree_mid": "#3d5436",
        "tree_light": "#5f7648", "blossom": "#d8c4c4", "blossom2": "#e2d4bc",
        "water": "#8fa4ab", "stone": "#b0a996", "stone_dark": "#847d6c",
        "wall": "#9e9280", "wall_dark": "#776c5b",
        "accent": "#b0703c", "glow": "#e8dcc0", "shadow": "#28311f",
        "castle": "#bdb29d", "castle_dark": "#8d8168", "roof": "#6e4a3d",
    },
    "winter": {  # scène 4 : hiver éternel, bleus glacés
        "sky_top": "#4a5a72", "sky_mid": "#7d8ea3", "sky_low": "#c3ccd6",
        "sun": "#dfe7ef", "sun_core": "#a9b8c9",
        "hill_far": "#c3cfd6", "hill_mid": "#a9b7c2", "ground": "#e8eef2",
        "ground_light": "#f4f8fa", "tree_dark": "#4a5560", "tree_mid": "#5d6a76",
        "tree_light": "#8b98a3", "blossom": "#e8f0f6", "blossom2": "#d6e0e8",
        "water": "#a9c3d4", "stone": "#b8bfc4", "stone_dark": "#8b9298",
        "wall": "#a8b0b6", "wall_dark": "#7d858b",
        "accent": "#7d9dbb", "glow": "#e8f0f6", "shadow": "#2f3a44",
        "castle": "#b8c0c6", "castle_dark": "#8a9298", "roof": "#5d4a4a",
    },
    "hope": {  # scène 5 : retour des enfants, couleurs qui reviennent
        "sky_top": "#8fc6dd", "sky_mid": "#cfe4dc", "sky_low": "#ffe8c2",
        "sun": "#fff0c2", "sun_core": "#ffcf6b",
        "hill_far": "#cbd9a4", "hill_mid": "#aac983", "ground": "#93b560",
        "ground_light": "#b8d483", "tree_dark": "#335c37", "tree_mid": "#4f7f45",
        "tree_light": "#7fb05a", "blossom": "#ffd9e4", "blossom2": "#ffedc9",
        "water": "#a8d8e0", "stone": "#c9c2b2", "stone_dark": "#9c9484",
        "wall": "#b5aa94", "wall_dark": "#8a806e",
        "accent": "#ffb347", "glow": "#fff4d6", "shadow": "#36452a",
        "castle": "#d4c9b4", "castle_dark": "#a49a80", "roof": "#8a5a4a",
    },
    "bloom": {  # scène 6 : le cœur change, floraison magique
        "sky_top": "#8fd0e0", "sky_mid": "#e2efd8", "sky_low": "#ffe9c8",
        "sun": "#fff6d8", "sun_core": "#ffd47a",
        "hill_far": "#d5e2a8", "hill_mid": "#b6d28c", "ground": "#9cbd68",
        "ground_light": "#c2dc8c", "tree_dark": "#37603a", "tree_mid": "#558549",
        "tree_light": "#88b860", "blossom": "#ffd0e0", "blossom2": "#ffe6c0",
        "water": "#b0dce4", "stone": "#cec7b6", "stone_dark": "#a09888",
        "wall": "#bbb098", "wall_dark": "#8f8572",
        "accent": "#ffb84d", "glow": "#fff8e2", "shadow": "#38472c",
        "castle": "#dbd0bb", "castle_dark": "#ab9f86", "roof": "#906050",
    },
    "joy": {  # scène 7 : le jardin ouvert, plein soleil
        "sky_top": "#7cc8ea", "sky_mid": "#c8e8f4", "sky_low": "#fff0c8",
        "sun": "#fff8d8", "sun_core": "#ffd166",
        "hill_far": "#d2e2a4", "hill_mid": "#b2d184", "ground": "#9cc066",
        "ground_light": "#c6e08e", "tree_dark": "#346034", "tree_mid": "#548a46",
        "tree_light": "#8cbd5e", "blossom": "#ffd4e2", "blossom2": "#ffeac2",
        "water": "#b4e0e8", "stone": "#d2cbba", "stone_dark": "#a49c8a",
        "wall": "#c0b59d", "wall_dark": "#958a74",
        "accent": "#ffc04d", "glow": "#fffae8", "shadow": "#3a4a2e",
        "castle": "#e0d5c0", "castle_dark": "#b0a48a", "roof": "#966656",
    },
    "years": {  # scène 8 : les années passent, or et ambre
        "sky_top": "#e8c48c", "sky_mid": "#f4dcb4", "sky_low": "#ffeccb",
        "sun": "#fff2cc", "sun_core": "#ffc46b",
        "hill_far": "#dcc79a", "hill_mid": "#c4a97a", "ground": "#b99a62",
        "ground_light": "#d8bc84", "tree_dark": "#4a4a28", "tree_mid": "#6b6236",
        "tree_light": "#a08a4a", "blossom": "#ffcfb0", "blossom2": "#ffe0b4",
        "water": "#c8bca4", "stone": "#c8bda4", "stone_dark": "#9a8f76",
        "wall": "#c2b298", "wall_dark": "#968672",
        "accent": "#e09a4a", "glow": "#fff0d0", "shadow": "#3f3820",
        "castle": "#d8c8a8", "castle_dark": "#a89a78", "roof": "#8a5e48",
    },
    "final": {  # scène 9 : dernier arbre, lumière dorée puis crépuscule doux
        "sky_top": "#f0c890", "sky_mid": "#f8dcb8", "sky_low": "#fff0d8",
        "sun": "#fff4d4", "sun_core": "#ffc870",
        "hill_far": "#e0cfa4", "hill_mid": "#c8b184", "ground": "#c0a46c",
        "ground_light": "#dec48e", "tree_dark": "#4d4c2a", "tree_mid": "#6f683a",
        "tree_light": "#a8924e", "blossom": "#ffd2b4", "blossom2": "#ffe4ba",
        "water": "#d0c4a8", "stone": "#ccc1a8", "stone_dark": "#a0947a",
        "wall": "#c6b69c", "wall_dark": "#9a8a76",
        "accent": "#e8a052", "glow": "#fff4d8", "shadow": "#423a22",
        "castle": "#dccbaa", "castle_dark": "#ac9e7c", "roof": "#8e624a",
    },
}

# ---------------------------------------------------------------------------
# OUTILS
# ---------------------------------------------------------------------------
def n(v):
    """Nombre court et stable dans le SVG."""
    if isinstance(v, int) or (isinstance(v, float) and v == int(v)):
        return str(int(v))
    return ("%.2f" % v).rstrip("0").rstrip(".")


def pts(points):
    """Liste de tuples -> suite de coordonnées SVG."""
    return " ".join("%s,%s" % (n(x), n(y)) for x, y in points)


def path_d(points, close=True):
    d = "M " + " L ".join("%s %s" % (n(x), n(y)) for x, y in points)
    return d + (" Z" if close else "")


def smooth_d(points, close=True):
    """Courbe lisse (Catmull-Rom -> Bézier cubique)."""
    if len(points) < 3:
        return path_d(points, close)
    p = list(points)
    if close:
        p = [p[-1]] + p + [p[0], p[1]]
    else:
        p = [p[0]] + p + [p[-1]]
    d = "M %s %s" % (n(p[1][0]), n(p[1][1]))
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0)
        d += " C %s %s %s %s %s %s" % (n(c1[0]), n(c1[1]), n(c2[0]), n(c2[1]), n(p2[0]), n(p2[1]))
    return d + (" Z" if close else "")


def lin_grad(gid, stops, x1=0, y1=0, x2=0, y2=1):
    s = "".join(
        '<stop offset="%s" stop-color="%s"%s/>' % (
            off, col, (' stop-opacity="%s"' % n(op)) if op is not None else "")
        for off, col, op in stops)
    return ('<linearGradient id="%s" x1="%s" y1="%s" x2="%s" y2="%s">%s</linearGradient>'
            % (gid, n(x1), n(y1), n(x2), n(y2), s))


def rad_grad(gid, stops, cx=0.5, cy=0.5, r=0.5):
    s = "".join(
        '<stop offset="%s" stop-color="%s"%s/>' % (
            off, col, (' stop-opacity="%s"' % n(op)) if op is not None else "")
        for off, col, op in stops)
    return '<radialGradient id="%s" cx="%s" cy="%s" r="%s">%s</radialGradient>' % (
        gid, n(cx), n(cy), n(r), s)


# ---------------------------------------------------------------------------
# ANIMATION : keyframes -> SMIL (values + keyTimes)
# ---------------------------------------------------------------------------
def kf_attr(attr, frames, begin=0, dur=None, fill="freeze", extra=""):
    """frames : [(t, valeur), ...] -> <animate> sur un attribut."""
    t0 = frames[0][0]
    t1 = frames[-1][0]
    dur = dur if dur is not None else (t1 - t0)
    if dur <= 0:
        dur = 0.001
    values = ";".join(str(v) for _t, v in frames)
    keytimes = ";".join(_fmt_kt((t - t0) / dur) for t, _v in frames)
    return ('<animate attributeName="%s" values="%s" keyTimes="%s" dur="%ss" begin="%ss" fill="%s"%s/>'
            % (attr, values, keytimes, n(dur), n(begin + t0), fill, extra))


def kf_transform(kind, frames, begin=0, fill="freeze"):
    """frames : [(t, 'args transform'), ...] pour animateTransform (translate/rotate/scale)."""
    t0 = frames[0][0]
    t1 = frames[-1][0]
    dur = max(0.001, t1 - t0)
    values = ";".join(v for _t, v in frames)
    keytimes = ";".join(_fmt_kt((t - t0) / dur) for t, _v in frames)
    return ('<animateTransform attributeName="transform" type="%s" values="%s" keyTimes="%s" '
            'dur="%ss" begin="%ss" fill="%s"/>'
            % (kind, values, keytimes, n(dur), n(begin + t0), fill))


def kf_opacity(frames, begin=0, fill="freeze"):
    return kf_attr("opacity", frames, begin, fill=fill)


def _fmt_kt(v):
    v = max(0.0, min(1.0, v))
    s = ("%.4f" % v).rstrip("0").rstrip(".")
    return s if s else "0"


def lerp_frames(keys, step=0.5, t_end=None):
    """Interpole une liste [(t, valeur)] en frames régulières (pour des mouvements doux)."""
    t_end = t_end if t_end is not None else keys[-1][0]
    out = []
    t = keys[0][0]
    while t <= t_end + 1e-6:
        for i in range(len(keys) - 1):
            a, b = keys[i], keys[i + 1]
            if a[0] <= t <= b[0]:
                k = (t - a[0]) / max(1e-6, b[0] - a[0])
                k = k * k * (3 - 2 * k)  # ease in-out
                out.append((round(t, 3), a[1] + (b[1] - a[1]) * k))
                break
        else:
            out.append((round(t, 3), keys[-1][1]))
        t += step
    return out


# ---------------------------------------------------------------------------
# ÉLÉMENTS DE DÉCOR
# ---------------------------------------------------------------------------
def sky(pid, pal, w=1920, h=1080):
    return (
        '<rect width="%s" height="%s" fill="url(#%s-sky)"/>'
        '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="url(#%s-glow)" opacity="0.85"/>'
        % (n(w), n(h), pid, 1500, 210, 420, 260, pid))


def sun(x, y, r, pal, cls="", anim=""):
    return ('<g class="sun">%s<circle cx="%s" cy="%s" r="%s" fill="%s" opacity="0.35"/>'
            '<circle cx="%s" cy="%s" r="%s" fill="%s"/>'
            '<circle cx="%s" cy="%s" r="%s" fill="%s" opacity="0.9"/></g>'
            % (anim.strip(), n(x), n(y), n(r * 2.1), pal["sun"], n(x), n(y), n(r * 1.3), pal["sun"],
               n(x), n(y), n(r), pal["sun_core"]))


def clouds(pid, t0=0, seed=0, opacity=0.9, speed=30):
    """Nuages doux qui dérivent lentement (mouvement propre, pas uniforme)."""
    out = ['<g opacity="%s">' % n(opacity)]
    specs = [(300, 140, 120), (650, 200, 80), (1200, 120, 140), (1550, 230, 95), (900, 90, 60)]
    for i, (x, y, r) in enumerate(specs):
        dx = speed * (0.6 + 0.25 * i)
        out.append(
            '<g><animateTransform attributeName="transform" type="translate" '
            'values="0 0;%s 0;0 0" dur="%ss" begin="%ss" repeatCount="indefinite"/>'
            '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#ffffff" opacity="0.55"/>'
            '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#ffffff" opacity="0.45"/>'
            '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#ffffff" opacity="0.5"/></g>'
            % (n(dx), n(70 + i * 13), n(t0 + i * 1.7), n(x), n(y), n(r), n(r * 0.42),
               n(x + r * 0.7), n(y - r * 0.15), n(r * 0.7), n(r * 0.3),
               n(x - r * 0.6), n(y + r * 0.08), n(r * 0.55), n(r * 0.25)))
    out.append("</g>")
    return "".join(out)


def hills(pal, y=620):
    return (
        '<path d="%s" fill="%s"/>' % (smooth_d([(-100, y + 120), (300, y - 40), (700, y + 60),
                                                (1100, y - 70), (1500, y + 40), (2020, y - 30),
                                                (2020, 1100), (-100, 1100)]), pal["hill_far"]) +
        '<path d="%s" fill="%s" opacity="0.95"/>' % (smooth_d([(-100, y + 190), (350, y + 90),
                                                               (800, y + 170), (1250, y + 70),
                                                               (1650, y + 150), (2020, y + 100),
                                                               (2020, 1100), (-100, 1100)]), pal["hill_mid"]) +
        '<path d="%s" fill="%s"/>' % (path_d([(-50, y + 250), (1970, y + 230), (1970, 1090), (-50, 1090)]),
                                      pal["ground"]))


def tree(uid, x, y, s, pal, kind="round", t0=0, sway=1.0, winter=0.0, blossom=1.0):
    """Arbre vectoriel : tronc courbé + houppier en plusieurs masses + feuilles qui frémissent."""
    trunk = ('<path d="M %s %s C %s %s %s %s %s %s L %s %s C %s %s %s %s %s %s Z" fill="#5a3f2c"/>'
             % (n(x - 14 * s), n(y), n(x - 20 * s), n(y - 90 * s), n(x - 8 * s), n(y - 150 * s),
                n(x - 4 * s), n(y - 210 * s), n(x + 10 * s), n(y - 210 * s),
                n(x + 12 * s), n(y - 150 * s), n(x + 10 * s), n(y - 90 * s), n(x + 16 * s), n(y)))
    branches = ('<path d="M %s %s Q %s %s %s %s" stroke="#5a3f2c" stroke-width="%s" fill="none" stroke-linecap="round"/>'
                '<path d="M %s %s Q %s %s %s %s" stroke="#5a3f2c" stroke-width="%s" fill="none" stroke-linecap="round"/>'
                % (n(x), n(y - 150 * s), n(x - 60 * s), n(y - 220 * s), n(x - 120 * s), n(y - 240 * s), n(9 * s),
                   n(x), n(y - 170 * s), n(x + 55 * s), n(y - 230 * s), n(x + 110 * s), n(y - 250 * s), n(8 * s)))
    crown = []
    masses = [(-110, -250, 92), (0, -300, 110), (105, -255, 96), (-55, -330, 80),
              (60, -335, 76), (0, -230, 88)]
    for i, (dx, dy, r) in enumerate(masses):
        col = pal["tree_mid"] if i % 2 else pal["tree_dark"]
        if winter > 0.5:
            col = pal["tree_light"] if i % 2 else pal["tree_mid"]
        crown.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>'
                     % (n(x + dx * s), n(y + dy * s), n(r * s * 0.86), col))
    light = []
    for i, (dx, dy, r) in enumerate([(-90, -280, 52), (20, -340, 60), (95, -285, 48)]):
        if winter > 0.5:
            light.append('<circle cx="%s" cy="%s" r="%s" fill="#ffffff" opacity="0.75"/>'
                         % (n(x + dx * s), n(y + dy * s), n(r * s * 0.8)))
        elif blossom > 0.5:
            light.append('<circle cx="%s" cy="%s" r="%s" fill="%s" opacity="0.85"/>'
                         % (n(x + dx * s), n(y + dy * s), n(r * s * 0.62), pal["blossom"]))
        else:
            light.append('<circle cx="%s" cy="%s" r="%s" fill="%s" opacity="0.8"/>'
                         % (n(x + dx * s), n(y + dy * s), n(r * s * 0.66), pal["tree_light"]))
    leaves = []
    for i in range(7):
        ang = i * 0.9
        lx, ly = x + math.cos(ang) * 130 * s, y - 260 * s + math.sin(ang) * 70 * s
        if winter > 0.5:
            col = "#ffffff"
        else:
            col = pal["tree_light"] if i % 2 else pal["tree_mid"]
        leaves.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" opacity="0.9">'
                      '<animateTransform attributeName="transform" type="rotate" '
                      'values="0 %s %s;%s %s %s;0 %s %s" dur="%ss" begin="%ss" repeatCount="indefinite"/></ellipse>'
                      % (n(lx), n(ly), n(13 * s), n(7 * s), col, n(lx), n(ly),
                         n(8 * sway), n(lx), n(ly), n(lx), n(ly), n(4.2 + i * 0.6), n(t0 + i * 0.4)))
    return ('<g class="tree" id="tree-%s">%s%s%s%s%s</g>'
            % (uid, trunk, branches, "".join(crown), "".join(light), "".join(leaves)))


def flower(x, y, s, color, t0=0, center="#ffd166"):
    """Fleur : tige, deux feuilles, cinq pétales qui frémissent."""
    petals = "".join(
        '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" transform="rotate(%s %s %s)"/>'
        % (n(x), n(y - 7 * s), n(5.5 * s), n(8 * s), color, a, n(x), n(y))
        for a in (0, 72, 144, 216, 288))
    out = ['<g class="flower">']
    out.append('<animateTransform attributeName="transform" type="rotate" values="-3 %s %s;3 %s %s;-3 %s %s" '
               'dur="%ss" begin="%ss" repeatCount="indefinite"/>'
               % (n(x), n(y), n(x), n(y), n(x), n(y), n(3.4 + s), n(t0)))
    out.append('<path d="M %s %s Q %s %s %s %s" stroke="#4a7d42" stroke-width="%s" fill="none"/>'
               % (n(x), n(y + 26 * s), n(x - 4 * s), n(y + 14 * s), n(x), n(y), n(2.2 * s)))
    out.append('<path d="M %s %s q %s %s %s %s q %s %s %s %s Z" fill="#4a7d42"/>'
               % (n(x), n(y + 14 * s), n(-8 * s), n(4 * s), n(-2 * s), n(10 * s),
                  n(8 * s), n(4 * s), n(2 * s), n(-2 * s)))
    out.append(petals)
    out.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (n(x), n(y), n(4 * s), center))
    out.append("</g>")
    return "".join(out)


def grass_tufts(pal, count=46, seed=7, y0=880, y1=1050, t0=0):
    rnd = _rng(seed)
    out = []
    for i in range(count):
        x = rnd() * 1980 - 30
        y = y0 + rnd() * (y1 - y0)
        h = 18 + rnd() * 34
        lean = (rnd() - 0.5) * 16
        col = pal["ground_light"] if i % 3 else pal["tree_light"]
        out.append('<path d="M %s %s Q %s %s %s %s" stroke="%s" stroke-width="2.4" fill="none" '
                   'stroke-linecap="round" opacity="0.85">'
                   '<animate attributeName="d" values="M %s %s Q %s %s %s %s;M %s %s Q %s %s %s %s;M %s %s Q %s %s %s %s" '
                   'dur="%ss" begin="%ss" repeatCount="indefinite"/></path>'
                   % (n(x), n(y), n(x + lean), n(y - h * 0.6), n(x + lean * 1.6), n(y - h), col,
                      n(x), n(y), n(x + lean), n(y - h * 0.6), n(x + lean * 1.6), n(y - h),
                      n(x), n(y), n(x + lean + 5), n(y - h * 0.6), n(x + lean * 1.6 + 8), n(y - h),
                      n(x), n(y), n(x + lean), n(y - h * 0.6), n(x + lean * 1.6), n(y - h),
                      n(2.4 + (i % 5) * 0.4), n(t0 + (i % 7) * 0.3)))
    return "".join(out)


def butterflies(count=5, seed=3, t0=0, area=(200, 1600, 300, 700)):
    rnd = _rng(seed)
    x0, x1, y0, y1 = area
    out = []
    for i in range(count):
        x = x0 + rnd() * (x1 - x0)
        y = y0 + rnd() * (y1 - y0)
        col = ["#ffb347", "#ff8fa3", "#c9a0ff", "#ffd166", "#8fd3ff"][i % 5]
        dx = (rnd() - 0.5) * 500
        dy = (rnd() - 0.5) * 240
        d = 7 + rnd() * 4
        out.append(
            '<g><animateMotion dur="%ss" begin="%ss" repeatCount="indefinite" path="M %s %s q %s %s %s %s q %s %s %s %s"/>'
            '<g><animateTransform attributeName="transform" type="scale" values="1 1;1 0.45;1 1" dur="0.28s" repeatCount="indefinite"/>'
            '<ellipse cx="-3" cy="0" rx="4" ry="7" fill="%s" opacity="0.95"/>'
            '<ellipse cx="3" cy="0" rx="4" ry="7" fill="%s" opacity="0.95"/></g></g>'
            % (n(d), n(t0 + i * 1.3), n(x), n(y), n(dx * 0.5), n(dy), n(dx), n(0),
               n(-dx * 0.4), n(dy * 0.6), n(-dx), n(0), col, col))
    return "".join(out)


def birds_flying(count=6, seed=11, t0=0, y=260):
    rnd = _rng(seed)
    out = []
    for i in range(count):
        x = 200 + rnd() * 1400
        yy = y + rnd() * 160
        dur = 14 + rnd() * 8
        out.append(
            '<g><animateMotion dur="%ss" begin="%ss" repeatCount="indefinite" '
            'path="M %s %s q 260 -40 520 -10 q 260 30 520 -20"/>'
            '<g><animateTransform attributeName="transform" type="scale" values="1 1;1 0.55;1 1" dur="0.5s" repeatCount="indefinite"/>'
            '<path d="M -12 0 Q -6 -7 0 0 Q 6 -7 12 0" stroke="#3a3a44" stroke-width="2.4" fill="none" stroke-linecap="round"/></g></g>'
            % (n(dur), n(t0 + i * 0.9), n(x), n(yy)))
    return "".join(out)


def fountain(x, y, s, pal, t0=0):
    """Fontaine : bassin de pierre, colonne, jets animés et ondulations."""
    water = []
    for i in range(3):
        water.append(
            '<path d="M %s %s q %s %s 0 %s" stroke="%s" stroke-width="%s" fill="none" opacity="0.8">'
            '<animate attributeName="d" values="M %s %s q %s %s 0 %s;M %s %s q %s %s 0 %s;M %s %s q %s %s 0 %s" '
            'dur="%ss" begin="%ss" repeatCount="indefinite"/></path>'
            % (n(x), n(y - 70 * s), n(-20 * s - i * 6 * s), n(-30 * s), n(-40 * s), pal["water"], n(3 * s),
               n(x), n(y - 70 * s), n(-20 * s - i * 6 * s), n(-30 * s), n(-40 * s),
               n(x), n(y - 70 * s), n(-16 * s - i * 5 * s), n(-36 * s), n(-46 * s),
               n(x), n(y - 70 * s), n(-20 * s - i * 6 * s), n(-30 * s), n(-40 * s),
               n(1.6 + i * 0.3), n(t0 + i * 0.25)))
        water.append(
            '<path d="M %s %s q %s %s 0 %s" stroke="%s" stroke-width="%s" fill="none" opacity="0.7">'
            '<animate attributeName="d" values="M %s %s q %s %s 0 %s;M %s %s q %s %s 0 %s;M %s %s q %s %s 0 %s" '
            'dur="%ss" begin="%ss" repeatCount="indefinite"/></path>'
            % (n(x), n(y - 70 * s), n(20 * s + i * 6 * s), n(-30 * s), n(-40 * s), pal["water"], n(3 * s),
               n(x), n(y - 70 * s), n(20 * s + i * 6 * s), n(-30 * s), n(-40 * s),
               n(x), n(y - 70 * s), n(16 * s + i * 5 * s), n(-36 * s), n(-46 * s),
               n(x), n(y - 70 * s), n(20 * s + i * 6 * s), n(-30 * s), n(-40 * s),
               n(1.8 + i * 0.25), n(t0 + i * 0.2)))
    ripples = "".join(
        '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="none" stroke="#ffffff" stroke-width="1.6" opacity="0">'
        '<animate attributeName="rx" values="%s;%s" dur="3s" begin="%ss" repeatCount="indefinite"/>'
        '<animate attributeName="opacity" values="0.6;0" dur="3s" begin="%ss" repeatCount="indefinite"/>'
        '<animate attributeName="ry" values="%s;%s" dur="3s" begin="%ss" repeatCount="indefinite"/></ellipse>'
        % (n(x), n(y + 26 * s), n(10 * s), n(4 * s), n(10 * s), n(60 * s), n(t0 + i), n(t0 + i),
           n(4 * s), n(22 * s), n(t0 + i))
        for i in range(3))
    return ('<g class="fountain">'
            '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" opacity="0.55"/>'
            '<path d="M %s %s q %s %s %s %s l 0 %s q %s %s %s %s Z" fill="%s"/>'
            '<path d="M %s %s q %s %s %s %s l 0 %s q %s %s %s %s Z" fill="%s"/>'
            '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" opacity="0.9"/>'
            '<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"/>'
            '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"/>'
            '<circle cx="%s" cy="%s" r="%s" fill="%s"/>%s%s</g>'
            % (n(x), n(y + 34 * s), n(150 * s), n(26 * s), pal["shadow"],
               n(x - 150 * s), n(y), n(20 * s), n(30 * s), n(150 * s), n(10 * s), n(34 * s),
               n(-20 * s), n(6 * s), n(-150 * s), n(-10 * s), pal["stone_dark"],
               n(x - 120 * s), n(y - 14 * s), n(16 * s), n(22 * s), n(120 * s), n(8 * s), n(26 * s),
               n(-16 * s), n(5 * s), n(-120 * s), n(-8 * s), pal["stone"],
               n(x), n(y + 2 * s), n(130 * s), n(16 * s), pal["water"],
               n(x - 14 * s), n(y - 90 * s), n(28 * s), n(90 * s), n(6 * s), pal["stone"],
               n(x), n(y - 92 * s), n(38 * s), n(10 * s), pal["stone"],
               n(x), n(y - 100 * s), n(9 * s), pal["stone_dark"], "".join(water), ripples))


def wall_bricks(x, y, w, h, pal, brick_w=64, brick_h=30, opacity=1.0, mortar="#6f6656"):
    """Muraille en pierres irrégulières (chaque brique légèrement différente)."""
    rnd = _rng(int(x + y + w))
    out = ['<g opacity="%s">' % n(opacity)]
    rows = int(h / brick_h) + 1
    for r in range(rows):
        offset = (brick_w / 2) if r % 2 else 0
        cols = int(w / brick_w) + 2
        for c in range(cols):
            bx = x - offset + c * brick_w
            by = y + r * brick_h
            bw = brick_w - 4 + (rnd() - 0.5) * 8
            bh = brick_h - 4 + (rnd() - 0.5) * 4
            if bx + bw < x or bx > x + w:
                continue
            shade = rnd()
            col = pal["wall"] if shade > 0.35 else pal["wall_dark"]
            out.append('<rect x="%s" y="%s" width="%s" height="%s" rx="3" fill="%s"/>'
                       % (n(bx), n(by), n(bw), n(bh), col))
    out.append('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="%s" stroke-width="1" opacity="0.4"/>'
               % (n(x), n(y), n(w), n(h), mortar))
    out.append("</g>")
    return "".join(out)


def castle(x, y, s, pal, t0=0):
    """Le château d'Oran : tours, toit, fenêtres, mur de pierre."""
    out = ['<g class="castle">']
    out.append('<path d="M %s %s L %s %s L %s %s L %s %s Z" fill="%s"/>' % (
        n(x - 150 * s), n(y), n(x - 150 * s), n(y - 260 * s),
        n(x + 150 * s), n(y - 260 * s), n(x + 150 * s), n(y), pal["castle"]))
    out.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (
        n(x - 150 * s), n(y - 260 * s), n(300 * s), n(260 * s), pal["castle_dark"]))
    out.append('<path d="M %s %s L %s %s L %s %s Z" fill="%s"/>' % (
        n(x - 170 * s), n(y - 260 * s), n(x), n(y - 360 * s), n(x + 170 * s), n(y - 260 * s), pal["roof"]))
    out.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (
        n(x - 215 * s), n(y - 120 * s), n(70 * s), n(240 * s), pal["castle"]))
    out.append('<path d="M %s %s L %s %s L %s %s Z" fill="%s"/>' % (
        n(x - 235 * s), n(y - 120 * s), n(x - 180 * s), n(y - 200 * s), n(x - 125 * s), n(y - 120 * s), pal["roof"]))
    for fx, fy in ((x - 195 * s, y - 40 * s), (x + 36 * s, y - 190 * s)):
        out.append('<rect x="%s" y="%s" width="%s" height="%s" rx="4" fill="#3d4a5a" opacity="0.9"/>'
                   % (n(fx), n(fy), n(34 * s), n(46 * s)))
    out.append('<rect x="%s" y="%s" width="%s" height="%s" rx="6" fill="#4a3a2e"/>'
               % (n(x - 26 * s), n(y - 42 * s), n(52 * s), n(42 * s)))
    out.append('<circle cx="%s" cy="%s" r="%s" fill="%s" opacity="0.9">'
               '<animate attributeName="opacity" values="0.5;0.9;0.5" dur="5s" begin="%ss" repeatCount="indefinite"/>'
               '</circle>' % (n(x), n(y - 200 * s), n(9 * s), "#ffd98a", n(t0)))
    out.append("</g>")
    return "".join(out)


def gate(x, y, s, pal, open_anim=None):
    """Grande grille en fer forgé."""
    bars = "".join(
        '<path d="M %s %s L %s %s" stroke="#3d3a36" stroke-width="%s"/>'
        '<circle cx="%s" cy="%s" r="%s" fill="#3d3a36"/>'
        % (n(x - 130 * s + i * 26 * s), n(y), n(x - 130 * s + i * 26 * s), n(y - 150 * s), n(5 * s),
           n(x - 130 * s + i * 26 * s), n(y - 158 * s), n(5 * s))
        for i in range(11))
    return ('<g class="gate">'
            '<rect x="%s" y="%s" width="%s" height="%s" rx="6" fill="#3d3a36"/>'
            '<rect x="%s" y="%s" width="%s" height="%s" rx="6" fill="#3d3a36"/>%s'
            '<path d="M %s %s q %s %s %s %s" stroke="#3d3a36" stroke-width="%s" fill="none"/>'
            '</g>'
            % (n(x - 150 * s), n(y - 160 * s), n(300 * s), n(10 * s),
               n(x - 150 * s), n(y - 20 * s), n(300 * s), n(10 * s), bars,
               n(x - 130 * s), n(y - 150 * s), n(60 * s), n(-50 * s), n(120 * s), n(0), n(4 * s)))


def sign_post(x, y, s, pal, text="ACCÈS INTERDIT"):
    return ('<g class="sign">'
            '<rect x="%s" y="%s" width="%s" height="%s" fill="#5a4632"/>'
            '<rect x="%s" y="%s" width="%s" height="%s" rx="6" fill="#d9c8a4" stroke="#5a4632" stroke-width="4"/>'
            '<text x="%s" y="%s" font-family="Georgia, serif" font-size="%s" font-weight="bold" '
            'fill="#5a4632" text-anchor="middle">%s</text></g>'
            % (n(x - 6 * s), n(y), n(12 * s), n(120 * s),
               n(x - 130 * s), n(y - 46 * s), n(260 * s), n(58 * s),
               n(x), n(y - 8 * s), n(26 * s), text))


def snowflakes(count=40, seed=5, t0=0, area_w=1920, area_h=1080):
    rnd = _rng(seed)
    out = []
    for i in range(count):
        x = rnd() * area_w
        d = 6 + rnd() * 10
        r = 1.6 + rnd() * 2.8
        op = 0.4 + rnd() * 0.5
        drift = (rnd() - 0.5) * 120
        out.append('<circle cx="%s" cy="%s" r="%s" fill="#ffffff" opacity="%s">'
                   '<animateMotion dur="%ss" begin="%ss" repeatCount="indefinite" '
                   'path="M 0 0 q %s 300 %s 1160"/></circle>'
                   % (n(x), n(-40), n(r), n(op), n(d), n(t0 + rnd() * d), n(drift), n(drift)))
    return "".join(out)


def petals(count=26, seed=9, t0=0, color="#ffd0e0"):
    rnd = _rng(seed)
    out = []
    for i in range(count):
        x = rnd() * 1900
        d = 7 + rnd() * 9
        out.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" opacity="%s">'
                   '<animateMotion dur="%ss" begin="%ss" repeatCount="indefinite" path="M 0 0 q %s 400 %s 1180"/>'
                   '</ellipse>'
                   % (n(x), n(-30), n(5), n(3), color, n(0.5 + rnd() * 0.4), n(d), n(t0 + rnd() * d),
                      n((rnd() - 0.5) * 220), n((rnd() - 0.5) * 160)))
    return "".join(out)


def leaves_fall(count=14, seed=9, t0=0, color="#c9a04a"):
    """Feuilles qui tombent en tournoyant, chacune à son rythme."""
    rnd = _rng(seed)
    out = []
    for i in range(count):
        x = rnd() * 1900
        d = 6 + rnd() * 8
        out.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" opacity="%s">'
                   '<animateMotion dur="%ss" begin="%ss" repeatCount="indefinite" path="M 0 0 q %s 380 %s 1180"/>'
                   '<animateTransform attributeName="transform" type="rotate" values="0;360" dur="%ss" repeatCount="indefinite"/></ellipse>'
                   % (n(x), n(-20), n(7), n(3.4), color, n(0.55 + rnd() * 0.4), n(d), n(t0 + rnd() * d),
                      n((rnd() - 0.5) * 260), n((rnd() - 0.5) * 200), n(2 + rnd() * 3)))
    return "".join(out)


def spirit_frost(x, y, s, t0=0):
    """Le Gel : silhouette élégante bleutée, cristaux et particules."""
    out = ['<g class="spirit-frost">']
    # silhouette : M .. C .. L .. C .. Z  (17 valeurs dont le begin)
    out.append('<path d="M %s %s C %s %s %s %s %s %s L %s %s C %s %s %s %s %s %s Z" fill="url(#grad-frost)" opacity="0.85">'
               '<animateTransform attributeName="transform" type="translate" values="0 0;0 -18;0 0" dur="6s" begin="%ss" '
               'repeatCount="indefinite"/></path>'
               % (n(x - 60 * s), n(y),
                  n(x - 90 * s), n(y - 120 * s), n(x - 40 * s), n(y - 260 * s), n(x), n(y - 200 * s),
                  n(x + 40 * s), n(y - 260 * s),
                  n(x + 90 * s), n(y - 120 * s), n(x + 60 * s), n(y - 40 * s), n(x + 60 * s), n(y),
                  n(t0)))
    out.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#eaf6ff" opacity="0.9"/>'
               % (n(x), n(y - 262 * s), n(22 * s), n(26 * s)))
    for i, (dx, dy) in enumerate([(-40, -180), (30, -220), (60, -140), (-70, -110), (10, -260)]):
        out.append('<path d="M %s %s l %s %s l %s %s l %s %s" stroke="#cfeaff" stroke-width="%s" fill="none" opacity="0.8">'
                   '<animate attributeName="opacity" values="0.3;0.9;0.3" dur="%ss" begin="%ss" repeatCount="indefinite"/></path>'
                   % (n(x + dx * s), n(y + dy * s), n(10 * s), n(-12 * s), n(0), n(24 * s), n(-10 * s), n(-12 * s),
                      n(1.8 * s), n(2.5 + i * 0.4), n(t0 + i * 0.3)))
    out.append("</g>")
    return "".join(out)


def spirit_wind(x, y, s, t0=0):
    """Le Vent du Nord : forme aérienne translucide de tissu et de fumée."""
    out = ['<g class="spirit-wind">']
    out.append('<path d="M %s %s C %s %s %s %s %s %s C %s %s %s %s %s %s Z" fill="url(#grad-wind)" opacity="0.7"/>'
               % (n(x), n(y), n(x - 70 * s), n(y - 140 * s), n(x - 30 * s), n(y - 300 * s),
                  n(x + 20 * s), n(y - 260 * s), n(x + 70 * s), n(y - 180 * s),
                  n(x + 60 * s), n(y - 40 * s), n(x), n(y)))
    for i in range(5):
        y0 = y - i * 26 * s
        a = "M %s %s C %s %s %s %s %s %s" % (
            n(x), n(y0), n(x + 60 * s), n(y - 60 * s - i * 20 * s),
            n(x + 150 * s), n(y - 20 * s - i * 30 * s), n(x + 220 * s), n(y - 80 * s - i * 24 * s))
        b = "M %s %s C %s %s %s %s %s %s" % (
            n(x), n(y0), n(x + 70 * s), n(y - 30 * s - i * 20 * s),
            n(x + 160 * s), n(y - 70 * s - i * 30 * s), n(x + 230 * s), n(y - 30 * s - i * 24 * s))
        out.append('<path d="%s" stroke="#dcecff" stroke-width="%s" fill="none" opacity="0.5" stroke-linecap="round">'
                   '<animate attributeName="d" values="%s;%s;%s" dur="%ss" begin="%ss" repeatCount="indefinite"/></path>'
                   % (a, n(3 * s), a, b, a, n(5 + i), n(t0 + i * 0.4)))
    out.append("</g>")
    return "".join(out)


def _rng(seed):
    """Petit générateur déterministe (LCG) : même décor à chaque compilation."""
    state = [seed * 7919 + 17]

    def rnd():
        state[0] = (state[0] * 1103515245 + 12345) & 0x7FFFFFFF
        return state[0] / float(0x7FFFFFFF)
    return rnd
