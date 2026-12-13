# -*- coding: utf-8 -*-
"""
Les neuf séquences du film, en SVG animé (SMIL).

Chaque scène est une fonction qui produit le contenu d'un SVG 1920x1080.
Le temps est "local" à la scène : le film assemble les scènes en décalant
leurs animations sur la durée totale.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import svg_art as A
import characters as C
from script import SCENES

W, H = 1920, 1080
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_manifest():
    p = os.path.join(ROOT, "audio", "voice_manifest.json")
    with open(p, encoding="utf-8") as f:
        return json.load(f)["lines"]


MANIFEST = load_manifest()


def lines_for(scene, char, start):
    """Répliques d'un personnage dans une scène, en temps local."""
    out = []
    for ln in MANIFEST:
        if ln["scene"] == scene and ln["character"] == char:
            out.append({"text": ln["text"], "start": ln["start"] - start,
                        "duration": ln["duration"], "emotion": ln["emotion"],
                        "kind": ln["kind"]})
    return out


def any_line(scene, start):
    return [{"text": ln["text"], "start": ln["start"] - start, "duration": ln["duration"],
             "emotion": ln["emotion"], "kind": ln["kind"]}
            for ln in MANIFEST if ln["scene"] == scene]


def n(v):
    return A.n(v)


def A_fmt(v):
    """Fraction (0..1) courte et stable pour les keyTimes."""
    v = max(0.0, min(1.0, v))
    out = ("%.6f" % v).rstrip("0").rstrip(".")
    return out or "0"


def cam(frames, begin=0.0):
    """Mouvement de caméra : [(t, tx, ty, zoom)] -> animate sur transform.
    t est en temps absolu du film, begin le décale au temps local de la scène."""
    shifted = [(t - begin, tx, ty, z) for t, tx, ty, z in frames]
    t0, t1 = shifted[0][0], shifted[-1][0]
    dur = max(0.001, t1 - t0)
    values = ";".join("translate(%s,%s) scale(%s)" % (n(tx), n(ty), n(z)) for _t, tx, ty, z in shifted)
    keytimes = ";".join(A._fmt_kt((t - t0) / dur) for t, _a, _b, _c in shifted)
    return ('<animate attributeName="transform" values="%s" keyTimes="%s" dur="%ss" begin="%ss" fill="freeze"/>'
            % (values, keytimes, n(dur), n(t0)))


def fade(uid, start, dur, from_op=1.0, to_op=0.0, begin=0.0):
    return ('<rect id="%s" width="1920" height="1080" fill="#000000" opacity="%s">'
            '<animate attributeName="opacity" values="%s;%s" keyTimes="0;1" dur="%ss" begin="%ss" fill="freeze"/>'
            '</rect>' % (uid, n(from_op), n(from_op), n(to_op), n(dur), n(begin)))


# ---------------------------------------------------------------------------
# SQUELETTE DE SCÈNE
# ---------------------------------------------------------------------------
def defs_for(pid, pal):
    d = [A.lin_grad("%s-sky" % pid, [(0, pal["sky_top"], None), (0.55, pal["sky_mid"], None),
                                    (1, pal["sky_low"], None)]),
         A.rad_grad("%s-glow" % pid, [(0, pal["glow"], 0.9), (1, pal["glow"], 0)]),
         A.lin_grad("%s-ground" % pid, [(0, pal["ground"], None), (1, pal["ground_light"], None)]),
         A.lin_grad("%s-water" % pid, [(0, "#ffffff", 0.8), (1, pal["water"], None)]),
         A.lin_grad("grad-frost", [(0, "#eaf6ff", 0.95), (1, "#9cc8e8", 0.45)]),
         A.lin_grad("grad-wind", [(0, "#ffffff", 0.85), (1, "#c8dcf0", 0.15)]),
         A.rad_grad("grad-vignette", [(0.6, "#000000", 0), (1, "#000000", 0.45)], r=0.75)]
    return "".join(d)


def scene_svg(num, start, end, pid, pal, body, tb, defs_extra=""):
    """Document SVG autonome ; tb=0 pour le film, start pour une lecture isolée."""
    dur = end - start
    begin = max(0.0, start - tb)
    t_in = min(0.05, 1.0 / max(dur, 1.0))
    t_out = max(t_in, (dur - 1.0) / dur)
    fade_in = ('<rect width="1920" height="1080" fill="#000000" opacity="0">'
               '<animate attributeName="opacity" values="1;0;0;1" keyTimes="0;%s;%s;1" '
               'dur="%ss" begin="%ss" fill="freeze"/></rect>'
               % (A_fmt(t_in), A_fmt(t_out), n(dur), n(begin)))
    vignette = ('<rect width="1920" height="1080" fill="url(#grad-vignette)" pointer-events="none"/>')
    content = (
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'id="%s" width="1920" height="1080" viewBox="0 0 1920 1080" preserveAspectRatio="xMidYMid slice" '
        'data-scene="%s" data-start="%s" data-end="%s">'
        '<title>Scène %s</title><defs>%s%s</defs>%s%s%s</svg>'
        % (pid, num, n(start), n(end), num, defs_for(pid, pal), defs_extra, body, vignette, fade_in))
    return content


# ---------------------------------------------------------------------------
# SCÈNE 1 -- LE JARDIN MERVEILLEUX (0 -> 45)
# ---------------------------------------------------------------------------
def scene1(tb):
    num, _title, start, end = SCENES[0]
    pal = A.PALETTES["spring"]
    pid = "s1"
    L = lambda ch: lines_for(num, ch, start)  # noqa: E731
    mila = L("MILA")
    body = ['<g id="s1-cam-world">', cam([(0, 60, -40, 1.16), (10, 20, -10, 1.10), (22, -90, 25, 1.04),
                                          (32, -260, 40, 1.10), (45, -420, 10, 1.16)], 0 - tb)]
    body.append(A.sky(pid, pal))
    body.append(A.sun(1520, 200, 70, pal, anim='<animate attributeName="opacity" values="0.8;1;0.85" dur="9s" repeatCount="indefinite"/>'))
    body.append(A.clouds(pid, t0=0, opacity=0.8))
    body.append(A.hills(pal, 640))
    body.append('<path d="%s" fill="url(#%s-ground)" opacity="0.9"/>'
                % (A.path_d([(-50, 880), (1970, 860), (1970, 1095), (-50, 1095)]), pid))
    # château lointain
    body.append('<g opacity="0.9">%s</g>' % A.castle(1620, 760, 0.72, pal, t0=0))
    # arbres en plusieurs plans de profondeur
    for i, (x, y, s, w) in enumerate([(120, 860, 0.62, 0.0), (1880, 880, 0.66, 0.0),
                                     (420, 900, 1.0, 0.0), (1180, 940, 1.15, 0.0),
                                     (760, 910, 0.9, 0.0), (1660, 960, 1.3, 0.0)]):
        body.append(A.tree("%d" % i, x, y, s, pal, t0=i * 0.7, sway=1.0 + i * 0.2))
    body.append(A.gate(260, 940, 1.15, pal))
    body.append(A.fountain(1360, 900, 1.25, pal, t0=0))
    body.append(A.grass_tufts(pal, count=54, seed=7, y0=900, y1=1055))
    flowers = ""
    for i in range(26):
        fx = 60 + (i * 137) % 1800
        fy = 940 + (i * 53) % 100
        col = ["#ff8fa3", "#ffd166", "#c9a0ff", "#ffb347", "#8fd3ff"][i % 5]
        flowers += A.flower(fx, fy, 0.8 + (i % 3) * 0.25, col, t0=i * 0.3)
    body.append(flowers)
    body.append(A.butterflies(6, seed=3, t0=1))
    body.append(A.birds_flying(7, seed=11, t0=2, y=300))
    # enfants qui courent et jouent
    body.append(C.char_mila("s1-mila", 620, 1010, 1.5, "playful", mila, t0=0, facing=1,
                            walk=(0 - tb, 6)))
    body.append(C.char_nilo("s1-nilo", 900, 1030, 1.5, "happy",
                            [{"text": "", "start": -100, "duration": 0.1, "emotion": "happy"}], t0=1, walk=(2 - tb, 5)))
    body.append(C.char_mila("s1-child2", 1150, 1020, 1.25, "joyful",
                            [{"text": "", "start": -100, "duration": 0.1, "emotion": "joyful"}], t0=2, walk=(1 - tb, 4.5)))
    body.append(C.char_nilo("s1-child3", 380, 1035, 1.2, "playful",
                            [{"text": "", "start": -100, "duration": 0.1, "emotion": "playful"}], t0=3, walk=(3 - tb, 5.5)))
    body.append(A.petals(22, seed=4, t0=0, color=pal["blossom"]))
    body.append("</g>")
    return scene_svg(num, start, end, pid, pal, "".join(body), tb)


# ---------------------------------------------------------------------------
# SCÈNE 2 -- LE RETOUR D'ORAN (45 -> 90)
# ---------------------------------------------------------------------------
def scene2(tb):
    num, _title, start, end = SCENES[1]
    pal = A.PALETTES["tense"]
    pid = "s2"
    L = lambda ch: lines_for(num, ch, start)  # noqa: E731
    oran, mila = L("ORAN"), L("MILA")
    body = ['<g id="s2-cam-world">',
            cam([(0, 0, 0, 1.0), (8, -40, 10, 1.05), (20, 60, -10, 1.0), (32, 120, 0, 1.08),
                 (40, 300, -60, 1.6), (45, 380, -90, 2.1)], 0 - tb)]
    body.append(A.sky(pid, pal))
    body.append(A.sun(1500, 220, 62, pal))
    body.append(A.clouds(pid, t0=0, opacity=0.75, speed=22))
    body.append(A.hills(pal, 640))
    body.append('<path d="%s" fill="url(#%s-ground)" opacity="0.9"/>'
                % (A.path_d([(-50, 880), (1970, 860), (1970, 1095), (-50, 1095)]), pid))
    body.append('<g opacity="0.95">%s</g>' % A.castle(1700, 770, 0.9, pal, t0=0))
    for i, (x, y, s) in enumerate([(180, 870, 0.7), (520, 910, 1.05), (1240, 950, 1.2),
                                  (860, 920, 0.92), (1740, 970, 1.25)]):
        body.append(A.tree("b%d" % i, x, y, s, pal, t0=i * 0.6))
    # grille au premier plan gauche
    body.append(A.gate(300, 960, 1.3, pal))
    body.append(A.grass_tufts(pal, count=40, seed=12, y0=920, y1=1055))
    flowers = "".join(A.flower(80 + (i * 173) % 1780, 950 + (i * 61) % 80, 0.75 + (i % 3) * 0.2,
                              ["#ff8fa3", "#ffd166", "#c9a0ff", "#ffb347"][i % 4], t0=i * 0.25)
                      for i in range(18))
    body.append(flowers)
    # enfants qui jouent puis s'arrêtent net
    body.append(C.char_mila("s2-mila", 700, 1015, 1.45, "brave", mila, t0=0, walk=(0 - tb, 4)))
    body.append(C.char_nilo("s2-nilo", 960, 1030, 1.45, "curious",
                            [{"text": "", "start": -100, "duration": 0.1, "emotion": "curious"}], t0=1,
                            walk=(1 - tb, 4)))
    # Oran entre par la grille et avance lentement
    body.append(C.char_oran("s2-oran", 330, 1020, 1.35, "stern", oran, t0=1.5, facing=1,
                            walk=(2 - tb, 12)))
    body.append(A.leaves_fall(14, seed=6, t0=2))
    body.append("</g>")
    return scene_svg(num, start, end, pid, pal, "".join(body), tb)


# ---------------------------------------------------------------------------
# SCÈNE 3 -- LA MURAILLE (90 -> 130)
# ---------------------------------------------------------------------------
def scene3(tb):
    num, _title, start, end = SCENES[2]
    pal = A.PALETTES["build"]
    pid = "s3"
    nar = [{"text": ln["text"], "start": ln["start"] - start, "duration": ln["duration"],
            "emotion": ln["emotion"]} for ln in MANIFEST if ln["scene"] == num and ln["character"] == "NARRATEUR"]
    body = ['<g id="s3-cam-world">',
            cam([(0, -300, -20, 1.12), (10, -120, 0, 1.06), (22, 120, 10, 1.02), (32, 340, -20, 1.10),
                 (40, 480, -40, 1.22)], 0 - tb)]
    body.append(A.sky(pid, pal))
    body.append(A.sun(1480, 240, 54, pal, anim='<animate attributeName="opacity" values="0.9;0.5;0.8" dur="8s" repeatCount="indefinite"/>'))
    body.append(A.clouds(pid, t0=0, opacity=0.9, speed=40))
    body.append(A.hills(pal, 640))
    body.append('<path d="%s" fill="url(#%s-ground)" opacity="0.9"/>'
                % (A.path_d([(-50, 880), (1970, 860), (1970, 1095), (-50, 1095)]), pid))
    body.append('<g opacity="0.95">%s</g>' % A.castle(1660, 780, 0.95, pal, t0=0))
    for i, (x, y, s) in enumerate([(140, 880, 0.8), (1180, 960, 1.2), (1740, 980, 1.3), (420, 930, 1.0)]):
        body.append(A.tree("c%d" % i, x, y, s, pal, t0=i * 0.6, winter=0.0, blossom=0.0))
    body.append(A.grass_tufts(pal, count=34, seed=21, y0=930, y1=1055))
    # la muraille monte progressivement (mask de bas en haut) avec un portail qui se ferme
    wall_h = 420
    body.append(
        '<clipPath id="s3-wallclip"><rect x="-50" y="%s" width="2020" height="0">'
        '<animate attributeName="height" values="0;%s" dur="14s" begin="%ss" fill="freeze"/>'
        '<animate attributeName="y" values="%s;%s" dur="14s" begin="%ss" fill="freeze"/>'
        '</rect></clipPath>'
        % (n(1080 - wall_h), n(wall_h + 200), n(2 - tb), n(1080), n(1080 - wall_h - 200), n(2 - tb)))
    body.append('<g clip-path="url(#s3-wallclip)">%s</g>'
                % A.wall_bricks(-50, 1080 - wall_h - 200, 2020, wall_h + 200, pal, brick_w=70, brick_h=34))
    # pierres qui s'empilent
    for i in range(9):
        x = 260 + (i * 157) % 1400
        y = 1080 - wall_h - 40 - (i % 3) * 36
        body.append('<rect x="%s" y="0" width="%s" height="%s" rx="4" fill="%s" opacity="0.95">'
                    '<animate attributeName="y" values="%s;%s" dur="0.8s" begin="%ss" fill="freeze"/></rect>'
                    % (n(x), n(62), n(28), pal["wall_dark"], n(-40), n(y), n(3 + i * 1.4 - tb)))
    # portail qui se ferme + panneau
    body.append('<g><animateTransform attributeName="transform" type="rotate" values="0 1180 1080;-78 1180 1080" '
                'dur="3s" begin="%ss" fill="freeze"/>%s</g>'
                % (n(12 - tb), A.gate(1180, 1010, 1.5, pal)))
    body.append('<g opacity="0"><animate attributeName="opacity" values="0;1" dur="1s" begin="%ss" fill="freeze"/>%s</g>'
                % (n(16 - tb), A.sign_post(1180, 880, 1.4, pal)))
    # Oran, masse en main
    oran = [{"text": "", "start": -100, "duration": 0.1, "emotion": "stern"}]
    body.append(C.char_oran("s3-oran", 1600, 1030, 1.3, "stern", oran, t0=1, facing=-1))
    # enfants dehors, tristes, à gauche
    body.append(C.char_mila("s3-mila", 220, 1040, 1.4, "sad",
                            [{"text": "", "start": -100, "duration": 0.1, "emotion": "sad"}], t0=2, facing=1))
    body.append(C.char_nilo("s3-nilo", 340, 1050, 1.4, "sad",
                            [{"text": "", "start": -100, "duration": 0.1, "emotion": "sad"}], t0=3, facing=1))
    body.append(A.leaves_fall(20, seed=8, t0=1))
    body.append("</g>")
    return scene_svg(num, start, end, pid, pal, "".join(body), tb)


# ---------------------------------------------------------------------------
# SCÈNE 4 -- L'HIVER ÉTERNEL (130 -> 180)
# ---------------------------------------------------------------------------
def scene4(tb):
    num, _title, start, end = SCENES[3]
    pal = A.PALETTES["winter"]
    pid = "s4"
    L = lambda ch: lines_for(num, ch, start)  # noqa: E731
    oran = L("ORAN")
    body = ['<g id="s4-cam-world">',
            cam([(0, 0, 0, 1.02), (12, -60, 20, 1.08), (24, -160, -10, 1.0), (34, 220, 30, 1.1),
                 (42, 420, -20, 1.35), (50, 520, -60, 1.7)], 0 - tb)]
    body.append(A.sky(pid, pal))
    body.append(A.sun(1500, 260, 50, pal))
    body.append(A.clouds(pid, t0=0, opacity=0.7, speed=50))
    body.append(A.hills(pal, 640))
    body.append('<path d="%s" fill="#eef4f8" opacity="0.95"/>'
                % A.path_d([(-50, 880), (1970, 860), (1970, 1095), (-50, 1095)]))
    # château d'Oran
    body.append(A.castle(1420, 800, 1.15, pal, t0=0))
    # fenêtre du château : Oran qui regarde, puis ferme
    body.append('<rect x="1260" y="560" width="120" height="150" rx="8" fill="#3d4a5a"/>')
    body.append(C.char_oran("s4-oran", 1320, 720, 0.42, "sad", oran, t0=3, facing=1))
    body.append('<g><animate attributeName="opacity" values="0;1" dur="1.2s" begin="%ss" fill="freeze"/>'
                '<rect x="1258" y="558" width="62" height="154" rx="6" fill="#5d6a76"/></g>' % n(32 - tb))
    # arbres gelés, neige
    for i, (x, y, s) in enumerate([(180, 890, 0.85), (560, 930, 1.1), (900, 950, 1.2),
                                  (1700, 980, 1.3), (1180, 1000, 1.15)]):
        body.append(A.tree("w%d" % i, x, y, s, pal, t0=i * 0.5, winter=1.0, sway=0.5))
    body.append('<path d="%s" fill="#ffffff" opacity="0.55"/>'
                % A.smooth_d([(-50, 1060), (400, 1040), (900, 1070), (1400, 1045), (1970, 1065), (1970, 1095), (-50, 1095)]))
    body.append(A.grass_tufts(pal, count=26, seed=31, y0=950, y1=1050))
    body.append(A.snowflakes(46, seed=5, t0=0))
    body.append('<g opacity="0"><animate attributeName="opacity" values="0;0.9" dur="4s" begin="%ss" fill="freeze"/>%s</g>'
                % (n(14 - tb), A.spirit_frost(420, 900, 1.15, t0=0)))
    body.append('<g opacity="0"><animate attributeName="opacity" values="0;0.85" dur="4s" begin="%ss" fill="freeze"/>%s</g>'
                % (n(20 - tb), A.spirit_wind(900, 880, 1.0, t0=0)))
    body.append(A.birds_flying(3, seed=15, t0=0, y=200))
    body.append("</g>")
    return scene_svg(num, start, end, pid, pal, "".join(body), tb)


# ---------------------------------------------------------------------------
# SCÈNE 5 -- LE RETOUR DES ENFANTS (180 -> 230)
# ---------------------------------------------------------------------------
def scene5(tb):
    num, _title, start, end = SCENES[4]
    pal = A.PALETTES["hope"]
    pid = "s5"
    L = lambda ch: lines_for(num, ch, start)  # noqa: E731
    nilo = L("NILO")
    body = ['<g id="s5-cam-world">',
            cam([(0, 0, 0, 1.0), (12, 40, 10, 1.06), (26, 160, 20, 1.14), (34, 60, 40, 1.22),
                 (44, -120, 60, 1.45), (50, -170, 90, 1.7)], 0 - tb)]
    body.append(A.sky(pid, pal))
    body.append(A.sun(1500, 200, 68, pal, anim='<animate attributeName="opacity" values="0.8;1;0.9" dur="7s" repeatCount="indefinite"/>'))
    body.append(A.clouds(pid, t0=0, opacity=0.85))
    body.append(A.hills(pal, 640))
    body.append('<path d="%s" fill="url(#%s-ground)" opacity="0.95"/>'
                % (A.path_d([(-50, 880), (1970, 860), (1970, 1095), (-50, 1095)]), pid))
    body.append('<g opacity="0.9">%s</g>' % A.castle(1720, 780, 0.8, pal, t0=0))
    # muraille avec un petit trou : les enfants passent
    body.append(A.wall_bricks(900, 700, 1020, 380, pal, brick_w=66, brick_h=32))
    body.append('<path d="M 1180 1080 l 0 -180 q 40 -30 80 0 l 0 180 Z" fill="#4a4438"/>')
    for i, (x, y, s) in enumerate([(220, 900, 0.95), (640, 940, 1.15), (1500, 970, 1.25)]):
        body.append(A.tree("h%d" % i, x, y, s, pal, t0=i * 0.6))
    # arbre encore gelé au fond, à gauche
    body.append(A.tree("frozen", 240, 960, 1.25, A.PALETTES["winter"], t0=0, winter=1.0, sway=0.4))
    body.append(A.fountain(1560, 930, 1.05, pal, t0=0))
    body.append(A.grass_tufts(pal, count=46, seed=41, y0=900, y1=1055))
    flowers = "".join(A.flower(70 + (i * 149) % 1780, 930 + (i * 71) % 110, 0.7 + (i % 3) * 0.25,
                              ["#ff8fa3", "#ffd166", "#c9a0ff", "#ffb347", "#8fd3ff"][i % 5], t0=i * 0.22)
                      for i in range(28))
    body.append('<g opacity="0"><animate attributeName="opacity" values="0;1" dur="6s" begin="%ss" fill="freeze"/>%s</g>'
                % (n(6 - tb), flowers))
    body.append(A.butterflies(5, seed=17, t0=1))
    body.append(A.birds_flying(6, seed=19, t0=0, y=320))
    # oiseau qui chante sur le rebord
    body.append('<g><animateTransform attributeName="transform" type="translate" values="960 300;985 290;960 300;935 292;960 300" dur="2.4s" begin="%ss" repeatCount="indefinite"/>'
                '<ellipse cx="0" cy="0" rx="16" ry="11" fill="#e8a04a"/><circle cx="12" cy="-7" r="8" fill="#e8a04a"/>'
                '<circle cx="16" cy="-9" r="2" fill="#2a2118"/><path d="M 20 -6 l 8 3 l -8 3 Z" fill="#e8c04a"/>'
                '<path d="M -12 0 q -12 -6 -18 4" stroke="#d8a04a" stroke-width="3" fill="none"/></g>' % n(0 - tb))
    # enfants qui entrent par le trou
    body.append(C.char_mila("s5-mila", 1120, 1040, 1.4, "happy",
                            [{"text": "", "start": -100, "duration": 0.1, "emotion": "happy"}], t0=1, walk=(4 - tb, 5)))
    # Nilo devant l'arbre gelé, il essaie de monter, n'y arrive pas, pleure
    body.append(C.char_nilo("s5-nilo", 330, 1030, 1.5, "strained", nilo, t0=0, facing=1))
    # l'arbre abaisse une branche
    body.append('<path d="M 300 800 Q 360 830 330 900" stroke="#5a5f66" stroke-width="9" fill="none" stroke-linecap="round">'
                '<animate attributeName="d" values="M 300 800 Q 360 830 330 900;M 300 800 Q 350 860 330 940;M 300 800 Q 360 830 330 900" '
                'dur="7s" begin="%ss" repeatCount="indefinite"/></path>' % n(22 - tb))
    body.append(A.snowflakes(18, seed=9, t0=0))
    body.append("</g>")
    return scene_svg(num, start, end, pid, pal, "".join(body), tb)


# ---------------------------------------------------------------------------
# SCÈNE 6 -- LE CHANGEMENT DE CŒUR (230 -> 295)
# ---------------------------------------------------------------------------
def scene6(tb):
    num, _title, start, end = SCENES[5]
    pal = A.PALETTES["bloom"]
    pid = "s6"
    L = lambda ch: lines_for(num, ch, start)  # noqa: E731
    oran, nilo = L("ORAN"), L("NILO")
    body = ['<g id="s6-cam-world">',
            cam([(0, 260, 40, 1.5), (8, 320, -20, 2.2), (14, 320, -20, 2.3), (20, 60, 60, 1.2),
                 (30, -40, 40, 1.05), (40, 0, 60, 1.1), (48, 120, 30, 1.25), (55, 60, 50, 1.4),
                 (65, -80, 70, 1.6)], 0 - tb)]
    body.append(A.sky(pid, pal))
    body.append(A.sun(1480, 190, 74, pal, anim='<animate attributeName="opacity" values="0.85;1;0.9" dur="6s" repeatCount="indefinite"/>'))
    body.append(A.clouds(pid, t0=0, opacity=0.85))
    body.append(A.hills(pal, 640))
    body.append('<path d="%s" fill="url(#%s-ground)" opacity="0.95"/>'
                % (A.path_d([(-50, 880), (1970, 860), (1970, 1095), (-50, 1095)]), pid))
    body.append('<g opacity="0.9">%s</g>' % A.castle(1680, 790, 0.9, pal, t0=0))
    for i, (x, y, s) in enumerate([(160, 910, 1.0), (600, 950, 1.1), (1380, 980, 1.2), (1760, 1000, 1.3)]):
        body.append(A.tree("e%d" % i, x, y, s, pal, t0=i * 0.6))
    body.append(A.fountain(1520, 950, 0.95, pal, t0=0))
    body.append(A.grass_tufts(pal, count=44, seed=51, y0=920, y1=1055))
    flowers = "".join(A.flower(60 + (i * 139) % 1800, 940 + (i * 67) % 100, 0.7 + (i % 3) * 0.22,
                              ["#ff8fa3", "#ffd166", "#c9a0ff", "#ffb347"][i % 4], t0=i * 0.2)
                      for i in range(24))
    body.append(flowers)
    # Oran à sa fenêtre puis gros plan sur ses yeux (zoom caméra)
    body.append('<g opacity="1"><rect x="1000" y="420" width="130" height="150" rx="8" fill="#4a5560"/>'
                '<rect x="1002" y="422" width="63" height="146" rx="6" fill="#6d7a86" opacity="0.7"/></g>')
    body.append(C.char_oran("s6-oran-win", 1055, 545, 0.4, "realization", oran, t0=0, facing=1))
    # l'arbre gelé et Nilo qui pleure
    body.append(A.tree("frozen6", 420, 990, 1.35, A.PALETTES["winter"], t0=0, winter=1.0, sway=0.4))
    body.append(C.char_nilo("s6-nilo", 520, 1050, 1.6, "sad", nilo, t0=0, facing=-1))
    # Oran descend et arrive (marche lente)
    body.append(C.char_oran("s6-oran", 760, 1060, 1.55, "gentle", oran, t0=2, facing=-1,
                            walk=(14 - tb, 10)))
    # bras tendus pour prendre Nilo
    body.append('<path d="M 930 830 Q 1010 850 1040 900" stroke="#2f5238" stroke-width="26" fill="none" '
                'stroke-linecap="round" opacity="0"><animate attributeName="opacity" values="0;0;0.95" keyTimes="0;0.4;0.5" '
                'dur="20s" begin="%ss" fill="freeze"/></path>' % n(0 - tb))
    # l'arbre fleurit quand Nilo est déposé sur la branche
    body.append('<g opacity="0"><animate attributeName="opacity" values="0;1" dur="3s" begin="%ss" fill="freeze"/>'
                '<circle cx="380" cy="700" r="95" fill="%s" opacity="0.95"/><circle cx="470" cy="650" r="80" fill="%s" opacity="0.9"/>'
                '<circle cx="300" cy="640" r="72" fill="%s" opacity="0.9"/><circle cx="410" cy="590" r="66" fill="%s" opacity="0.85"/>'
                '</g>' % (n(54 - tb), pal["blossom"], pal["blossom2"], pal["blossom2"], pal["blossom"]))
    body.append(A.petals(30, seed=13, t0=5, color=pal["blossom"]))
    body.append(A.birds_flying(7, seed=23, t0=4, y=280))
    body.append(A.butterflies(5, seed=29, t0=6))
    body.append("</g>")
    return scene_svg(num, start, end, pid, pal, "".join(body), tb)


# ---------------------------------------------------------------------------
# SCÈNE 7 -- LE JARDIN OUVERT (295 -> 360)
# ---------------------------------------------------------------------------
def scene7(tb):
    num, _title, start, end = SCENES[6]
    pal = A.PALETTES["joy"]
    pid = "s7"
    L = lambda ch: lines_for(num, ch, start)  # noqa: E731
    oran = L("ORAN")
    body = ['<g id="s7-cam-world">',
            cam([(0, 0, 0, 1.0), (12, -40, 10, 1.06), (24, -140, 20, 1.0), (36, 80, -10, 1.08),
                 (48, 260, 20, 1.2), (60, 420, 0, 1.3), (65, 420, 0, 1.34)], 0 - tb)]
    body.append(A.sky(pid, pal))
    body.append(A.sun(1500, 180, 82, pal, anim='<animate attributeName="opacity" values="0.9;1;0.92" dur="5s" repeatCount="indefinite"/>'))
    body.append(A.clouds(pid, t0=0, opacity=0.9))
    body.append(A.hills(pal, 640))
    body.append('<path d="%s" fill="url(#%s-ground)" opacity="0.95"/>'
                % (A.path_d([(-50, 880), (1970, 860), (1970, 1095), (-50, 1095)]), pid))
    body.append('<g opacity="0.9">%s</g>' % A.castle(1740, 790, 0.82, pal, t0=0))
    for i, (x, y, s) in enumerate([(150, 900, 1.0), (520, 940, 1.15), (1180, 960, 1.2),
                                  (1560, 990, 1.3), (860, 930, 0.95)]):
        body.append(A.tree("j%d" % i, x, y, s, pal, t0=i * 0.5))
    body.append(A.fountain(1420, 950, 1.1, pal, t0=0))
    body.append(A.grass_tufts(pal, count=54, seed=61, y0=910, y1=1055))
    flowers = "".join(A.flower(50 + (i * 131) % 1820, 930 + (i * 59) % 120, 0.75 + (i % 3) * 0.25,
                              ["#ff8fa3", "#ffd166", "#c9a0ff", "#ffb347", "#8fd3ff"][i % 5], t0=i * 0.18)
                      for i in range(34))
    body.append(flowers)
    body.append(A.butterflies(8, seed=33, t0=1))
    body.append(A.birds_flying(8, seed=37, t0=0, y=300))
    body.append(A.petals(26, seed=15, t0=2, color=pal["blossom"]))
    # la muraille que l'on démolit : pierres qui tombent
    body.append('<g id="s7-wall">%s</g>' % A.wall_bricks(-50, 760, 900, 320, pal, brick_w=68, brick_h=34))
    for i in range(12):
        x = 40 + i * 62
        body.append('<rect x="%s" y="%s" width="58" height="26" rx="3" fill="%s">'
                    '<animate attributeName="y" values="%s;%s" dur="0.7s" begin="%ss" fill="freeze"/>'
                    '<animate attributeName="opacity" values="1;0" dur="1.4s" begin="%ss" fill="freeze"/>'
                    '<animateTransform attributeName="transform" type="rotate" values="0 %s %s;%s %s %s" dur="1.4s" begin="%ss" fill="freeze"/>'
                    '</rect>'
                    % (n(x), n(780 + (i % 6) * 34), pal["wall"], n(780 + (i % 6) * 34),
                       n(1000), n(3 + i * 0.5 - tb), n(3.5 + i * 0.5 - tb),
                       n(x + 29), n(780 + (i % 6) * 34), n(140 * (1 if i % 2 else -1)),
                       n(x + 29), n(780 + (i % 6) * 34), n(3 + i * 0.5 - tb)))
    # masse dans les mains d'Oran
    body.append('<g><animateTransform attributeName="transform" type="rotate" values="0 700 700;-40 700 700;0 700 700;-40 700 700;0 700 700" '
                'dur="2.4s" begin="%ss" repeatCount="5"/>'
                '<rect x="690" y="640" width="14" height="150" rx="5" fill="#7a5a38"/>'
                '<rect x="640" y="600" width="110" height="52" rx="8" fill="#6a6a72"/></g>' % n(0 - tb))
    # Oran joyeux au centre
    body.append(C.char_oran("s7-oran", 760, 1060, 1.55, "joyful", oran, t0=1, facing=1))
    body.append(C.char_mila("s7-mila", 1180, 1050, 1.5, "joyful",
                            [{"text": "", "start": -100, "duration": 0.1, "emotion": "joyful"}], t0=2, walk=(6 - tb, 5)))
    body.append(C.char_nilo("s7-nilo", 120, 1040, 1.5, "happy",
                            [{"text": "", "start": -100, "duration": 0.1, "emotion": "happy"}], t0=3, walk=(10 - tb, 5)))
    # Nilo sur les épaules du géant (fin de scène)
    body.append('<g opacity="0"><animate attributeName="opacity" values="0;1" dur="1.5s" begin="%ss" fill="freeze"/>%s</g>'
                % (n(48 - tb), C.char_nilo("s7-nilo-shoulders", 700, 720, 0.95, "joyful",
                                          [{"text": "", "start": -100, "duration": 0.1, "emotion": "joyful"}], t0=4, facing=1)))
    body.append(A.petals(20, seed=16, t0=20, color="#ffd166"))
    body.append("</g>")
    return scene_svg(num, start, end, pid, pal, "".join(body), tb)


# ---------------------------------------------------------------------------
# SCÈNE 8 -- LES ANNÉES PASSENT (360 -> 420)
# ---------------------------------------------------------------------------
def scene8(tb):
    num, _title, start, end = SCENES[7]
    pal = A.PALETTES["years"]
    pid = "s8"
    L = lambda ch: lines_for(num, ch, start)  # noqa: E731
    oran, nilo = L("ORAN"), L("NILO")
    body = ['<g id="s8-cam-world">',
            cam([(0, 0, 0, 1.0), (14, -60, 10, 1.06), (28, -180, 20, 1.02), (42, 120, -10, 1.1),
                 (52, 340, 20, 1.2), (60, 480, 0, 1.3)], 0 - tb)]
    body.append(A.sky(pid, pal))
    body.append(A.sun(1480, 230, 66, pal, anim='<animate attributeName="opacity" values="0.85;1;0.9" dur="9s" repeatCount="indefinite"/>'))
    body.append(A.clouds(pid, t0=0, opacity=0.8, speed=26))
    body.append(A.hills(pal, 640))
    body.append('<path d="%s" fill="url(#%s-ground)" opacity="0.95"/>'
                % (A.path_d([(-50, 880), (1970, 860), (1970, 1095), (-50, 1095)]), pid))
    body.append('<g opacity="0.9">%s</g>' % A.castle(1700, 790, 0.85, pal, t0=0))
    for i, (x, y, s) in enumerate([(130, 900, 0.9), (560, 950, 1.15), (1220, 970, 1.25), (1600, 1000, 1.35)]):
        body.append(A.tree("y%d" % i, x, y, s, pal, t0=i * 0.6))
    body.append(A.fountain(1500, 960, 1.0, pal, t0=0))
    body.append(A.grass_tufts(pal, count=46, seed=71, y0=920, y1=1055))
    flowers = "".join(A.flower(60 + (i * 127) % 1800, 940 + (i * 63) % 100, 0.7 + (i % 3) * 0.2,
                              ["#ffcfb0", "#ffe0b4", "#e8b8a0", "#f0c88a"][i % 4], t0=i * 0.2)
                      for i in range(24))
    body.append(flowers)
    body.append(A.petals(24, seed=18, t0=0, color="#f0c890"))
    # Oran vieillit (âge croissant), Nilo grandit puis part
    body.append(C.char_oran("s8-oran", 780, 1050, 1.5, "tender", oran, t0=0, facing=1, age=0.55))
    body.append(C.char_nilo("s8-nilo", 1080, 1045, 1.6, "determined", nilo, t0=0, facing=-1,
                            walk=(24 - tb, 8)))
    # la graine donnée
    body.append('<g opacity="0"><animate attributeName="opacity" values="0;1" dur="1s" begin="%ss" fill="freeze"/>'
                '<ellipse cx="900" cy="880" rx="9" ry="13" fill="#8a6a3a"/></g>' % n(17 - tb))
    # Nilo s\'éloigne
    body.append('<g opacity="0"><animate attributeName="opacity" values="0;1" dur="1.5s" begin="%ss" fill="freeze"/>%s</g>'
                % (n(30 - tb), C.char_nilo_adult("s8-nilo-adulte", 1650, 1060, 1.15, "warm",
                                               [{"text": "", "start": -100, "duration": 0.1, "emotion": "warm"}],
                                               t0=1, facing=1, age=0.1, walk=(31 - tb, 9))))
    body.append(A.birds_flying(5, seed=41, t0=0, y=300))
    body.append("</g>")
    return scene_svg(num, start, end, pid, pal, "".join(body), tb)


# ---------------------------------------------------------------------------
# SCÈNE 9 -- LE DERNIER ARBRE (420 -> 495)
# ---------------------------------------------------------------------------
def scene9(tb):
    num, _title, start, end = SCENES[8]
    pal = A.PALETTES["final"]
    pid = "s9"
    L = lambda ch: lines_for(num, ch, start)  # noqa: E731
    oran, nilo = L("ORAN"), L("NILO")
    body = ['<g id="s9-cam-world">',
            cam([(0, 0, 0, 1.04), (20, -60, 20, 1.1), (40, -160, 30, 1.06), (58, 40, -10, 1.15),
                 (64, 100, 20, 1.3), (75, 0, 0, 1.0)], 0 - tb)]
    body.append(A.sky(pid, pal))
    body.append(A.sun(1460, 240, 74, pal, anim='<animate attributeName="opacity" values="0.9;1;0.95" dur="10s" repeatCount="indefinite"/>'))
    body.append(A.clouds(pid, t0=0, opacity=0.75, speed=20))
    body.append(A.hills(pal, 640))
    body.append('<path d="%s" fill="url(#%s-ground)" opacity="0.95"/>'
                % (A.path_d([(-50, 880), (1970, 860), (1970, 1095), (-50, 1095)]), pid))
    body.append('<g opacity="0.9">%s</g>' % A.castle(1720, 800, 0.95, pal, t0=0))
    for i, (x, y, s) in enumerate([(140, 910, 0.95), (600, 960, 1.2), (1320, 980, 1.3), (1700, 1000, 1.35)]):
        body.append(A.tree("z%d" % i, x, y, s, pal, t0=i * 0.6))
    # le grand arbre au centre
    body.append(A.tree("grand", 760, 980, 1.55, pal, t0=0, sway=0.8))
    body.append(A.grass_tufts(pal, count=48, seed=81, y0=920, y1=1055))
    flowers = "".join(A.flower(60 + (i * 137) % 1800, 940 + (i * 57) % 100, 0.7 + (i % 3) * 0.22,
                              ["#ffd2b4", "#ffe4ba", "#f0b8a0", "#ffd166"][i % 4], t0=i * 0.2)
                      for i in range(26))
    body.append(flowers)
    body.append('<g opacity="0.9">%s</g>' % A.gate(1650, 980, 1.2, pal))
    # Oran très âgé, assis sous l'arbre
    body.append(C.char_oran("s9-oran", 700, 1060, 1.5, "soft", oran, t0=0, facing=1, age=1.0))
    # silhouette au portail
    body.append('<g opacity="0"><animate attributeName="opacity" values="0;1" dur="2s" begin="%ss" fill="freeze"/>'
                '<ellipse cx="1630" cy="900" rx="26" ry="70" fill="#5a4a3a" opacity="0.6"/></g>' % n(10 - tb))
    # Nilo adulte qui revient, portant un petit arbre
    body.append('<g opacity="0"><animate attributeName="opacity" values="0;1" dur="2s" begin="%ss" fill="freeze"/>%s'
                '<rect x="1500" y="860" width="10" height="120" fill="#6a4a30"/>'
                '<circle cx="1505" cy="840" r="34" fill="%s"/><circle cx="1480" cy="855" r="22" fill="%s"/>'
                '<circle cx="1528" cy="852" r="20" fill="%s"/></g>'
                % (n(10 - tb), C.char_nilo_adult("s9-nilo", 1560, 1050, 1.5, "warm", nilo, t0=1, facing=-1, age=0.15),
                   pal["tree_mid"], pal["tree_light"], pal["blossom"]))
    # plantation ensemble : trou, petit arbre, feuilles, fleur qui s'ouvre
    body.append('<ellipse cx="1080" cy="1050" rx="60" ry="14" fill="#6a5238" opacity="0"><animate attributeName="opacity" '
                'values="0;0.9" dur="1.5s" begin="%ss" fill="freeze"/></ellipse>' % n(52 - tb))
    body.append('<g opacity="0"><animate attributeName="opacity" values="0;1" dur="2s" begin="%ss" fill="freeze"/>'
                '<rect x="1075" y="930" width="10" height="120" fill="#6a4a30"/>'
                '<circle cx="1080" cy="910" r="40" fill="%s"/><circle cx="1050" cy="930" r="26" fill="%s"/>'
                '<circle cx="1110" cy="925" r="24" fill="%s"/>'
                '<g><animateTransform attributeName="transform" type="scale" values="0.2;1" dur="3s" begin="%ss" fill="freeze"/>'
                '<circle cx="1080" cy="880" r="10" fill="#ffd166"/>'
                '<ellipse cx="1080" cy="872" rx="7" ry="10" fill="#ff8fa3"/><ellipse cx="1080" cy="888" rx="7" ry="10" fill="#ff8fa3"/>'
                '<ellipse cx="1072" cy="880" rx="10" ry="7" fill="#ff8fa3"/><ellipse cx="1088" cy="880" rx="10" ry="7" fill="#ff8fa3"/>'
                '</g></g>' % (n(54 - tb), pal["tree_mid"], pal["tree_light"], pal["blossom"], n(58 - tb)))
    body.append(A.petals(28, seed=21, t0=55, color=pal["blossom"]))
    body.append(A.birds_flying(6, seed=43, t0=40, y=300))
    body.append(A.butterflies(4, seed=47, t0=50))
    # rayons de soleil sur les visages
    body.append('<g opacity="0"><animate attributeName="opacity" values="0;0.55" dur="4s" begin="%ss" fill="freeze"/>'
                '<path d="M 1460 300 L 900 1050 L 1120 1050 Z" fill="#fff4d0" opacity="0.35"/>'
                '<path d="M 1460 300 L 700 1050 L 860 1050 Z" fill="#fff4d0" opacity="0.28"/></g>' % n(56 - tb))
    body.append("</g>")
    # carton titre final par-dessus la caméra
    body.append('<g opacity="0"><animate attributeName="opacity" values="0;1" dur="2s" begin="%ss" fill="freeze"/>'
                '<text x="960" y="520" font-family="Georgia, \'Times New Roman\', serif" font-size="96" '
                'letter-spacing="8" fill="#fff6e0" text-anchor="middle" font-style="italic">LE JARDIN OUBLIÉ</text>'
                '<path d="M 620 560 q 340 18 680 0" stroke="#fff6e0" stroke-width="2" fill="none" opacity="0.7"/>'
                '</g>' % n(62 - tb))
    body.append('<g opacity="0"><animate attributeName="opacity" values="0;1" dur="2s" begin="%ss" fill="freeze"/>'
                '<text x="960" y="620" font-family="Georgia, \'Times New Roman\', serif" font-size="52" '
                'letter-spacing="14" fill="#fff6e0" text-anchor="middle">Fin</text></g>' % n(68 - tb))
    body.append('<rect width="1920" height="1080" fill="#000000" opacity="0">'
                '<animate attributeName="opacity" values="0;0;1" keyTimes="0;0.86;1" dur="75s" begin="%ss" fill="freeze"/>'
                '</rect>' % n(0 - tb))
    return scene_svg(num, start, end, pid, pal, "".join(body), tb)


SCENE_FUNCS = [scene1, scene2, scene3, scene4, scene5, scene6, scene7, scene8, scene9]


def build_scene(num, tb):
    return SCENE_FUNCS[num - 1](tb)
