"""Génère docs/postmortem-traverse-playmobil.pdf (rapport de démarche, à partager)."""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

RACINE = Path(__file__).resolve().parents[1]
REF = RACINE / "references" / "30-60-3740"
SORTIE = RACINE / "docs" / "postmortem-traverse-playmobil.pdf"

F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", F + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVI", F + "DejaVuSans.ttf"))  # pas d italique installée sur le VPS
pdfmetrics.registerFont(TTFont("DVM", F + "DejaVuSansMono.ttf"))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVB")

ORANGE = colors.HexColor("#c8641e")
GRIS = colors.HexColor("#555555")
FOND = colors.HexColor("#f6f1ea")

s_titre = ParagraphStyle("t", fontName="DVB", fontSize=20, leading=25, textColor=ORANGE,
                         alignment=TA_CENTER, spaceAfter=4)
s_sous = ParagraphStyle("st", fontName="DV", fontSize=10.5, leading=14, textColor=GRIS,
                        alignment=TA_CENTER, spaceAfter=14)
s_h1 = ParagraphStyle("h1", fontName="DVB", fontSize=14, leading=18, textColor=ORANGE,
                      spaceBefore=12, spaceAfter=6)
s_h2 = ParagraphStyle("h2", fontName="DVB", fontSize=11, leading=14, spaceBefore=8, spaceAfter=4)
s_p = ParagraphStyle("p", fontName="DV", fontSize=9.5, leading=13.5, spaceAfter=5)
s_li = ParagraphStyle("li", parent=s_p, leftIndent=12, bulletIndent=2, spaceAfter=2.5)
s_leg = ParagraphStyle("leg", fontName="DVI", fontSize=8, leading=10, textColor=GRIS,
                       alignment=TA_CENTER, spaceAfter=8)
s_cell = ParagraphStyle("c", fontName="DV", fontSize=8.5, leading=11)
s_cellb = ParagraphStyle("cb", parent=s_cell, fontName="DVB")
s_prompt = ParagraphStyle("pr", fontName="DV", fontSize=9, leading=12.5, leftIndent=8,
                          rightIndent=8, backColor=FOND, borderPadding=6, spaceBefore=4,
                          spaceAfter=10)
s_code = ParagraphStyle("code", fontName="DVM", fontSize=6.6, leading=8.2)


def P(t, st=s_p):
    return Paragraph(t, st)


def puces(items):
    return [Paragraph(i, s_li, bulletText="•") for i in items]


def tableau(lignes, largeurs):
    data = [[Paragraph(c, s_cellb if r == 0 else s_cell) for c in ligne]
            for r, ligne in enumerate(lignes)]
    t = Table(data, colWidths=[w * mm for w in largeurs], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), FOND),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def img(chemin, largeur_mm):
    from PIL import Image as PI
    w, h = PI.open(chemin).size
    return Image(str(chemin), width=largeur_mm * mm, height=largeur_mm * mm * h / w)


def prompt(texte):
    return Paragraph(escape(texte).replace("\n", "<br/>"), s_prompt)


def pied(canvas, doc):
    canvas.saveState()
    canvas.setFont("DV", 7.5)
    canvas.setFillColor(GRIS)
    canvas.drawString(18 * mm, 10 * mm, "Post-mortem : traverse de tente Playmobil 30 60 3740, CAO par le code")
    canvas.drawRightString(192 * mm, 10 * mm, f"page {doc.page}")
    canvas.restoreState()


h = []
h += [P("Refaire une pièce Playmobil<br/>par la CAO en code", s_titre),
      P("Post-mortem d'une séance de travail avec un assistant IA (Claude Code) · 29 décembre 2026<br/>"
        "Pièce : traverse de tente, réf. 30 60 3740", s_sous)]

h += [P("En bref", s_h1)]
h += puces([
    "<b>Le besoin :</b> remplacer une pièce Playmobil manquante (la traverse noire à crochets qui relie "
    "les arceaux d'une tente) par une pièce imprimée en 3D, cotée et qui s'emboîte vraiment.",
    "<b>Le choix :</b> au lieu de générer un maillage avec une IA de génération 3D (Meshy), la pièce est "
    "<b>décrite en code Python paramétrique</b> (bibliothèque build123d). Chaque cote est une variable "
    "nommée qu'on modifie et on régénère la pièce en quelques secondes.",
    "<b>Le résultat :</b> une version 4 prête à imprimer en environ 1 h 30 de séance, dont la moitié pour "
    "installer l'outillage. Fichiers STEP (pour un logiciel de CAO comme Fusion 360), 3MF et STL (pour le "
    "trancheur), planche de vues PNG et visionneuse 3D web. Impression sans support.",
    "<b>Le statut :</b> la v4 n'est pas encore imprimée au moment de ce document. Le jeu de "
    "l'emboîtement sera réglé après le premier tirage.",
    "<b>Le coût :</b> environ 5 $ en équivalent tarif API (couvert ici par un abonnement), détail en partie 7.",
])

h += [P("Rendu Meshy et version en code", s_h2)]
ligne = Table([[img(REF / "meshy.png", 80), img(REF / "v4-iso.png", 80)]],
              colWidths=[90 * mm] * 2)
h += [ligne, P("À gauche, le maillage généré par Meshy (joli, mais approximatif et difficile à "
               "reprendre) ; à droite, la v4 en code (vue isométrique). La photo de la pièce "
               "d'origine n'est pas reproduite ici : elle provient d'un site de vente de pièces "
               "détachées.", s_leg)]

h += [P("1. Pourquoi du code plutôt qu'un générateur de maillage", s_h1)]
h += [P("Un générateur comme Meshy produit un <b>maillage</b> : des milliers de triangles « façon "
        "sculpture ». C'est bluffant pour une figurine ou un décor, mais pour une pièce qui doit "
        "s'emboîter au dixième près, c'est le mauvais outil : les cotes sont approximatives, et "
        "retoucher un trou de 8 × 5 mm dans un maillage est pénible.")]
h += [P("La CAO en code produit un <b>solide</b> (format STEP) : des faces, des arêtes et des cotes "
        "exactes. La règle de répartition retenue : <b>générateur IA pour l'organique et le "
        "décoratif, code pour le fonctionnel et le coté.</b>")]

h += [P("2. Les outils", s_h1)]
h += [tableau([
    ["Outil", "Rôle", "Remarque"],
    ["Claude Code (assistant IA)", "Écrit et exécute le code, mesure les photos, vérifie les fichiers",
     "Travaille dans un terminal, ici sur un serveur Linux distant."],
    ["Python 3.12 + uv", "Environnement isolé", "uv installe Python sans droits administrateur."],
    ["build123d", "Modélisation paramétrique (noyau OpenCascade)",
     "Alternative : CadQuery (même noyau, installé aussi)."],
    ["Export STEP / 3MF / STL", "STEP pour Fusion 360 ; 3MF (en mm) et STL pour le trancheur", "Inclus dans build123d."],
    ["VTK (paquet vtk-osmesa)", "Planche PNG de 4 vues, sans écran", "Le paquet vtk standard ne rend pas sans écran sur un serveur."],
    ["three.js", "Visionneuse 3D dans un navigateur", "Un seul fichier HTML, modèle embarqué."],
    ["trimesh", "Contrôle : maillage étanche, volume", "Demande aussi networkx et lxml pour lire le 3MF."],
    ["Google Drive", "Transmettre les fichiers", "Pour voir les pièces sans logiciel de CAO sous la main."],
], [42, 62, 70])]

h += [P("3. La démarche, pas à pas", s_h1)]
etapes = [
    ("Monter l'atelier et le prouver", "Installer l'environnement, puis concevoir une <b>pièce de test</b> "
     "(une équerre M4) pour valider toute la chaîne : export, relecture du STEP, maillages étanches, "
     "volume recalculé à la main et comparé (9 047 mm³ attendus, 9 047,4 relus). On ne commence la vraie "
     "pièce qu'une fois la chaîne prouvée."),
    ("Rassembler les références", "Une photo de la pièce d'origine, et des photos <b>avec une règle posée "
     "dessus</b> : l'endroit où la pièce s'assemble (le cadre noir), et un tirage plat qui donne le "
     "profil exact du trou traversant."),
    ("Mesurer sur les photos", "L'assistant agrandit les photos, superpose une grille de pixels et "
     "étalonne avec les graduations de la règle (environ 73 pixels par mm). Il recoupe deux photos "
     "différentes du même profil. Précision : ± 0,3 mm sur une photo prise bien de face, mais <b>± 1 mm "
     "dès qu'il y a de la perspective</b>."),
    ("Modéliser une v0 paramétrique", "Toutes les cotes en tête de script, chacune étiquetée "
     "« mesurée » ou « estimée ». La pièce est pensée pour l'impression dès le départ."),
    ("Confronter aux mesures réelles", "Le propriétaire de la pièce mesure ce qui compte (au pied à "
     "coulisse si possible). L'assistant signale les incohérences au lieu de les deviner."),
    ("Itérer", "Chaque correction = quelques variables modifiées, régénération, contrôle, nouvelle "
     "planche de vues. Cinq versions en tout (v0 à v4)."),
    ("Imprimer, puis régler le jeu", "Un tirage test complet (la pièce est courte), puis ajustement d'un "
     "seul paramètre de jeu si l'emboîtement serre ou ballotte."),
]
for i, (t, d) in enumerate(etapes, 1):
    h.append(Paragraph(f"<b>{t}.</b> {d}", s_li, bulletText=f"{i}."))

h += [Spacer(1, 4), KeepTogether([img(REF / "mesure-grille.png", 80),
      P("Mesure du profil du trou : grille de pixels superposée, règle comme étalon.", s_leg)])]

h += [KeepTogether([P("4. Les versions successives", s_h1), tableau([
    ["Version", "Ce qui a changé", "Pourquoi"],
    ["v0", "Trou 8,7 × 5,1 mm, entraxe 97,5 mm, douilles de 10 mm (estimé)",
     "Première version, cotes mesurées sur photos."],
    ["v1", "Trou 8 × 5 mm, languette 1,8 × 2,5 mm, entraxe 92 mm",
     "Mesures réelles du propriétaire : elles priment sur les photos."],
    ["v2", "Languette en bas ; douilles de 35 mm ; pièce centrée et imprimée sur sa face du dessous",
     "Orientation précisée. Les 35 mm venaient d'une faute de frappe (17,5 au lieu de 7,5)."],
    ["v3", "Douilles de 15,5 mm (2 × 7,5 + 0,5 de marge)", "Correction de la faute de frappe."],
    ["v4", "Âme 3 mm (au lieu de 2), semelle 9 × 2 mm (au lieu de 5 × 1,5), crochets 3 mm",
     "Traverse jugée trop fragile : renforcée."],
], [18, 84, 72])])]
h += [P("Cotes finales (v4) : 103,8 × 15,5 × 14,6 mm, 5,1 cm³. Trou traversant 8 × 5 mm, grand côté "
        "dans le sens de la traverse, languette 1,8 × 2,5 mm qui monte du bas. Entraxe des trous "
        "92 mm (88 mm entre les arceaux).")]

h += [P("5. Ce qui a marché, ce qui a coincé", s_h1)]
h += [P("Ce qui a marché", s_h2)]
h += puces([
    "<b>Prouver la chaîne sur une pièce bidon</b> avant la vraie : tous les problèmes d'installation "
    "ont été réglés sur l'équerre, pas sur la pièce utile.",
    "<b>Étiqueter chaque cote</b> (« mesurée » / « estimée ») : on sait immédiatement quoi faire "
    "vérifier.",
    "<b>Penser l'impression dès la v0</b> : tout part d'une face plane, les trous sont horizontaux "
    "avec la languette en bas, donc aucun porte-à-faux et aucun support.",
    "<b>Contrôler chaque export</b> : solide valide, STEP relu, maillages étanches, volume cohérent.",
    "<b>Montrer avant d'imprimer</b> : une planche 4 vues suffit pour repérer la v2 « haltère » "
    "(douilles de 35 mm) au premier coup d'œil.",
])
h += [P("Ce qui a coincé", s_h2)]
h += puces([
    "<b>Les photos ne remplacent pas le pied à coulisse :</b> l'entraxe mesuré sur photo (97,5 mm) "
    "était faux de 5,5 mm à cause de la perspective. Une seule mesure physique a tout corrigé.",
    "<b>L'orientation est la vraie difficulté :</b> savoir quel côté du trou est dans le sens de la "
    "traverse, où est la languette, de quel côté entrent les arceaux. Un croquis ou une phrase "
    "précise fait gagner deux allers-retours.",
    "<b>Une faute de frappe dans une cote</b> (17,5 au lieu de 7,5) produit une pièce absurde mais "
    "valide. Seul le rendu visuel l'a révélée.",
    "<b>Installation sur serveur sans droits administrateur :</b> python3 -m venv échoue (utiliser "
    "uv), le paquet vtk standard ne sait pas faire de rendu sans écran (utiliser vtk-osmesa depuis "
    "wheels.vtk.org). Sur un PC Windows ou un Mac avec écran, ces deux pièges n'existent pas.",
])

h += [PageBreak(), P("6. Les prompts essentiels", s_h1)]
h += [P("Les messages ci-dessous sont des modèles à réutiliser, reformulés à partir de la séance réelle. "
        "Remplacez ce qui est entre crochets.")]
h += [P("Prompt 1 : monter l'atelier", s_h2), prompt(
    "Monte-moi un environnement de CAO par le code : build123d dans un environnement Python isolé, "
    "avec export STEP (pour Fusion 360) et STL/3MF (pour l'impression). Prévois aussi un moyen de me "
    "montrer les pièces sans logiciel de CAO : une planche PNG de 4 vues et une visionneuse 3D dans "
    "un navigateur. Prouve que toute la chaîne marche avec une pièce de test (par exemple une équerre "
    "percée) : solide valide, STEP relu, maillages étanches, volume vérifié à la main. Range tout "
    "dans [dossier de projet], pas dans un dossier temporaire.")]
h += [P("Prompt 2 : décrire la pièce", s_h2), prompt(
    "Ma première pièce : [nom et référence]. Les images sont dans [dossier] : une photo de la pièce "
    "d'origine, et des photos avec une règle posée dessus pour les mesures. La pièce à refaire est "
    "[laquelle, de quelle couleur]. [Telle photo] montre où elle s'assemble. Le trou doit être "
    "traversant et avoir le même profil que [telle référence].\n"
    "Mesure ce que tu peux sur les photos, en indiquant ta précision. Conçois-la en code "
    "paramétrique, toutes les cotes en tête de fichier, chacune marquée « mesurée » ou « estimée ». "
    "Pense l'orientation d'impression pour éviter les supports. Si une cote ne colle pas avec une "
    "autre, dis-le au lieu de deviner, et demande-moi les mesures qui manquent.")]
h += [P("Prompt 3 : corriger avec les vraies mesures", s_h2), prompt(
    "Je mesure [X] mm entre [A] et [B], [Y] mm entre [C] et [D]. Le trou fait [L] × [l] mm, la "
    "languette [a] × [b] mm. Le grand côté du trou est dans le sens de la longueur, avec la "
    "languette en bas. La partie qui s'emboîte fait [Z] mm de long.")]
h += [P("Prompt 4 : renforcer", s_h2), prompt(
    "Élargis un peu la traverse sur la partie longue, pour qu'elle soit plus solide. Ne touche pas "
    "aux douilles ni aux trous.")]
h += [P("Prompt 5 : après le tirage test", s_h2), prompt(
    "J'ai imprimé la pièce en [matière]. L'arceau entre [trop dur / juste / ça ballotte], la "
    "languette [se cale / ne se cale pas], les crochets sont [bien placés / à déplacer de N mm]. "
    "Ajuste le jeu et sors-moi la version définitive.")]
h += [P("Conseils pour vos propres prompts", s_h2)]
h += puces([
    "Donnez les <b>mesures physiques</b> dès que possible : elles priment sur tout ce qui est lu sur "
    "une photo.",
    "Dites <b>comment la pièce se monte</b> (quel côté, dans quel sens, ce qui entre où) : c'est la "
    "source d'erreur numéro un.",
    "Demandez <b>une planche de vues à chaque version</b> et regardez-la vraiment avant d'imprimer.",
    "Exigez que l'assistant <b>vérifie</b> chaque export (validité, étanchéité, volume) et qu'il "
    "<b>signale</b> les incohérences au lieu de les combler en silence.",
])

h += [PageBreak(), P("7. Coût de la séance", s_h1)]
h += [P("Mesuré sur le journal réel de la séance (75 appels au modèle Claude Opus 5.5), au tarif public "
        "de l'API Anthropic :")]
h += [KeepTogether(tableau([
    ["Poste", "Tokens", "Coût"],
    ["Contexte relu depuis le cache", "10 997 621", "2,20 $"],
    ["Contexte écrit en cache (1 h)", "228 414", "1,83 $"],
    ["Sortie visible (texte, code, appels d'outils)", "≈ 22 000", "≈ 0,44 $"],
    ["Réflexion du modèle", "≈ 39 000", "≈ 0,78 $"],
    ["<b>Total</b>", "", "<b>≈ 5,25 $</b>"],
], [90, 40, 30]))]
h += [P("Sans le cache du fournisseur, la même séance aurait coûté environ 46 $. Avec un abonnement "
        "(Claude Pro ou Max), on ne paie rien au token. Les trois quarts du coût viennent du contexte "
        "relu à chaque appel : moins on branche de connecteurs inutiles à la séance, moins elle coûte.")]

h += [P("8. Pour refaire la même chose", s_h1)]
h += [Preformatted(
    "# 1. Installer uv puis l'environnement (Linux / macOS ; sous Windows : voir docs.astral.sh/uv)\n"
    "curl -LsSf https://astral.sh/uv/install.sh | sh\n"
    "uv venv --python 3.12 .venv\n"
    "VIRTUAL_ENV=.venv uv pip install build123d trimesh networkx lxml pyvista\n"
    "# Sur un serveur sans écran seulement :\n"
    "VIRTUAL_ENV=.venv uv pip uninstall vtk\n"
    "VIRTUAL_ENV=.venv uv pip install vtk-osmesa --extra-index-url https://wheels.vtk.org\n\n"
    "# 2. Organisation du projet\n"
    "outils/livrer.py           exports + rendus + visionneuse (annexe A)\n"
    "pieces/NN_nom.py           un script par pièce, paramètres en tête (annexe B)\n"
    "pieces/NN-nom/             les livrables de la pièce\n\n"
    "# 3. Générer une pièce\n"
    ".venv/bin/python pieces/01_playmobil_support_tente.py",
    ParagraphStyle("pre", fontName="DVM", fontSize=7.8, leading=10, backColor=FOND,
                   borderPadding=6, spaceBefore=4, spaceAfter=8))]
h += [P("Avec un assistant comme Claude Code, il suffit de lui donner le prompt 1 : il fait "
        "l'installation lui-même. Les deux scripts en annexe servent de point de départ : changez "
        "les paramètres en tête de l'annexe B pour une autre pièce du même genre, ou demandez à "
        "l'assistant d'en écrire un nouveau sur le même modèle.")]

for titre, fichier in [("Annexe A : outils/livrer.py", RACINE / "outils/livrer.py"),
                       ("Annexe B : pieces/01_playmobil_support_tente.py (v4)",
                        RACINE / "pieces/01_playmobil_support_tente.py")]:
    h += [PageBreak(), P(titre, s_h1)]
    h += [Preformatted(fichier.read_text(encoding="utf-8"), s_code)]

doc = SimpleDocTemplate(str(SORTIE), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                        topMargin=16 * mm, bottomMargin=18 * mm,
                        title="Post-mortem : traverse de tente Playmobil par la CAO en code",
                        author="Cyrille, avec Claude Code")
doc.build(h, onFirstPage=pied, onLaterPages=pied)
print(SORTIE)
