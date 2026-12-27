# Personnage 3D et vidéos

Tout ce qu'il faut est dans ce dossier. Ni Figma, ni service payant, ni carte graphique.

| Élément | Où |
|---|---|
| Personnage homme, prêt à animer | `perso/homme.npz`, muscles bleus dans `perso/homme-bleu.npz` |
| Images du squat, déjà calculées (2 angles, 48 positions) | `images/squat/` |
| Voix validée (homme, `M1`) et phrases du squat | `voix/` |
| Vidéos finies | `finies/squat.mp4`, `finies/duel.mp4` |
| Images du soulevé de terre roumain (60 kg, 60 kg allumé, 80 kg allumé) | `images/roumain/` |

## Installer
```bash
cd video && python3 -m venv v && v/bin/pip install -r requirements.txt
```
Il faut aussi `ffmpeg`, Node et Playwright.

## 1. Image fixe pour un slideshow (à la place de Figma)
```bash
v/bin/python image.py squat-cote t=.9 ang=-66 quad=1 fessier=1
python3 ../moteur/detourer.py
```
Environ 2 min par image ; ajouter `essai=1` pour un brouillon rapide dans le dossier courant. Ensuite `"perso": "squat-cote"` dans un contenu.
- `t` : 0 debout, 1 en bas. `ang` : 0 de face, 90 de côté, 180 de dos (négatif : l'autre côté).
- Muscles : `quad`, `fessier`, `jambe`, `dos`, `pied`.
- Mouvement disponible : le squat ; le soulevé de terre roumain existe dans `pose_ia.roumain`, à brancher dans `image.py`. Les autres sont à écrire (point 3). Pas encore de femme (point 4).
- Les personnages Figma existants restent dans `../assets/persos/` et sont réutilisables sans limite.

## 2. Vidéo
```bash
v/bin/python fluide.py squat AB        # une fois ; pour « duel » : fluide.py roumain LMH
v/bin/python son.py
node rend.mjs squat vues 3 9
node rend.mjs squat tout
ffmpeg -framerate 30 -i fr-squat/%04d.jpg -i son.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart finies/squat.mp4
```
`rend.mjs squat vues 3 9` donne deux images de contrôle (`w_3.jpg`, `w_9.jpg`). Textes, rythme et scènes : `montage.html`. Durée des scènes : la liste `D` de `son.py` doit rester égale à celle de `montage.html`.

Règles : un problème, un vrai conseil, une règle, puis la fonction de l'app qui l'applique, et « 3 jours gratuits, lien en bio ». Rien d'important sous y = 1600 (légende TikTok). À la publication, activer « Contenu généré par IA » (exigé par la licence de la voix).

**Noms des formats** : *slides* (carrousels d'images, TikTok), *format 1* (personnage 3D en mouvement : `squat`, `duel`), *format 2* (photos animées, ci-dessous ; une par jour sur Instagram).

### Format 2 : photos animées (le plus simple : images fixes + texte + voix)
Une vidéo = un fichier `photos/<nom>.json` (modèle : `cinq-exos.json`). Chaque scène : `voix` (phrase dite), `titre` (`*mots*` surlignés), `sous`, et au choix `image`, `grille` (4 ou 5 images), `cartes` (lignes chiffre + explication), `mystere`, `app` (écrans, `cadre` = zone entourée en pixels de l'écran 880 × 1912), `garde`, `fin`. Vérifier chaque phrase à l'écoute automatique : certains mots passent mal (« dos large » s'entend « dollar », écrire « squatte », « Atérisse »). À éviter aussi : « étape une », « pas mille », « abdos » en début de phrase (dire « abdominaux »), « ce qui marche », « sans te griller ». Pour des `cartes`, régler `des` et `pas` (secondes) sur les pauses de la voix. `allume` : moment (0 à 1) où les muscles passent en bleu. Images : `assets/persos/`.
```bash
v/bin/python photos.py cinq-exos          # voix, son, et minutage calé sur la voix
node photos.mjs cinq-exos vues 0 5 22     # contrôle
node photos.mjs cinq-exos                 # finies/cinq-exos.mp4, environ 40 s de calcul
```
Publication Instagram : ajouter `legende` et `hashtags` au fichier, puis le nom dans `publication/ordre-insta.json`. `publication/insta.py` publie la suivante chaque jour à partir de 19 h (`instagram_a` dans `publication/config.json`), jamais deux le même jour, déclarée « contenu IA ».

Structure qui marche : problème, promesse chiffrée, « le dernier… » pour faire rester, l'app avant le dernier point, enregistre, essai gratuit. L'écran de l'app montre le même sujet que la vidéo.

### Vidéo « duel » (histoire, un seul plan continu)
`duel.py 0 2` et `duel.py 1 2` en parallèle (images, environ 30 min), `son_duel.py`, puis `node rend.mjs duel tout` (images dans `fr-duel/`). Tout le rythme est dans `duel.html`. Principe à garder : l'app explique l'histoire, et un élément de la scène (ici le « 80 kg ») devient un élément de l'écran de l'app. `sons.py` : effets et mixage communs.

### Voix
`voix/voix.py M1` lit la liste `L` et écrit une phrase par fichier dans `v_M1/`. Outil : `pip install supertonic`, modèle Supertonic 3 (Hugging Face, licence OpenRAIL-M) dans `st3/`, téléchargé au premier lancement avec `HF_HUB_DISABLE_XET=1`. Écrire « squatte », « Atérisse » et « Essaye-la » pour la bonne prononciation.

## 3. Nouvel exercice
1. Dans `pose_ia.py`, écrire une fonction comme `squat(p,t)` : position du bassin, inclinaison, pieds et mains ; renvoie la position de la barre.
2. L'appeler dans `image.py` (essais) puis `anime.py`, avec un dossier `images/<exercice>/`.
3. `v/bin/python anime.py A 0 1` et `v/bin/python anime.py B 0 1` en parallèle, environ 25 min. Relançable : les images déjà faites sont gardées.
4. Ne jamais fondre deux poses l'une dans l'autre (double contour) : `fluide.py` crée les positions intermédiaires nettes.
5. Contrôler qu'aucun point ne saute d'une image à l'autre (squat : 21 mm au plus).

## 4. Nouveau personnage (femme, autre style)
Partir d'une image de face, bras légèrement écartés, sur fond blanc (`../assets/persos/homme-face.png` sert de modèle).
1. `python perso/entree.py image.png femme` : détourage ; vérifier `masque.png`.
2. `python perso/creer.py entree.png 30 1` (environ 35 min), puis `python perso/mailler.py lat_1.npy perso/femme.ply`.
   Demande [TripoSG](https://github.com/VAST-AI-Research/TripoSG) (MIT, version `a2fce33`) dans `tsg/`, ses poids Hugging Face `VAST-AI/TripoSG` dans `poids/TripoSG`, et torch 2.16, diffusers 0.32.2, transformers 4.49.0.
3. `v/bin/python perso/prepa_ia.py perso/femme.ply femme` (1 min) : squelette, mains, short. Demande [MakeHuman](https://github.com/makehumancommunity/makehuman) (CC0, version `a8bc2d5`) dans `mh/`. Les réglages du short et des mains sont faits pour l'homme : à revoir pour une femme.
4. `corps_ia.perso('femme')`.

`perso/homme.ply.gz` est la forme brute de l'homme : `prepa_ia.py` en refait `homme.npz` à l'identique.

## À faire
- Envoi des vidéos en brouillon TikTok (envoi du fichier, pas encore codé).
- Exercices : développé couché, hip thrust, tractions.
- Personnage féminin, puis vidéos storytelling.
