# Vidéos 3D (squat : premier modèle)
Personnage 3D sans visage animé dans Blender, sans service payant. Corps : MakeHuman (CC0).

Depuis `video/` :
1. `python3 -m venv v && v/bin/pip install bpy numpy pillow`
2. `git clone --depth 1 https://github.com/makehumancommunity/makehuman mh`
3. `v/bin/python anime.py A 0 1` et `v/bin/python anime.py B 0 1` : images du mouvement (48 profondeurs par vue, plus les images où les muscles s'allument), environ 20 min
4. `v/bin/python son.py` puis `node rend.mjs tout` : sons et montage (`node rend.mjs vues 3 9` : contrôle à 3 s et 9 s)
5. `ffmpeg -framerate 30 -i fr/%04d.jpg -i son.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -shortest -movflags +faststart squat.mp4`

`corps3d.py` corps, short, zones qui s'allument · `pose.py` pose calculée du squat · `scene.py` lumière, caméra, barre · `montage.html` textes, flèches, rythme.
