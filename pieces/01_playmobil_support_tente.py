"""Pièce n° 1 : traverse de tente Playmobil (réf. 30 60 3740), version paramétrique.

Repère :
  X = le long de la traverse (centre de la pièce en X=0)
  Y = axe des trous traversants (le montant de l'armature passe selon Y)
  Z = vers le haut (côté crochets)
Toute la pièce est faite d'extrusions selon Y, centrées sur Y=0, et tout part de Z=0 :
on l'imprime posée sur sa face du dessous (Z=0). Les trous sont alors horizontaux,
languette en bas (aucun porte-à-faux), plafond du trou ponté sur 8 mm (sans support).

Cotes relevées sur les photos à la règle du 2026-12-29 (pièce grise plate, armature
noire). Celles marquées [photo] sont mesurées (± 0,3 mm), [estimé] sont déduites de
la photo de la pièce d'origine, à confirmer.

Lancer depuis la racine du projet :
    .venv/bin/python pieces/01_playmobil_support_tente.py
"""
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from build123d import *  # noqa: E402,F403
from outils.livrer import livrer  # noqa: E402

# --- Trou traversant (profil de la pièce grise) ---
TROU_X = 8.0          # [Cyrille] grand côté de l'ouverture, le long de la traverse (photo : 8,7)
TROU_Z = 5.0          # [Cyrille] petit côté (photo : 5,1)
LANG_L = 1.8          # [Cyrille] largeur de la languette (selon X) (photo : 1,4)
LANG_P = 2.5          # [Cyrille] avancée de la languette dans le trou (selon Z) (photo : 2,9)
JEU = 0.0             # jeu ajouté autour du profil (le profil gris est réputé bon)

# --- Douilles ---
ENTRAXE = 92.0        # [Cyrille] entre les trous (photo : 97,5) ; 88 mesurés entre les arceaux
PAROI_X = 1.9         # [photo] parois de bout
PAROI_BAS = 2.8       # [photo] paroi côté languette (languette en bas, d'après Cyrille)
PAROI_HAUT = 2.1      # [photo]
ARCEAU_EMBOITE = 7.5  # [Cyrille] longueur de l'arceau qui s'emboîte dans la douille
MARGE_Y = 0.5         # [Cyrille] « un peu plus de 15 » au total
DOUILLE_Y = 2 * ARCEAU_EMBOITE + MARGE_Y  # un arceau entre de chaque côté

# --- Traverse ---
AME_H = 5.0           # [estimé] hauteur de l'âme au milieu
AME_E = 3.0           # épaisseur de l'âme (selon Y), élargie pour la solidité (v4, était 2,0)
SEMELLE_E = 2.0       # épaisseur de la semelle du bas (v4, était 1,5)
SEMELLE_L = 9.0       # largeur de la semelle (selon Y), élargie (v4, était 5,0)
EVASEMENT = 14.0      # [estimé] longueur de la montée vers la douille

# --- Crochets (ouverts vers l'extérieur, comme l'original) ---
CROCHET_X = 20.5      # [estimé] distance du centre à chaque crochet
CROCHET_H = 6.0       # [estimé] hauteur du fût au-dessus de l'âme
CROCHET_E = 2.0       # [estimé] épaisseur du fût et de la boucle
CROCHET_R = 1.6       # [estimé] rayon intérieur de la boucle
CROCHET_BEC = 2.0     # [estimé] longueur du bec qui redescend
CROCHET_Y = 3.0       # largeur du crochet (selon Y), alignée sur l'âme (v4, était 2,5)

# --- Grandeurs dérivées ---
tx, tz = TROU_X + 2 * JEU, TROU_Z + 2 * JEU
DOUILLE_X = tx + 2 * PAROI_X
DOUILLE_Z = PAROI_BAS + tz + PAROI_HAUT
xd = ENTRAXE / 2                          # axe d'une douille
xi = xd - DOUILLE_X / 2                   # face intérieure d'une douille
z_trou = PAROI_BAS + tz / 2               # centre du trou

def extruder(profil: Sketch, prof: float) -> Part:
    # esquisse dans XZ, extrusion symétrique selon Y (largeur totale = prof)
    return extrude(Plane.XZ * profil, amount=prof / 2, both=True)


# Douilles (pleines, trouées plus bas)
douilles = Part()
for s in (-1, 1):
    douilles += extruder(Pos(s * xd, DOUILLE_Z / 2) * Rectangle(DOUILLE_X, DOUILLE_Z), DOUILLE_Y)

# Âme évasée vers les douilles
ame = make_face(Polyline((-xi, 0), (xi, 0), (xi, DOUILLE_Z), (xi - EVASEMENT, AME_H),
                         (-xi + EVASEMENT, AME_H), (-xi, DOUILLE_Z), close=True))
traverse = extruder(Sketch() + ame, AME_E)
traverse += extruder(Pos(0, SEMELLE_E / 2) * Rectangle(2 * xi, SEMELLE_E), SEMELLE_L)

# Crochets en J, bec tourné vers la douille la plus proche
crochets = Part()
for s in (-1, 1):
    cx = s * CROCHET_X                    # axe du fût
    z_haut = AME_H + CROCHET_H            # centre de la boucle
    r_ext = CROCHET_R + CROCHET_E
    cb = cx + s * (CROCHET_E / 2 + CROCHET_R)   # centre de la boucle, décalé vers l'extérieur
    fut = Pos(cx, (AME_H - 0.5 + z_haut) / 2) * Rectangle(CROCHET_E, z_haut - AME_H + 0.5)
    anneau = Pos(cb, z_haut) * (Circle(r_ext) - Circle(CROCHET_R))
    demi = Pos(cb, z_haut + r_ext / 2) * Rectangle(2 * r_ext, r_ext)
    bx = cb + s * (CROCHET_R + CROCHET_E / 2)
    bec = Pos(bx, z_haut - CROCHET_BEC / 2) * Rectangle(CROCHET_E, CROCHET_BEC)
    bout = Pos(bx, z_haut - CROCHET_BEC) * Circle(CROCHET_E / 2)
    profil = fut + (anneau & demi) + bec + bout
    crochets += extruder(profil, CROCHET_Y)

piece = douilles + traverse + crochets

# Trous traversants au profil de la pièce grise : rectangle + languette qui monte du bas
for s in (-1, 1):
    trou = Pos(s * xd, z_trou) * Rectangle(tx, tz)
    languette = Pos(s * xd, PAROI_BAS - JEU + LANG_P / 2) * Rectangle(LANG_L - 2 * JEU, LANG_P)
    piece -= extruder(trou - languette, DOUILLE_Y + 2)

livrer(piece, "01-playmobil-support-tente", RACINE / "pieces" / "01-playmobil-support-tente",
       titre="Traverse de tente Playmobil 30 60 3740 (v4)")
