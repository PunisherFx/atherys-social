# Vidéos 3D
Personnage tiré de `assets/persos/homme-face.png`, animé dans Blender, sans service payant.

Depuis `video/` :
1. `python3 -m venv v && v/bin/pip install bpy numpy pillow scipy scikit-image trimesh soundfile`
2. `git clone --depth 1 https://github.com/makehumancommunity/makehuman mh` (squelette et mains, CC0)
3. `gunzip -k homme.ply.gz && v/bin/python prepa_ia.py homme.ply` : une fois, environ 1 min, écrit `ia.npz`. `homme.ply.gz` vient de TripoSG (MIT), ne pas le recalculer.
4. `v/bin/python anime.py A 0 1` et `v/bin/python anime.py B 0 1` en parallèle : images du mouvement dans `im/`, environ 25 min
5. `v/bin/python son.py` puis `node rend.mjs tout` (`node rend.mjs vues 3 9` : contrôle à 3 s et 9 s)
6. `ffmpeg -framerate 30 -i fr/%04d.jpg -i son.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -shortest -movflags +faststart squat.mp4`

`corps_ia.py` corps et muscles qui s'allument · `pose_ia.py` pose du squat · `scene.py` lumière, caméra, barre · `montage.html` textes et rythme · `corps3d.py` lecture de MakeHuman.

Voix : `voix/voix.py M1` (Supertonic 3, licence OpenRAIL-M : signaler le contenu généré par IA à la publication). Écrire « squatte » et « Atérisse » pour la bonne prononciation.

Script : un problème, un vrai conseil, une règle, puis la fonction de l'app qui l'applique, et « 3 jours gratuits, lien en bio ». Rien d'important sous y = 1600 (légende TikTok).
