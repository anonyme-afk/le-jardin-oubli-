# -*- coding: utf-8 -*-
"""
Assemblage du film : scenes/scene_XX.svg (indépendantes) et film.svg (complet),
plus le lecteur index.html.

Le film est un empilement de neuf SVG enfants (un par scène). Chacun n'est
actif que pendant sa fenêtre temporelle grâce aux attributs SMIL begin/end de
son élément <svg> : une seule scène est donc rendue à la fois, sans élément
recouvrant, et toutes partagent la même horloge.
"""
import os
import sys
import xml.dom.minidom as minidom

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes
from script import SCENES, TOTAL_DURATION

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def A(t):
    """Instant du film -> fraction de la durée totale (keyTimes)."""
    v = max(0.0, min(1.0, t / TOTAL_DURATION))
    out = ("%.6f" % v).rstrip("0").rstrip(".")
    return out or "0"


def main():
    os.makedirs(os.path.join(ROOT, "scenes"), exist_ok=True)
    inners = []
    for num, title, start, end in SCENES:
        # 1) scène autonome (temps local, jouable seule)
        standalone = scenes.build_scene(num, 0.0)
        path = os.path.join(ROOT, "scenes", "scene_%02d.svg" % num)
        with open(path, "w", encoding="utf-8") as f:
            f.write(standalone)

        # 2) version pour le film : mêmes éléments, animés en temps absolu
        film_scene = scenes.build_scene(num, start)
        inner = film_scene[film_scene.index(">") + 1:film_scene.rindex("</svg>")]
        inners.append(
            '<g id="scene-%s" data-start="%s" data-end="%s">'
            '<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;%s;%s;1" calcMode="discrete" '
            'dur="%ss" begin="0s" fill="freeze"/>'
            '<svg x="0" y="0" width="1920" height="1080" viewBox="0 0 1920 1080" '
            'preserveAspectRatio="xMidYMid slice">%s</svg></g>'
            % (num, start, end, A(start), A(end), TOTAL_DURATION, inner))
        print("scène %s %-26s %s-%s s   (%s octets)" % (num, title, start, end, len(standalone)))

    film = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            'id="le-jardin-oublie" width="1920" height="1080" viewBox="0 0 1920 1080" '
            'preserveAspectRatio="xMidYMid slice" data-duration="%s">'
            '<title>LE JARDIN OUBLIÉ</title>%s</svg>' % (TOTAL_DURATION, "".join(inners)))
    with open(os.path.join(ROOT, "film.svg"), "w", encoding="utf-8") as f:
        f.write(film)

    # validation XML de tous les SVG
    files = ["film.svg"] + ["scenes/scene_%02d.svg" % n for n, _t, _s, _e in SCENES]
    for rel in files:
        p = os.path.join(ROOT, rel)
        try:
            minidom.parse(p)
            print("OK  %-26s %8d octets" % (rel, os.path.getsize(p)))
        except Exception as exc:  # noqa: BLE001
            print("ERREUR XML dans %s : %s" % (rel, exc))
            raise


if __name__ == "__main__":
    main()
