LE JARDIN OUBLIÉ
================
Court-métrage d'animation vectorielle SVG -- 8 min 15 s -- 16:9 -- 1920x1080 -- français
Adaptation originale du conte "The Selfish Giant" d'Oscar Wilde (1888).


LIVRABLES
---------
FILM_FINAL.mp4      le film complet : images SVG animées + voix françaises + musique + bruitages
film.svg            le film entier dans un seul SVG (animations SMIL)
scenes/scene_01..09.svg   les neuf séquences, jouables séparément
index.html          le lecteur : lecture, pause, reprise, navigation, sous-titres des répliques
audio/audio.mp3     la bande-son complète (8:15), synchronisée avec le film
audio/voice_manifest.json  le minutage exact de chaque réplique (début, fin, personnage, émotion)
audio/mix_manifest.json    la liste des musiques et bruitages avec leurs instants
screenshots/        des captures d'illustration du film


OUVRIR LE FILM
--------------
1) Avec le son et les neuf scènes : ouvrir index.html dans un navigateur (Chrome, Firefox, Edge).
   Cliquer sur "Lancer le film". Espace = pause, flèches = avancer/reculer de 10 s.
   Important : garder le dossier entier (les scènes et l'audio sont chargés depuis index.html).
2) Une scène seule : ouvrir scenes/scene_XX.svg directement dans le navigateur.
3) Sans navigateur : lire FILM_FINAL.mp4 avec n'importe quel lecteur vidéo.


HISTOIRE (9 séquences)
---------------------
1. Le jardin merveilleux (0:00-0:45)   6. Le changement de cœur (3:50-4:55)
2. Le retour d'Oran     (0:45-1:30)     7. Le jardin ouvert       (4:55-6:00)
3. La muraille          (1:30-2:10)     8. Les années passent     (6:00-7:00)
4. L'hiver éternel      (2:10-3:00)     9. Le dernier arbre       (7:00-8:15)
5. Le retour des enfants (3:00-3:50)

Personnages : Oran le géant, Nilo le petit garçon, Mila la petite fille,
Le Gel et le Vent du Nord, un narrateur, et Nilo devenu adulte.


COMMENT TOUT A ÉTÉ PRODUIT (100% gratuit, local)
------------------------------------------------
Le son
  - Voix françaises : Piper TTS (logiciel libre), modèles de voix françaises
    gratuits téléchargés publiquement (fr_FR-upmc : narrateur et Mila,
    fr_FR-tom : Oran, fr_FR-siwis : Nilo). Chaque réplique est générée
    séparément (src/generate_voices.py) : audio/dialogues/ et audio/narration/.
  - Musique et bruitages : entièrement synthétisés par code avec numpy
    (src/make_audio.py) : piano, cordes, flûte, cloches, oiseaux, vent, neige,
    pas, pierres, marteau, porte, magie... Aucun fichier externe, donc aucune
    licence tierce à vérifier.
  - Montage : mixage avec atténuation de la musique sous les dialogues,
    normalisation, export en WAV + MP3.
L'image
  - Les décors, personnages, expressions, bouches et caméras sont générés en
    SVG pur par du Python (src/svg_art.py, src/characters.py, src/scenes.py).
  - Animations SMIL : déplacements, caméra (travelling, zoom), clignements,
    mouvement des lèvres sur le texte réellement prononcé, feuilles, neige,
    papillons, oiseaux, saisons.
La vidéo
  - Chaque image du film est capturée par Chrome (mode sans interface) en PNG
    1920x1080 à 24 images/s (build/render.js).
  - FFmpeg assemble les images et la bande-son en FILM_FINAL.mp4.


REPRODUIRE LE FILM
------------------
Prérequis gratuits : Python 3, Node.js, Google Chrome, FFmpeg.

  python -m pip install piper-tts soundfile numpy
  # télécharger les voix Piper françaises dans tools/voices/ (fr_FR-upmc, fr_FR-tom, fr_FR-siwis)
  # mettre ffmpeg dans le PATH

  python src/generate_voices.py   # regénère toutes les répliques audio
  python src/make_audio.py        # musique + bruitages + bande-son complète
  python src/build_svg.py        # film.svg et scenes/scene_01..09.svg
  node build/render.js 24 0 495  # les 11880 images (long : ~2-3 h)
  ffmpeg -framerate 24 -i frames/f%06d.png -i audio/audio.mp3 \
         -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest FILM_FINAL.mp4


CE QUI EST FAIT AUTREMENT QUE DEMANDÉ
------------------------------------
- Rhubarb Lip Sync n'est pas installé sur cette machine : la synchronisation
  labiale est calculée directement en SVG à partir des phonèmes du texte
  (voyelles = bouche ouverte, consonnes = fermée), alignée sur la durée réelle
  de chaque fichier audio.
- Audacity n'est pas nécessaire : le mixage est fait par script (reproductible),
  ce qui donne exactement le même résultat à chaque exécution.
- LMMS n'est pas nécessaire : la musique originale est composée par code.
Tout est fait avec des outils gratuits ; aucun service payant n'a été utilisé.
