# -*- coding: utf-8 -*-
"""
LE JARDIN OUBLIÉ -- scénario minuté.
Source unique de vérité pour la bande-son (voix), le mixage et la synchro labiale.

Durée totale : 495 s (8 min 15 s)
Chaque ligne audio : (start, kind, character, text_file, emotion)
kind : 'nar' narration | 'dia' dialogue
Si start vaut None, l'entrée est automatiquement enchaînée après la précédente
(avec une respiration), ce qui évite les collisions entre deux répliques.
"""

TOTAL_DURATION = 495.0

SCENES = [
    (1, "LE JARDIN MERVEILLEUX", 0.0, 45.0),
    (2, "LE RETOUR D'ORAN", 45.0, 90.0),
    (3, "LA MURAILLE", 90.0, 130.0),
    (4, "L'HIVER ÉTERNEL", 130.0, 180.0),
    (5, "LE RETOUR DES ENFANTS", 180.0, 230.0),
    (6, "LE CHANGEMENT DE CŒUR", 230.0, 295.0),
    (7, "LE JARDIN OUVERT", 295.0, 360.0),
    (8, "LES ANNÉES PASSENT", 360.0, 420.0),
    (9, "LE DERNIER ARBRE", 420.0, 495.0),
]

# Voix : chaque personnage a une identité vocale propre (Piper, modèles français).
# character : (voice model, length_scale, speaker id)
VOICES = {
    "NARRATEUR": ("fr_FR-upmc-medium", 1.16, 1),   # pierre : chaleureux, cinématographique
    "ORAN":      ("fr_FR-tom-medium",  1.08, 0),   # homme mûr, grave
    "NILO":      ("fr_FR-siwis-medium", 0.92, 0),   # enfant : aigu, léger
    "MILA":      ("fr_FR-upmc-medium", 0.84, 0),   # jessica : fillette énergique
}

# (start or None, kind, character, text file, emotion label)
LINES = [
    # ---- SCÈNE 1 : le jardin merveilleux
    (1.5, "nar", "NARRATEUR",
     "Au bord d'un petit village se trouvait un jardin extraordinaire.", "warm"),
    (11.0, "nar", "NARRATEUR",
     "Chaque jour, les enfants venaient y jouer, courir et rêver.", "warm"),
    (22.0, "nar", "NARRATEUR",
     "C'était le plus bel endroit du monde.", "soft"),
    (30.0, "dia", "MILA",
     "Le dernier arrivé sous le grand arbre a perdu !", "playful"),

    # ---- SCÈNE 2 : le retour d'Oran
    (48.0, "dia", "ORAN",
     "Que faites-vous ici ?", "stern"),
    (53.0, "dia", "MILA",
     "Nous jouons seulement. Nous ne faisons rien de mal.", "brave"),
    (62.0, "dia", "ORAN",
     "Ce jardin est à moi. Je l'ai entretenu toute ma vie. Je ne veux personne ici.", "angry"),

    # ---- SCÈNE 3 : la muraille
    (97.0, "nar", "NARRATEUR",
     "Le jardin était toujours aussi beau derrière son mur. Mais personne ne pouvait plus y entrer.", "grave"),

    # ---- SCÈNE 4 : l'hiver éternel
    (138.0, "nar", "NARRATEUR",
     "Dans le village, le printemps revenait chaque année.", "neutral"),
    (146.0, "nar", "NARRATEUR",
     "Mais derrière la muraille, l'hiver refusait de partir.", "dark"),
    (160.0, "dia", "ORAN",
     "Pourquoi le printemps ne vient-il pas chez moi ?", "sad"),

    # ---- SCÈNE 5 : le retour des enfants
    (187.0, "nar", "NARRATEUR",
     "Un matin, un petit oiseau chanta près de sa fenêtre.", "light"),
    (200.0, "dia", "NILO",
     "Encore un peu...", "strained"),
    (206.0, "nar", "NARRATEUR",
     "L'arbre baissa ses branches, mais n'arrivait pas à l'atteindre.", "soft"),

    # ---- SCÈNE 6 : le changement de cœur
    (234.0, "dia", "ORAN",
     "Qu'ai-je donc fait ?", "realization"),
    (243.0, "dia", "ORAN",
     "N'aie pas peur, petit. Je vais t'aider.", "gentle"),
    (280.0, "dia", "NILO",
     "Tu es gentil, finalement.", "happy"),

    # ---- SCÈNE 7 : le jardin ouvert
    (300.0, "dia", "ORAN",
     "Ce jardin est maintenant à vous aussi. Il aurait toujours dû être partagé.", "warm"),

    # ---- SCÈNE 8 : les années passent
    (378.0, "dia", "ORAN",
     "Garde-la. Elle te rappellera toujours ce jardin.", "tender"),
    (388.0, "dia", "NILO",
     "Je reviendrai, je te le promets.", "determined"),

    # ---- SCÈNE 9 : le dernier arbre
    (434.0, "dia", "ORAN",
     "Nilo... Tu es revenu.", "moved"),
    (440.0, "dia", "NILO",
     "Je t'avais promis de revenir.", "warm"),
    (447.0, "dia", "NILO",
     "Je suis revenu planter ce que tu m'as appris.", "proud"),
    (454.0, "dia", "ORAN",
     "Et qu'est-ce que je t'ai appris ?", "curious"),
    (459.0, "dia", "NILO",
     "Que rien ne pousse vraiment lorsqu'on le garde pour soi.", "gentle"),
    (470.0, "dia", "ORAN",
     "Alors plantons ensemble.", "joyful"),
    (478.0, "nar", "NARRATEUR",
     "Le jardin n'appartenait plus à un géant. Il appartenait à tous ceux qui y faisaient pousser la joie.", "warm"),
]

# Musique : (start, end, mood, intensity 0..1) -- composition originale procédurale
MUSIC = [
    (0.0,   45.0,  "dawn",      0.45),
    (45.0,  90.0,  "tense",     0.40),
    (90.0,  130.0, "building",  0.45),
    (130.0, 180.0, "winter",    0.40),
    (180.0, 230.0, "hope",      0.40),
    (230.0, 295.0, "emotional", 0.50),
    (295.0, 360.0, "joy",       0.55),
    (360.0, 420.0, "years",     0.45),
    (420.0, 480.0, "final",     0.50),
    (480.0, 495.0, "ending",    0.35),
]

# Bruitages : (start, kind, duration, gain)
SFX = [
    (0.5,  "birds",      8.0, 0.5),
    (6.0,  "wind_soft",  10.0, 0.35),
    (9.0,  "kids_laugh",  6.0, 0.55),
    (26.0, "birds",      8.0, 0.45),
    (31.0, "kids_laugh",  5.0, 0.6),
    (38.0, "leaves",     4.0, 0.4),
    (46.0, "gate_creak",  3.5, 0.6),
    (47.5, "footsteps",   6.0, 0.5),
    (50.0, "kids_stop",   2.0, 0.5),
    (75.0, "kids_run",    3.0, 0.55),
    (90.5, "stones",     10.0, 0.55),
    (100.0,"hammer",     10.0, 0.5),
    (112.0,"gate_close",  2.0, 0.6),
    (118.0,"wind_soft",  10.0, 0.4),
    (130.0,"winter_wind", 12.0, 0.5),
    (140.0,"birds",       6.0, 0.3),
    (150.0,"snow",        8.0, 0.35),
    (162.0,"window",      1.5, 0.5),
    (172.0,"fireplace",   8.0, 0.35),
    (180.5,"bird_single", 3.0, 0.55),
    (186.0,"birds",       8.0, 0.45),
    (190.0,"leaves",      6.0, 0.4),
    (203.0,"branch_creak",3.0, 0.5),
    (210.0,"sobbing",     5.0, 0.45),
    (230.0,"heart",       6.0, 0.4),
    (236.0,"stairs",      5.0, 0.45),
    (242.0,"door",        2.0, 0.6),
    (250.0,"kids_run",    3.0, 0.45),
    (262.0,"magic_bloom",  6.0, 0.6),
    (272.0,"birds",       8.0, 0.5),
    (290.0,"snow_melt",    5.0, 0.4),
    (296.0,"hammer",     12.0, 0.55),
    (310.0,"stones_fall", 8.0, 0.5),
    (320.0,"kids_laugh",  8.0, 0.6),
    (330.0,"butterflies", 6.0, 0.3),
    (345.0,"water",       8.0, 0.35),
    (360.0,"seasons",    10.0, 0.45),
    (380.0,"heart",       5.0, 0.35),
    (392.0,"footsteps",   5.0, 0.35),
    (410.0,"wind_soft",   8.0, 0.35),
    (420.0,"birds",       8.0, 0.3),
    (430.0,"gate_soft",   2.5, 0.45),
    (433.0,"footsteps",   4.0, 0.4),
    (462.0,"digging",     8.0, 0.5),
    (472.0,"magic_grow",  6.0, 0.55),
    (482.0,"birds",      10.0, 0.45),
]
