# CAO par le code

Pièces d'impression 3D décrites en Python paramétrique avec **build123d** (CadQuery 2.8 installé aussi, même noyau OpenCascade). Chaque cote est une variable nommée en tête de script : on la change, on relance, la pièce est régénérée en quelques secondes, avec ses exports et ses rendus.

Pourquoi du code plutôt qu'un générateur 3D par IA : un générateur produit un maillage approximatif « façon sculpture », très bien pour l'organique et le décoratif, mais pénible à reprendre pour une pièce qui doit s'emboîter au dixième. Le code produit un solide exact (STEP), que l'on ouvre dans un logiciel de CAO comme Fusion 360.

Le post-mortem de la première pièce (démarche, versions, leçons, prompts réutilisables pour travailler avec un assistant IA) est dans [`docs/postmortem-traverse-playmobil.pdf`](docs/postmortem-traverse-playmobil.pdf).

## Pièces
| N° | Pièce | Statut |
|---|---|---|
| 00 | Équerre M4 de test (valide toute la chaîne) | Test |
| 01 | Traverse de tente Playmobil, réf. 30 60 3740 (pièce de remplacement) | v4, pas encore imprimée |

## Arborescence
- `.venv/` : environnement Python 3.12 isolé (créé par `uv`, pas besoin de root).
- `outils/livrer.py` : une fonction `livrer(piece, nom, dossier, titre)` qui exporte et rend une pièce.
- `pieces/NN_nom.py` : un script par pièce, paramètres en tête de fichier.
- `pieces/NN-nom/` : les livrables de la pièce.

## Livrables par pièce
| Fichier | Pour quoi |
|---|---|
| `nom.step` | Fusion 360 (solide B-rep, faces et arêtes sélectionnables, pas un maillage) |
| `nom.3mf` | Trancheur (unités mm incluses) |
| `nom.stl` | Trancheur (tolérance 0,01 mm) |
| `nom-vues.png` | Planche 4 vues : iso, face, dessus, côté, avec encombrement et volume |
| `nom-viewer.html` | Visionneuse 3D autonome à ouvrir dans un navigateur (three.js via CDN, modèle embarqué) |
| `nom-infos.json` | Encombrement, volume, validité du solide |

## Lancer
```bash
# depuis la racine du dépôt
.venv/bin/python pieces/00_test_equerre.py
```

## Recréer l'environnement
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh          # uv dans ~/.local/bin
~/.local/bin/uv venv --python 3.12 .venv
VIRTUAL_ENV=.venv ~/.local/bin/uv pip install -r requirements.txt \
  --extra-index-url https://wheels.vtk.org
```

Sous Windows ou macOS avec un écran, le paquet `vtk` standard suffit : `--extra-index-url` et `vtk-osmesa` ne servent que sur un serveur sans écran.

## Pièges connus (serveur Linux sans root ni écran)
- `python3 -m venv` échoue (pas de `ensurepip`, pas de sudo) : passer par `uv`.
- Le `vtk` standard ne rend pas hors écran (ni OSMesa ni EGL installés) : désinstaller `vtk` et installer **`vtk-osmesa`** depuis `https://wheels.vtk.org`, qui embarque OSMesa.
- Pas de Chromium ni de Node sur le serveur d'origine : les PNG sont rendus par VTK, pas par un navigateur.
- `trimesh` a besoin de `networkx` et `lxml` pour relire les 3MF.
