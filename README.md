# Atherys : slideshows automatiques

| Dossier | Rôle |
|---|---|
| `contenus/NN-nom.json` | texte de chaque slideshow ; le numéro donne l'ordre de publication |
| `assets/persos/` | personnages 3D (PNG d'origine) ; `net/` = version recadrée utilisée par le moteur |
| `assets/ecrans/` | écrans de l'app |
| `sorties/` | images prêtes à publier et légende |
| `video/` | personnage 3D réutilisable, images fixes sans Figma, vidéos avec voix (voir `video/README.md`) |
| `publication/` | réglages, envoi, et `journal.json` (ce qui est déjà parti) |

## Créer
1. Nouveau personnage : le déposer dans `assets/persos/`, puis `python3 moteur/detourer.py`. Sans Figma : `video/image.py`.
2. Écrire `contenus/NN-nom.json`. Types de slide : `accroche`, `choix2`, `liste`, `tier`, `douleur`, `app` (toujours en dernier).
3. `node moteur/slides.mjs NN-nom` (demande Playwright ; sans argument : tout refaire). Regarder les images.

Ton : accroche de 2 lignes qui touche un problème précis ou promet un résultat tenable (jamais un titre neutre du type « 5 objectifs »), explications en phrases complètes, puis le problème, puis l'app. L'écran montré doit prouver la phrase au-dessus. **Il doit aussi parler du même sujet que le slideshow** : jamais une séance pecs sous un contenu fessiers ou dos. Lire tout le texte visible de l'écran avant de valider (écrans par sujet : `serie-fessiers`, `programme-fessiers`, `coach-dos`, `serie-squat`, `echauffement`, `creatine`).

## Publier
Chaque jour vers 11 h et 18 h, `.github/workflows/tiktok.yml` :
1. choisit le prochain slideshow et met à jour la page du jour (GitHub Pages) ;
2. dépose le brouillon dans TikTok, si le compte est relié ;
3. note l'envoi dans `publication/journal.json`.

Il reste à ouvrir la notification TikTok, choisir un son et publier. Si le brouillon n'arrive pas, la page du jour donne les images et la légende.

Réglages dans `publication/config.json` : `envoi_a`, une heure par brouillon du jour (TikTok accepte 5 brouillons en attente au plus ; garder les heures alignées avec les `cron` de `tiktok.yml`). Ordre de passage : `publication/ordre.json`, puis les numéros. `"bloque": true` dans un contenu le met de côté.

### Relier TikTok (une fois)
1. Pages : Settings > Pages > Source « GitHub Actions ». Lancer « Slideshow du jour » avec « mettre la page en ligne ».
2. developers.tiktok.com : créer l'application, puis un Sandbox avec Login Kit et Content Posting API (`video.upload`), son compte en « target user », et l'adresse de retour `<page>/retour/`.
3. Vérifier l'adresse de la page dans « URL properties » (type URL prefix) : mettre le fichier fourni dans `publication/verif/`, puis relancer « mettre la page en ligne ».
4. Secrets GitHub : `TIKTOK_CLIENT_KEY`, `TIKTOK_CLIENT_SECRET`. Relancer « mettre la page en ligne ».
5. Ouvrir `<page>/connexion/`, autoriser, copier le code, lancer « Slideshow du jour » en le collant dans « Code TikTok » : le compte est relié et le brouillon part.

`publication/publier.py` et `publier.yml` : variante Upload-Post (payante, tout automatique), non active.
