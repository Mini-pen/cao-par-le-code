"""Pièce de test de la chaîne : équerre de fixation paramétrique.

Lancer depuis la racine du projet :
    .venv/bin/python pieces/00_test_equerre.py
"""
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from build123d import *  # noqa: E402,F403
from outils.livrer import livrer  # noqa: E402

# --- Paramètres (mm) ---
LARGEUR = 30.0        # largeur de l'équerre
AILE = 40.0           # longueur de chaque aile
EPAISSEUR = 4.0
CONGE_INT = 6.0       # congé intérieur (renfort)
VIS_D = 4.4           # perçage pour vis M4 (jeu d'impression compris)
TETE_D = 8.5          # fraisage/lamage pour tête de vis
TETE_P = 2.2          # profondeur du lamage

with BuildPart() as equerre:
    with BuildSketch(Plane.XZ):
        with BuildLine():
            Polyline((0, 0), (AILE, 0), (AILE, EPAISSEUR), (EPAISSEUR, EPAISSEUR),
                     (EPAISSEUR, AILE), (0, AILE), close=True)
        make_face()
    extrude(amount=-LARGEUR)
    # congé intérieur : l'arête à l'angle rentrant
    interieur = equerre.edges().filter_by(Axis.Y).sort_by_distance((EPAISSEUR, 0, EPAISSEUR))[0]
    fillet(interieur, radius=CONGE_INT)
    # perçages lamés dans chaque aile
    with Locations(Location((AILE * 0.62, LARGEUR / 2, EPAISSEUR))):
        CounterBoreHole(VIS_D / 2, TETE_D / 2, TETE_P, depth=EPAISSEUR)
    with Locations(Location((EPAISSEUR, LARGEUR / 2, AILE * 0.62), (0, 90, 0))):
        CounterBoreHole(VIS_D / 2, TETE_D / 2, TETE_P, depth=EPAISSEUR)

livrer(equerre.part, "00-test-equerre", RACINE / "pieces" / "00-test-equerre",
       titre="Test : équerre M4 30 mm")
