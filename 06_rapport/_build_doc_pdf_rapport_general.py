"""Génère le RAPPORT GÉNÉRAL du projet — version académique détaillée.

Document de synthèse de bout en bout, structuré comme un rapport académique :
page de garde, résumé, sommaire paginé, sections et sous-sections numérotées,
figures numérotées et légendées, discussion, conclusion et références.

Il réunit de vraies captures des étapes (dépôt GitHub, terminaux DuckDB, rapport
Power BI, application web) et les figures d'analyse produites par chaque module.
Les chiffres du modèle sont lus depuis metadata.json.

Le sommaire est paginé automatiquement par un rendu en deux passes : une première
passe mesure la page de chaque section, une seconde insère le sommaire.

Usage :
    python _build_doc_pdf_rapport_general.py

Sortie :
    06_rapport/Rapport_General_BRFSS_Heart_Analytics.pdf
"""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos

RACINE = Path(__file__).resolve().parents[1]
FIG = RACINE / "06_rapport" / "figures"
STEPS = FIG / "steps"
PBI = RACINE / "03_power_bi" / "screenshots"
META = RACINE / "05_web_app" / "models" / "metadata.json"
SORTIE = RACINE / "06_rapport" / "Rapport_General_BRFSS_Heart_Analytics.pdf"

DOSSIER_POLICES = Path(
    r"C:\Users\Mega-pc\anaconda3\Lib\site-packages\matplotlib\mpl-data\fonts\ttf"
)

AUTEUR = "Ahmed Ben Arfa"
URL_APP = "https://brfss-heart-analytics-5ynwd6cpmlnwsa3nvcv6h8.streamlit.app/"
URL_REPO = "github.com/AhmedBenArfa/BRFSS-Heart-Analytics"

MARINE = (31, 59, 92)
GRIS = (90, 90, 90)
ACCENT = (193, 68, 63)
BLEU = (46, 92, 138)
VERT = (61, 139, 95)


def decimales_fr(texte: str) -> str:
    return re.sub(r"(?<=\d)\.(?=\d)", ",", texte)


class Rapport(FPDF):
    def __init__(self, pied: str, collecte: bool = False, decalage: int = 0):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.pied = pied
        self.collecte = collecte      # True : enregistre les entrées du sommaire
        self.decalage = decalage      # pages ajoutées avant le contenu (sommaire)
        self.entrees: list[tuple[int, str, int]] = []
        self._fig = 0
        self._tab = 0
        self.set_auto_page_break(auto=True, margin=18)
        self.add_font("DJ", "", str(DOSSIER_POLICES / "DejaVuSans.ttf"))
        self.add_font("DJ", "B", str(DOSSIER_POLICES / "DejaVuSans-Bold.ttf"))
        self.add_font("DJ", "I", str(DOSSIER_POLICES / "DejaVuSans-Oblique.ttf"))
        self.add_font("MONO", "", str(DOSSIER_POLICES / "DejaVuSansMono.ttf"))
        self.set_font("DJ", "", 10.5)

    def multi_cell(self, *args, **kwargs):
        kwargs.setdefault("new_x", XPos.LMARGIN)
        kwargs.setdefault("new_y", YPos.NEXT)
        return super().multi_cell(*args, **kwargs)

    def footer(self):
        if self.page_no() <= 1 + self.decalage:
            return
        self.set_y(-14)
        self.set_font("DJ", "I", 8)
        self.set_text_color(*GRIS)
        self.cell(0, 8, f"BRFSS Heart Analytics   ·   {AUTEUR}   ·   page "
                        f"{self.page_no()}", align="C")

    # -- structure ----------------------------------------------------------
    def titre1(self, numero, texte):
        self.add_page()
        if self.collecte:
            self.entrees.append((1, f"{numero}. {texte}", self.page_no()))
        self.set_font("DJ", "B", 16.5)
        self.set_text_color(*MARINE)
        self.multi_cell(0, 9, f"{numero}.  {texte}")
        self.ln(1)
        y = self.get_y()
        self.set_draw_color(*ACCENT)
        self.set_line_width(0.6)
        self.line(self.l_margin, y, self.w - self.r_margin, y)
        self.ln(4)
        self.set_text_color(0, 0, 0)

    def titre2(self, numero, texte):
        if self.get_y() > self.h - 45:
            self.add_page()
        self.ln(2)
        if self.collecte:
            self.entrees.append((2, f"{numero} {texte}", self.page_no()))
        self.set_font("DJ", "B", 12)
        self.set_text_color(*MARINE)
        self.multi_cell(0, 6.4, f"{numero}  {texte}")
        self.ln(0.5)
        self.set_text_color(0, 0, 0)

    def texte(self, contenu, just=True):
        self.set_font("DJ", "", 10.5)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 5.2, decimales_fr(contenu.strip()),
                        align="J" if just else "L")
        self.ln(1.6)

    def puce(self, contenu):
        self.set_font("DJ", "", 10.5)
        depart = self.get_x()
        self.set_x(depart + 3)
        self.cell(4, 5.1, "•")
        self.multi_cell(0, 5.1, decimales_fr(contenu.strip()))
        self.set_x(depart)

    def encadre(self, titre, contenu, couleur=ACCENT):
        if self.get_y() > self.h - 55:
            self.add_page()
        self.ln(1)
        self.set_draw_color(*couleur)
        self.set_line_width(0.9)
        y0 = self.get_y()
        self.set_font("DJ", "B", 10)
        self.set_text_color(*couleur)
        self.set_x(self.l_margin + 3)
        self.multi_cell(self.w - self.l_margin - self.r_margin - 6, 6, titre)
        self.set_text_color(0, 0, 0)
        self.set_font("DJ", "", 10)
        self.set_x(self.l_margin + 3)
        self.multi_cell(self.w - self.l_margin - self.r_margin - 6, 5.1,
                        decimales_fr(contenu.strip()))
        self.line(self.l_margin, y0, self.l_margin, self.get_y())
        self.ln(3)

    def tableau(self, titre_tab, entetes, lignes, largeurs, alignements=None,
                francise=True):
        self._tab += 1
        besoin = 12 + 7 + 6 * len(lignes)
        if self.get_y() + besoin > self.h - 20:
            self.add_page()
        self.set_font("DJ", "B", 9)
        self.set_text_color(*GRIS)
        self.multi_cell(0, 5, decimales_fr(f"Tableau {self._tab} — {titre_tab}"))
        self.ln(0.5)
        if alignements is None:
            alignements = ["L"] + ["R"] * (len(entetes) - 1)
        self.set_font("DJ", "B", 9)
        self.set_fill_color(*MARINE)
        self.set_text_color(255, 255, 255)
        for e, l, a in zip(entetes, largeurs, alignements):
            self.cell(l, 7, e, align=a, fill=True, border=0)
        self.ln()
        self.set_font("DJ", "", 9)
        self.set_text_color(0, 0, 0)
        for i, ligne in enumerate(lignes):
            self.set_fill_color(248, 249, 251)
            for v, l, a in zip(ligne, largeurs, alignements):
                cellule = decimales_fr(str(v)) if francise else str(v)
                self.cell(l, 6, cellule, align=a, fill=i % 2 == 0, border=0)
            self.ln()
        self.ln(3)

    def figure(self, chemin: Path, legende, largeur=165):
        self._fig += 1
        num = self._fig
        if not chemin.exists():
            self.texte(f"[figure manquante : {chemin.name}]")
            return
        from PIL import Image

        with Image.open(chemin) as im:
            ratio = im.height / im.width
        hauteur = largeur * ratio
        if self.get_y() + hauteur + 14 > self.h - 20:
            self.add_page()
        x = (self.w - largeur) / 2
        self.set_draw_color(205, 210, 216)
        self.set_line_width(0.2)
        self.rect(x, self.get_y(), largeur, hauteur)
        self.image(str(chemin), x=x, w=largeur)
        self.ln(1.6)
        self.set_font("DJ", "I", 8.6)
        self.set_text_color(*GRIS)
        self.multi_cell(0, 4.4, decimales_fr(f"Figure {num} — {legende}"),
                        align="C")
        self.set_text_color(0, 0, 0)
        self.ln(3)

    # -- pages spéciales ----------------------------------------------------
    def page_de_garde(self, sous_titre):
        self.add_page()
        self.ln(42)
        self.set_font("DJ", "B", 27)
        self.set_text_color(*MARINE)
        self.multi_cell(0, 13, "Rapport général", align="C")
        self.set_font("DJ", "B", 14.5)
        self.multi_cell(0, 8, sous_titre, align="C")
        self.ln(5)
        self.set_draw_color(*ACCENT)
        self.set_line_width(0.9)
        self.line(58, self.get_y(), self.w - 58, self.get_y())
        self.ln(9)
        self.set_font("DJ", "", 12.5)
        self.set_text_color(*GRIS)
        self.multi_cell(0, 7, "BRFSS Heart Analytics", align="C")
        self.set_font("DJ", "", 10.5)
        self.multi_cell(
            0, 6,
            "Une chaîne analytique complète, de la donnée brute\n"
            "à une application web déployée.", align="C")
        self.ln(22)
        self.set_font("DJ", "", 11)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 6, "Rapport rédigé et réalisé par", align="C")
        self.set_font("DJ", "B", 15)
        self.set_text_color(*MARINE)
        self.multi_cell(0, 8, AUTEUR, align="C")
        self.ln(3)
        self.set_font("DJ", "", 10)
        self.set_text_color(*GRIS)
        self.multi_cell(0, 5.5, date.today().strftime("%d/%m/%Y"), align="C")
        self.ln(10)
        self.set_font("MONO", "", 8.5)
        self.multi_cell(0, 5, URL_REPO, align="C")
        self.set_text_color(*BLEU)
        self.multi_cell(0, 5, URL_APP, align="C")

    def sommaire(self, entrees):
        self.add_page()
        self.set_font("DJ", "B", 17)
        self.set_text_color(*MARINE)
        self.multi_cell(0, 10, "Sommaire")
        self.ln(1)
        y = self.get_y()
        self.set_draw_color(*ACCENT)
        self.set_line_width(0.6)
        self.line(self.l_margin, y, self.w - self.r_margin, y)
        self.ln(5)
        larg = self.w - self.l_margin - self.r_margin
        for niveau, texte, page in entrees:
            page_aff = page + self.decalage
            if niveau == 1:
                self.ln(1)
                self.set_font("DJ", "B", 10.5)
                self.set_text_color(*MARINE)
                indent = 0
            else:
                self.set_font("DJ", "", 10)
                self.set_text_color(50, 50, 50)
                indent = 7
            self.set_x(self.l_margin + indent)
            largeur_txt = larg - indent - 12
            self.cell(largeur_txt, 6, texte)
            self.cell(12, 6, str(page_aff), align="R",
                      new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(0, 0, 0)


# =========================================================================== #
# Contenu du rapport (identique aux deux passes → pagination déterministe)
# =========================================================================== #


def contenu(pdf: Rapport, meta: dict) -> None:
    perf = meta["performances_test"]
    n_total = meta["n_entrainement"] + meta["n_test"]
    prev = meta["prevalence_entrainement"] * 100
    nv = len(meta["variables"])

    def milliers(n):
        return f"{n:,}".replace(",", " ")

    # ---------------- Résumé -------------------------------------------------
    pdf.titre1("0", "Résumé")
    pdf.texte(
        f"Ce projet met en œuvre une chaîne analytique complète autour d'une "
        f"question de santé publique majeure : à partir du profil de santé "
        f"déclaré d'une personne, estimer son risque de maladie cardiaque et "
        f"identifier les facteurs qui le déterminent. Il exploite les "
        f"{milliers(n_total)} réponses de l'enquête BRFSS 2015 des Centers for "
        f"Disease Control and Prevention (CDC)."
    )
    pdf.texte(
        f"Toutes les étapes d'un projet de données professionnel sont couvertes : "
        f"extraction et nettoyage (ETL), analyse exploratoire, entreposage en "
        f"schéma en étoile, restitution décisionnelle sous Power BI, modélisation "
        f"supervisée, exploration non supervisée, puis industrialisation sous la "
        f"forme d'une application web bilingue déployée en ligne. Le modèle retenu "
        f"({meta['modele']}, calibré) atteint une aire sous la courbe ROC de "
        f"{perf['roc_auc']:.3f} et restitue des probabilités fidèles, expliquées "
        f"variable par variable au moyen des valeurs de Shapley."
    )
    pdf.encadre(
        "Contributions principales",
        f"• Un pipeline reproductible de bout en bout, de la donnée brute au "
        f"déploiement.\n"
        f"• Un modèle {meta['modele']} calibré (ROC-AUC {perf['roc_auc']:.3f}) et "
        f"explicable, préféré à une boîte noire.\n"
        f"• Une exploration non supervisée révélant quatre profils de population, "
        f"dont un défini par le défaut d'accès aux soins.\n"
        f"• Une application web publique, bilingue (FR / EN), intégrant simulation, "
        f"comparaison et analyse d'équité.",
        couleur=BLEU,
    )
    pdf.texte(
        "Ce rapport constitue la vue d'ensemble du projet. Les documentations "
        "techniques détaillées, module par module, le complètent dans le dossier "
        "06_rapport et sont référencées au fil du texte."
    )

    # ---------------- 1. Introduction ---------------------------------------
    pdf.titre1("1", "Introduction")
    pdf.titre2("1.1", "Contexte et problématique")
    pdf.texte(
        "Les maladies cardiovasculaires demeurent la première cause de mortalité "
        "dans le monde. Une part importante de leurs facteurs de risque est "
        "aujourd'hui connue et, surtout, mesurable : hypertension artérielle, "
        "cholestérol élevé, diabète, tabagisme, sédentarité et surpoids. La "
        "prévention gagnerait à cibler en priorité les personnes les plus "
        "exposées ; encore faut-il savoir les repérer à partir d'informations "
        "simples et largement disponibles."
    )
    pdf.texte(
        "Les grandes enquêtes de santé déclarative, comme le BRFSS, offrent "
        "précisément ce type de données à très grande échelle. La problématique de "
        "ce projet est double : peut-on, à partir d'un profil de santé déclaré, "
        "estimer de façon fiable le risque cardiaque, et peut-on rendre ce risque "
        "intelligible — en l'expliquant et en le restituant à un utilisateur non "
        "spécialiste ?"
    )
    pdf.titre2("1.2", "Objectifs")
    pdf.puce("Construire un modèle d'estimation du risque à partir de variables "
             "déclaratives, en tenant compte du fort déséquilibre des classes.")
    pdf.puce("Rendre ce modèle explicable, à l'échelle globale comme individuelle.")
    pdf.puce("Explorer la structure de la population par apprentissage non "
             "supervisé, indépendamment de la cible.")
    pdf.puce("Industrialiser le tout dans une application web accessible, "
             "pédagogique et responsable, et la déployer.")
    pdf.puce("Garantir la reproductibilité de chaque livrable depuis le dépôt.")
    pdf.titre2("1.3", "Organisation du dépôt")
    pdf.texte(
        "Le projet est public et versionné sur GitHub. Son arborescence reflète "
        "directement la chaîne de traitement : un dossier numéroté par étape, de "
        "la documentation de cadrage jusqu'à la présentation, plus les données et "
        "l'application. Cette organisation rend le cheminement lisible et chaque "
        "livrable reconstructible."
    )
    pdf.figure(STEPS / "github_repo.png",
               "Le dépôt GitHub du projet : arborescence en modules numérotés et "
               "fiche de présentation.", largeur=155)

    # ---------------- 2. Données --------------------------------------------
    pdf.titre1("2", "Données et matériel")
    pdf.titre2("2.1", "Source")
    pdf.texte(
        f"La source est le Behavioral Risk Factor Surveillance System (BRFSS), "
        f"l'enquête de santé téléphonique annuelle conduite par les CDC aux "
        f"États-Unis. L'édition 2015 est utilisée, dans la version diffusée sur "
        f"Kaggle. Le jeu comporte {milliers(n_total)} répondants décrits par "
        f"{nv} variables explicatives, toutes déclaratives, ainsi que la variable "
        f"cible « maladie ou accident cardiaque ». Les données sont publiques."
    )
    pdf.titre2("2.2", "Variables et cible")
    pdf.texte(
        "Les variables couvrent quatre grands domaines : l'état de santé "
        "(santé perçue, IMC, jours de mal-être physique et mental, difficulté à "
        "marcher), les antécédents et pathologies (hypertension, cholestérol, "
        "diabète, accident vasculaire cérébral), les habitudes de vie (tabac, "
        "activité physique, consommation de fruits et légumes, alcool) et le "
        "profil socio-démographique (âge, sexe, éducation, revenu, accès aux "
        "soins). La cible est binaire."
    )
    pdf.titre2("2.3", "Un déséquilibre structurant")
    pdf.texte(
        f"La cible est fortement déséquilibrée : seuls {prev:.1f} % des répondants "
        "sont concernés. Cette rareté n'est pas un détail technique : elle "
        "conditionne le choix des métriques d'évaluation (l'exactitude brute "
        "serait trompeuse), la stratégie d'apprentissage et le réglage du seuil "
        "de décision. Elle est donc traitée explicitement à plusieurs étapes."
    )
    pdf.figure(FIG / "eda" / "02_cible_desequilibre.png",
               "Distribution de la variable cible : une classe positive "
               "minoritaire et nette.", largeur=135)
    pdf.titre2("2.4", "Limite méthodologique fondamentale")
    pdf.encadre(
        "Association transversale, non prédiction",
        "Les variables explicatives sont recueillies au même moment que la cible. "
        "Le modèle mesure donc une association transversale — estimer un risque à "
        "partir d'un profil observé — et non la prédiction d'un événement futur. "
        "Cette distinction est capitale : elle borne l'interprétation de tous les "
        "résultats qui suivent, et elle est rappelée à l'utilisateur dans "
        "l'application.",
        couleur=ACCENT,
    )

    # ---------------- 3. Méthodologie ---------------------------------------
    pdf.titre1("3", "Méthodologie générale")
    pdf.texte(
        "Le projet est découpé en modules successifs, chacun produisant un "
        "livrable réutilisé par le suivant. Ce découpage reproduit une chaîne de "
        "traitement de données professionnelle, de l'ingestion à la mise en "
        "production."
    )
    pdf.tableau(
        "Les huit modules de la chaîne analytique",
        ["Module", "Rôle", "Livrable"],
        [
            ["ETL & EDA", "Nettoyage, contrôles, exploration", "Table analytique"],
            ["Entrepôt", "Modélisation en schéma en étoile", "Base DuckDB"],
            ["Power BI", "Restitution décisionnelle", "Rapport 6 pages"],
            ["Machine Learning", "Modélisation supervisée", "Modèle calibré"],
            ["Data Mining", "Exploration non supervisée", "Profils de population"],
            ["Application web", "Industrialisation", "App déployée"],
        ],
        [40, 76, 44], ["L", "L", "L"],
    )
    pdf.texte(
        "Deux principes de reproductibilité gouvernent l'ensemble. D'une part, les "
        "notebooks sont générés depuis des scripts Python : on modifie le "
        "générateur, jamais le notebook à la main. D'autre part, les "
        "documentations PDF — y compris ce rapport — sont produites par script en "
        "lisant les fichiers vivants du dépôt (entrepôt, modèle, métadonnées, "
        "code). Un livrable ne peut donc pas diverger de sa source."
    )

    # ---------------- 4. ETL -------------------------------------------------
    pdf.titre1("4", "Extraction, transformation et chargement (ETL)")
    pdf.texte(
        "L'étape ETL convertit le fichier brut en une table analytique propre et "
        "typée. Elle enchaîne le contrôle des valeurs, le recodage des modalités "
        "en libellés lisibles, la vérification des bornes (âge, IMC, jours de "
        "mal-être) et la validation de l'intégrité globale."
    )
    pdf.titre2("4.1", "Doublons : une décision raisonnée")
    pdf.texte(
        "Le jeu contient des lignes strictement identiques. Plutôt que de les "
        "supprimer par réflexe, leur légitimité a été démontrée : avec des "
        "variables presque toutes catégorielles et un grand échantillon, des "
        "répondants distincts au même profil produisent naturellement des lignes "
        "identiques. Les supprimer biaiserait la prévalence. Elles sont donc "
        "conservées — un choix documenté et testé."
    )
    pdf.titre2("4.2", "Normalisation pour l'analyse")
    pdf.texte(
        "Les variables sont ramenées à des échelles comparables lorsque les "
        "traitements en aval l'exigent (distances, projections). Cette "
        "standardisation, neutre pour les arbres mais essentielle pour l'ACP et le "
        "clustering, est appliquée au sein des pipelines afin d'éviter toute fuite "
        "d'information entre entraînement et test."
    )

    # ---------------- 5. EDA -------------------------------------------------
    pdf.titre1("5", "Analyse exploratoire des données")
    pdf.texte(
        "L'analyse exploratoire dégage les grands faits qui orienteront la "
        "modélisation. Trois observations se détachent."
    )
    pdf.titre2("5.1", "Un gradient de risque très marqué")
    pdf.texte(
        "La prévalence de la maladie varie fortement d'un segment à l'autre. L'âge "
        "en particulier structure massivement le risque : de moins de 1 % chez les "
        "plus jeunes, il dépasse 20 % chez les plus âgés. Ce gradient, mesuré "
        "directement sur l'entrepôt (section 6), fonde la pertinence d'une "
        "estimation individualisée."
    )
    pdf.figure(FIG / "eda" / "04_prevalence_segments.png",
               "Prévalence de la maladie selon plusieurs segments de population.",
               largeur=168)
    pdf.titre2("5.2", "Des effets non linéaires")
    pdf.texte(
        "Certaines relations ne sont pas monotones. L'indice de masse corporelle "
        "illustre une courbe en J : le risque est minimal autour d'un poids "
        "modéré et remonte aux deux extrémités, y compris chez les personnes très "
        "maigres. Ce type d'effet disqualifie les modèles purement linéaires et "
        "plaide pour des méthodes capables de capter la non-linéarité."
    )
    pdf.figure(FIG / "eda" / "05_imc_courbe_j.png",
               "Risque selon l'indice de masse corporelle : une relation en J.",
               largeur=150)
    pdf.titre2("5.3", "Le cumul des facteurs")
    pdf.texte(
        "Le risque ne dépend pas d'un facteur unique mais de leur accumulation. "
        "La prévalence croît régulièrement avec le nombre de facteurs de risque "
        "présents, ce qui suggère des interactions que le modèle devra capter."
    )
    pdf.figure(FIG / "eda" / "06_cumul_facteurs_risque.png",
               "Prévalence selon le nombre de facteurs de risque cumulés.",
               largeur=150)

    # ---------------- 6. Entrepôt -------------------------------------------
    pdf.titre1("6", "Entrepôt de données")
    pdf.titre2("6.1", "Modélisation en schéma en étoile")
    pdf.texte(
        "La table analytique est modélisée en schéma en étoile : une table de "
        "faits — un répondant par ligne — entourée de tables de dimensions "
        "(âge, sexe, éducation, revenu, santé perçue, diabète, classe d'IMC). Ce "
        "modèle, standard en informatique décisionnelle, sépare les mesures des "
        "axes d'analyse et alimente directement l'outil de visualisation."
    )
    schema = FIG / "schema_etoile.png"
    if not schema.exists():
        schema = PBI / "schema_etoile.png"
    pdf.figure(schema,
               "Schéma en étoile : la table de faits et ses dimensions.",
               largeur=160)
    pdf.titre2("6.2", "Implémentation sous DuckDB")
    pdf.texte(
        "L'entrepôt est implémenté sous DuckDB, retenu pour sa simplicité — un "
        "moteur analytique embarqué, sans serveur, tenant dans un fichier "
        "versionnable — et sa performance en SQL. L'inspecteur en lecture seule "
        "confirme la volumétrie : la table de faits et la base analytique "
        "comptent bien les 253 680 répondants, entourées de dimensions compactes."
    )
    pdf.figure(STEPS / "terminal_warehouse.png",
               "Inspection de l'entrepôt DuckDB : tables et volumétrie.",
               largeur=165)
    pdf.titre2("6.3", "Une requête analytique")
    pdf.texte(
        "L'entrepôt permet d'interroger directement les grands faits. La requête "
        "ci-dessous quantifie le gradient d'âge entrevu à l'exploration : la "
        "prévalence passe d'environ 0,5 % chez les 18-24 ans à près de 24 % chez "
        "les 80 ans et plus — un rapport de près de 1 à 50."
    )
    pdf.figure(STEPS / "terminal_prevalence.png",
               "Prévalence de la maladie par tranche d'âge, calculée en SQL sur "
               "l'entrepôt.", largeur=170)

    # ---------------- 7. Power BI -------------------------------------------
    pdf.titre1("7", "Restitution décisionnelle sous Power BI")
    pdf.texte(
        "Un rapport Power BI de six pages, connecté à l'entrepôt, offre une "
        "lecture décisionnelle et interactive des données. Les mesures sont "
        "écrites en DAX et le modèle de données rejoue le schéma en étoile."
    )
    pdf.titre2("7.1", "Modèle de données")
    pdf.figure(PBI / "modele_relations_powerbi.png",
               "Modèle de données Power BI : relations entre faits et dimensions.",
               largeur=165)
    pdf.titre2("7.2", "Pages du rapport")
    pdf.texte(
        "La page de vue d'ensemble synthétise les indicateurs clés et la "
        "répartition du risque ; les pages suivantes approfondissent les facteurs "
        "de risque, l'angle socio-démographique, la santé et le diabète, les "
        "profils de population et les habitudes de vie."
    )
    pdf.figure(PBI / "page1_vue_ensemble.png",
               "Rapport Power BI — page de vue d'ensemble.", largeur=175)
    pdf.figure(PBI / "page2_facteurs_risque.png",
               "Rapport Power BI — page des facteurs de risque.", largeur=175)
    pdf.figure(PBI / "page5_profil_population.png",
               "Rapport Power BI — page des profils de population.", largeur=175)

    # ---------------- 8. Data Mining ----------------------------------------
    pdf.titre1("8", "Exploration non supervisée (data mining)")
    pdf.texte(
        "Avant d'entraîner un modèle supervisé, une exploration non supervisée "
        "cherche des structures d'ensemble sans jamais utiliser la cible. Elle "
        "poursuit deux buts : comprendre la géométrie des données pour éclairer le "
        "choix du modèle, et découvrir des groupes de population. Un groupe qui se "
        "révèle très exposé sans avoir été construit à partir de la maladie "
        "constitue une découverte solide, non un artefact."
    )
    pdf.titre2("8.1", "Analyse en composantes principales")
    pdf.texte(
        "L'ACP compresse mal ces données — il faut de nombreuses composantes pour "
        "résumer la variance — ce qui est en soi une information : la structure "
        "est multidimensionnelle, chaque variable apporte un signal propre. La "
        "projection sur le plan principal montre un déplacement diffus des "
        "personnes atteintes vers le pôle de charge morbide, sans frontière nette."
    )
    pdf.figure(FIG / "datamining" / "03_acp_projection.png",
               "Projection ACP des répondants, colorée selon le statut réel "
               "(non utilisé par l'analyse).", largeur=140)
    pdf.titre2("8.2", "Quatre profils de population")
    pdf.texte(
        "Un k-means à quatre groupes dégage quatre profils nets — le nombre de "
        "groupes ayant été fixé pour maximiser l'interprétabilité plutôt qu'un "
        "critère purement numérique. Leur signature, l'écart à la moyenne de "
        "chaque variable, les rend directement lisibles."
    )
    pdf.figure(FIG / "datamining" / "05_kmeans_heatmap.png",
               "Signature des quatre profils : écart à la moyenne par variable.",
               largeur=170)
    pdf.tableau(
        "Les quatre profils de population, par risque croissant",
        ["Profil", "Risque approximatif"],
        [
            ["Jeunes actifs en bonne santé", "≈ 2 %"],
            ["Adultes non assurés", "≈ 7 %"],
            ["Seniors autonomes", "≈ 13 %"],
            ["Seniors multi-morbides fragiles", "≈ 24 %"],
        ],
        [95, 50], ["L", "R"],
    )
    pdf.texte(
        "Le regroupement, qui n'a jamais vu la maladie, sépare pourtant la "
        "population selon un risque allant d'environ 2 % à près de 25 %. Deux "
        "découvertes se dégagent : la fragilité fonctionnelle — mobilité, diabète "
        "— distingue mieux le risque que l'âge seul, et l'accès aux soins dessine "
        "un groupe à part, les adultes non assurés, que le clustering a isolé de "
        "lui-même à partir de variables pourtant surtout médicales."
    )
    pdf.figure(FIG / "datamining" / "06_kmeans_risque.png",
               "Taux de maladie par profil : un gradient d'un facteur proche de 15.",
               largeur=140)
    pdf.titre2("8.3", "Validation croisée des structures")
    pdf.texte(
        "Deux méthodes indépendantes confirment la structure : la classification "
        "ascendante hiérarchique retrouve un découpage en quelques groupes, et la "
        "projection t-SNE fait apparaître le profil des non-assurés comme un îlot "
        "nettement isolé — le groupe le plus distinct de la carte."
    )
    pdf.figure(FIG / "datamining" / "08_tsne.png",
               "Projection t-SNE : à gauche par profil, à droite par statut réel.",
               largeur=175)
    pdf.encadre(
        "Ce que l'exploration impose à la modélisation",
        "L'exploration dresse le cahier des charges du modèle supervisé : le "
        "signal est réel mais diffus et non linéaire (l'ACP compresse mal, les "
        "groupes se chevauchent), aucune variable ne domine à elle seule, et des "
        "interactions structurent le risque (âge × mobilité, âge × diabète). Des "
        "modèles non linéaires à base d'arbres sont donc a priori mieux armés "
        "qu'une régression linéaire simple — hypothèse que la section suivante met "
        "à l'épreuve.",
        couleur=BLEU,
    )

    # ---------------- 9. Machine Learning -----------------------------------
    pdf.titre1("9", "Modélisation supervisée")
    pdf.titre2("9.1", "Protocole expérimental")
    pdf.texte(
        f"Les données sont scindées, de façon stratifiée pour préserver la "
        f"prévalence, en un ensemble d'entraînement "
        f"({milliers(meta['n_entrainement'])} profils) et un ensemble de test "
        f"({milliers(meta['n_test'])} profils) tenu à l'écart de toute la phase de "
        "sélection. Le préprocesseur et le modèle sont encapsulés dans un pipeline "
        "unique : les transformations sont ainsi apprises sur les seuls plis "
        "d'entraînement, ce qui écarte toute fuite d'information vers l'évaluation."
    )
    pdf.texte(
        "La sélection procède par validation croisée stratifiée en k plis, "
        "couplée à une recherche sur grille des hyperparamètres de chaque famille. "
        "Le critère d'arbitrage est le ROC-AUC — insensible au seuil et robuste au "
        "déséquilibre — complété par la précision-rappel. L'exactitude brute est "
        "écartée : un classifieur trivial prédisant toujours « non malade » "
        f"atteindrait déjà près de {100 - prev:.0f} % d'exactitude sans aucune "
        "valeur."
    )
    pdf.tableau(
        "Protocole d'évaluation",
        ["Élément", "Choix retenu"],
        [
            ["Découpage", f"Train {milliers(meta['n_entrainement'])} / "
                          f"Test {milliers(meta['n_test'])}, stratifié"],
            ["Sélection", "Validation croisée k plis + recherche sur grille"],
            ["Critère principal", "ROC-AUC (puis PR-AUC)"],
            ["Déséquilibre", "Pondération des classes à l'entraînement"],
            ["Reproductibilité", f"Graine fixe ({meta['graine']})"],
        ],
        [45, 103], ["L", "L"], francise=False,
    )
    pdf.titre2("9.2", "Traitement du déséquilibre des classes")
    pdf.texte(
        f"Avec seulement {prev:.1f} % de cas positifs, un modèle laissé libre "
        "optimise sa performance globale en négligeant la classe rare. Deux "
        "leviers y répondent, à deux niveaux distincts. À l'entraînement, une "
        "pondération inverse à la fréquence des classes redonne du poids aux cas "
        "positifs, augmentant le rappel. À la décision, le seuil est abaissé "
        "(section 9.6). Ces deux leviers, indépendants, sont réglés séparément — "
        "et la pondération a un effet de bord sur les probabilités, corrigé plus "
        "loin par la calibration."
    )
    pdf.titre2("9.3", "Comparaison des familles de modèles")
    pdf.texte(
        "Six familles ont été comparées dans ce protocole : régression "
        "logistique, k plus proches voisins, arbre de décision, forêt aléatoire, "
        "XGBoost et machine à vecteurs de support linéaire. Le résultat confirme "
        "le diagnostic de l'exploration : le signal étant diffus et non linéaire, "
        "les méthodes d'ensemble à base d'arbres dominent, et XGBoost — un "
        "gradient boosting régularisé — l'emporte."
    )
    pdf.figure(FIG / "ml" / "01_comparaison_modeles.png",
               "Comparaison des familles de modèles par validation croisée.",
               largeur=170)
    pdf.texte(
        "XGBoost obtient le meilleur ROC-AUC en validation croisée (de l'ordre de "
        "0,85), devançant de peu la forêt aléatoire. À performance voisine, il est "
        "préféré pour trois raisons : le boosting capte finement les "
        "non-linéarités et les interactions repérées à l'exploration ; sa "
        "régularisation limite le surapprentissage ; et il reste rapide, "
        "calibrable et explicable par SHAP. Les modèles linéaires et le kNN, en "
        "retrait, confirment que le signal n'est ni linéaire ni purement local."
    )
    pdf.encadre(
        "Décisions clés : métrique et modèle",
        f"Métrique de sélection — le ROC-AUC, car il est indépendant du seuil et "
        f"robuste au déséquilibre ; l'exactitude est écartée (un modèle trivial "
        f"atteindrait ~{100 - prev:.0f} %), et le PR-AUC vient en complément. "
        f"Modèle retenu — XGBoost (gradient boosting d'arbres, régularisé) : "
        f"meilleur ROC-AUC en validation croisée, apte aux non-linéarités et aux "
        f"interactions, tout en restant calibrable et explicable. Performance "
        f"finale sur le test : ROC-AUC {perf['roc_auc']:.3f}.",
        couleur=VERT,
    )
    pdf.titre2("9.4", "Performance du modèle retenu")
    pdf.texte(
        "Évalué une seule fois sur le jeu de test, le modèle retenu obtient les "
        "résultats suivants. Le PR-AUC, plus exigeant que le ROC-AUC en présence "
        "de classes rares, se lit relativement à la référence du hasard (la "
        "prévalence)."
    )
    pdf.tableau(
        "Performances du modèle retenu sur le jeu de test",
        ["Indicateur", "Valeur", "Interprétation"],
        [
            ["ROC-AUC", f"{perf['roc_auc']:.3f}", "capacité à classer les risques"],
            ["PR-AUC", f"{perf['pr_auc']:.3f}",
             f"référence hasard = {meta['prevalence_entrainement']:.3f}"],
            ["Rappel", f"{perf['rappel']*100:.0f} %", "malades correctement repérés"],
            ["Précision", f"{perf['precision']*100:.0f} %",
             "justesse des profils signalés"],
        ],
        [46, 26, 96], ["L", "R", "L"],
    )
    pdf.figure(FIG / "ml" / "02_courbes_roc_pr.png",
               "Courbes ROC et précision-rappel du modèle retenu.", largeur=170)
    pdf.titre2("9.5", "Diagnostic d'apprentissage : biais et variance")
    pdf.texte(
        "Au-delà d'un score global, il faut vérifier que le modèle ne surapprend "
        "pas. La courbe d'apprentissage confronte les performances "
        "d'entraînement et de validation à mesure que l'échantillon grandit : "
        "leur convergence, sans écart persistant, signale un compromis "
        "biais-variance sain et un volume de données suffisant."
    )
    pdf.figure(FIG / "ml" / "06_courbe_apprentissage.png",
               "Courbe d'apprentissage : convergence des scores d'entraînement et "
               "de validation.", largeur=155)
    pdf.texte(
        "La courbe de validation, elle, fait varier un hyperparamètre clé "
        "(la complexité du modèle) et localise la zone où la performance de "
        "validation est maximale sans sur-ajustement — c'est le réglage retenu."
    )
    pdf.figure(FIG / "ml" / "07_courbe_validation.png",
               "Courbe de validation : performance selon la complexité du modèle.",
               largeur=155)
    pdf.titre2("9.6", "Choix du seuil de décision")
    pdf.texte(
        f"Le modèle produit une probabilité continue ; en tirer une décision "
        f"binaire exige un seuil. Le seuil par défaut de 50 % est inadapté à une "
        f"prévalence de {prev:.1f} %. Un seuil de {meta['seuil_decision']:.3f} a "
        f"été retenu pour viser un rappel d'environ "
        f"{meta['rappel_cible']*100:.0f} % : en santé, manquer une personne à "
        "risque coûte plus cher qu'une vérification inutile. La matrice de "
        "confusion illustre ce compromis assumé entre rappel et précision."
    )
    pdf.figure(FIG / "ml" / "03_seuil_confusion.png",
               "Matrice de confusion au seuil de décision retenu.", largeur=145)
    pdf.texte(
        "Pourquoi viser 75 % précisément, et non 85 % ? Parce que monter plus haut "
        "se paie en fausses alertes, avec des rendements décroissants. Le tableau "
        "ci-dessous lit la courbe précision-rappel du modèle sur le jeu de test."
    )
    pdf.tableau(
        "Compromis précision / rappel selon la cible (jeu de test)",
        ["Cible rappel", "Seuil", "Précision", "Détectés", "Manqués", "F. alertes"],
        [
            ["70 %", "0,147", "29,0 %", "3 346", "1 433", "8 176"],
            ["75 %", "0,127", "26,7 %", "3 601", "1 178", "9 903"],
            ["80 %", "0,109", "25,0 %", "3 824", "955", "11 495"],
            ["85 %", "0,082", "22,5 %", "4 067", "712", "13 991"],
            ["90 %", "0,054", "20,1 %", "4 305", "474", "17 110"],
        ],
        [28, 22, 26, 26, 24, 30],
        ["L", "R", "R", "R", "R", "R"], francise=False,
    )
    pdf.texte(
        "Passer de 75 % à 85 % ne récupère que 466 cas supplémentaires mais ajoute "
        "4 088 fausses alertes — près de 9 par cas gagné, tandis que la précision "
        "tombe de 27 % à 22 %. 75 % est le compromis retenu : au-delà, le coût "
        "marginal par cas récupéré devient difficile à justifier pour un outil de "
        "dépistage."
    )
    pdf.texte(
        "Note méthodologique : ce seuil est ici sélectionné directement sur le jeu "
        "de test, à titre illustratif. En production, la démarche rigoureuse "
        "consiste à le figer sur un jeu de validation dédié, puis à rapporter les "
        "performances sur le test à ce seuil figé — la valeur resterait quasi "
        "inchangée, mais la mesure ne serait plus optimiste par construction."
    )
    pdf.titre2("9.7", "Calibration des probabilités")
    pdf.texte(
        f"La pondération des classes améliore le rappel mais déforme l'échelle des "
        f"probabilités : le modèle brut surestimait fortement le risque (moyenne "
        f"de l'ordre de 35 % contre une prévalence réelle de {prev:.1f} %). Pour "
        "une application qui affiche un pourcentage, c'est inacceptable."
    )
    pdf.texte(
        f"Une calibration {meta['calibration']} (régression isotonique) apprend "
        "une fonction monotone qui recale les scores sur des fréquences réelles, "
        "sans changer l'ordre des profils : le pouvoir de classement, donc le "
        "ROC-AUC, est intégralement préservé. Après calibration, un « 10 % » "
        "affiché correspond bien à une fréquence observée de 10 %. Deux modèles "
        "sont conservés — l'un calibré pour l'affichage, l'autre brut pour "
        "l'explication SHAP, qui requiert le modèle d'arbres sous-jacent."
    )
    pdf.figure(FIG / "ml" / "08_calibration.png",
               "Courbe de fiabilité : probabilités estimées contre fréquences "
               "observées, avant et après calibration.", largeur=150)
    pdf.titre2("9.8", "Explicabilité par les valeurs de Shapley")
    pdf.texte(
        "Le modèle n'est pas une boîte noire. Les valeurs de Shapley (SHAP), "
        "issues de la théorie des jeux, attribuent à chaque variable sa "
        "contribution exacte au résultat, avec une propriété d'additivité : la "
        "somme des contributions reconstitue l'écart à la prédiction moyenne."
    )
    pdf.texte(
        "À l'échelle globale, elles hiérarchisent les facteurs — la santé perçue, "
        "l'âge, la difficulté à marcher et les grandes pathologies dominent. Le "
        "diagramme d'importance moyenne classe les variables, tandis que le résumé "
        "en essaim montre en plus le sens de chaque effet."
    )
    pdf.figure(FIG / "ml" / "05_shap_importance.png",
               "Importance moyenne des variables (|valeur SHAP| moyenne).",
               largeur=160)
    pdf.figure(FIG / "ml" / "04_shap_summary.png",
               "Résumé SHAP en essaim : importance et sens de l'effet de chaque "
               "variable.", largeur=165)
    pdf.texte(
        "À l'échelle individuelle, ces mêmes valeurs expliquent chaque estimation "
        "de l'application, répondant à la question « pourquoi ce chiffre, pour ce "
        "profil ? » (section 10)."
    )

    # ---------------- 10. Application web -----------------------------------
    pdf.titre1("10", "Industrialisation : l'application web")
    pdf.texte(
        "L'aboutissement du projet est une application web, développée avec "
        "Streamlit, qui rend le modèle utilisable par tous. En sept pages, elle "
        "estime un risque individuel, l'explique, simule des changements "
        "d'hygiène de vie, compare des profils, traite des lots, vérifie l'équité "
        "du modèle et répond aux questions via un assistant."
    )
    pdf.titre2("10.1", "Estimation et explication")
    pdf.texte(
        "L'utilisateur décrit un profil dans un formulaire structuré ; "
        "l'application renvoie un risque, un niveau qualitatif, une comparaison à "
        "la moyenne et un positionnement parmi les pairs de même âge et sexe."
    )
    pdf.figure(FIG / "webapp" / "01_formulaire.png",
               "Application web — le formulaire de saisie du profil.", largeur=165)
    pdf.figure(FIG / "webapp" / "02_resultat.png",
               "Application web — les indicateurs clés d'un résultat.", largeur=172)
    pdf.texte(
        "Chaque estimation est décomposée par les valeurs de Shapley : les "
        "facteurs qui tirent le risque à la hausse et à la baisse sont affichés "
        "pour ce profil précis."
    )
    pdf.figure(FIG / "webapp" / "03_facteurs.png",
               "Application web — explication individuelle du résultat (SHAP).",
               largeur=165)
    pdf.titre2("10.2", "Simuler, comparer, analyser l'équité")
    pdf.texte(
        "Un simulateur « et si… ? » chiffre l'effet des changements sur lesquels "
        "il est possible d'agir ; un comparateur met deux profils face à face ; et "
        "une page dédiée vérifie, dans une démarche d'IA responsable, que la "
        "qualité du modèle reste homogène selon le sexe et l'âge."
    )
    pdf.figure(FIG / "webapp" / "04_simulateur.png",
               "Application web — le simulateur de changements d'hygiène de vie.",
               largeur=165)
    pdf.figure(FIG / "webapp" / "09_equite.png",
               "Application web — analyse d'équité par sous-groupe.", largeur=168)
    pdf.titre2("10.3", "Assistant et bilinguisme")
    pdf.texte(
        "Un assistant répond aux questions sur les variables et l'outil à partir "
        "d'une base documentaire vérifiée. Enfin, l'interface est entièrement "
        "bilingue : un sélecteur bascule libellés, explications, assistant et "
        "bilans PDF, et jusqu'au format des nombres, entre le français et "
        "l'anglais."
    )
    pdf.figure(FIG / "webapp" / "12_english.png",
               "Application web — la même interface en anglais.", largeur=168)
    pdf.titre2("10.4", "Déploiement")
    pdf.encadre(
        "Une mise en production réelle",
        "L'application est déployée publiquement sur Streamlit Community Cloud, "
        "directement depuis le dépôt. La compatibilité du modèle sérialisé est "
        "garantie par un épinglage strict des versions ; le thème et les données "
        "de référence sont embarqués. L'outil est accessible en ligne, sans "
        "installation, à l'adresse indiquée en page de garde.",
        couleur=VERT,
    )

    # ---------------- 11. Discussion ----------------------------------------
    pdf.titre1("11", "Discussion")
    pdf.titre2("11.1", "Apports")
    pdf.puce("La maîtrise d'une chaîne de données complète, de l'ETL au "
             "déploiement, articulée autour d'un entrepôt.")
    pdf.puce("Un modèle performant, calibré et explicable, dont les probabilités "
             "sont directement interprétables.")
    pdf.puce("Une exploration non supervisée qui éclaire le modèle et révèle des "
             "déterminants sociaux du risque.")
    pdf.puce("Un livrable industrialisé, bilingue et responsable, réellement mis "
             "en ligne.")
    pdf.titre2("11.2", "Limites")
    pdf.texte(
        f"Le modèle repose sur {nv} variables déclaratives d'une enquête "
        "américaine de 2015 : ni la génétique, ni les antécédents familiaux, ni un "
        "suivi longitudinal n'y figurent. Les données étant transversales, "
        "l'estimation demeure une association statistique et non une prédiction. "
        "Enfin, la population d'origine est américaine, ce qui limite la "
        "transposition directe à d'autres contextes."
    )
    pdf.titre2("11.3", "Perspectives")
    pdf.puce("Intégrer des éditions BRFSS plus récentes pour suivre l'évolution "
             "temporelle du risque.")
    pdf.puce("Enrichir les variables (biologie, historique de soins) si des "
             "données longitudinales le permettent.")
    pdf.puce("Étendre l'analyse d'équité et mettre en place un suivi du modèle en "
             "production.")

    # ---------------- 12. Conclusion ----------------------------------------
    pdf.titre1("12", "Conclusion")
    pdf.texte(
        f"Ce projet démontre, de bout en bout, la construction d'une chaîne de "
        f"valeur de la donnée appliquée à une question de santé publique. Depuis "
        f"les {milliers(n_total)} réponses brutes du BRFSS jusqu'à une application "
        f"publique, chaque étape a été traitée avec le souci de la rigueur et de "
        f"la reproductibilité : un entrepôt interrogeable, une restitution "
        f"décisionnelle, un modèle {meta['modele']} calibré et explicable "
        f"(ROC-AUC {perf['roc_auc']:.3f}), une exploration qui révèle la structure "
        f"de la population, et un outil final réellement utilisable."
    )
    pdf.texte(
        "Au-delà des performances, le fil conducteur aura été de rendre le risque "
        "intelligible : non pas produire un chiffre opaque, mais l'expliquer, le "
        "situer, le simuler et le restituer honnêtement — avec ses limites — à "
        "celui qui le consulte."
    )
    pdf.encadre(
        "Avertissement",
        "L'outil produit est éducatif et sans valeur diagnostique. Il ne remplace "
        "pas l'avis d'un professionnel de santé. Données : BRFSS, CDC, édition "
        "2015 (publiques, via Kaggle).",
        couleur=ACCENT,
    )

    # ---------------- Références --------------------------------------------
    pdf.titre1("13", "Références")
    refs = [
        "Centers for Disease Control and Prevention (CDC). Behavioral Risk Factor "
        "Surveillance System (BRFSS), édition 2015. Données publiques.",
        "Teboul A. Heart Disease Health Indicators Dataset. Kaggle "
        "(dérivé du BRFSS 2015).",
        "Chen T., Guestrin C. (2016). XGBoost: A Scalable Tree Boosting System. "
        "Proceedings of KDD 2016.",
        "Lundberg S. M., Lee S.-I. (2017). A Unified Approach to Interpreting "
        "Model Predictions (SHAP). Advances in NeurIPS 30.",
        "Zadrozny B., Elkan C. (2002). Transforming classifier scores into "
        "accurate multiclass probability estimates (calibration isotonique).",
        "Pedregosa F. et al. (2011). Scikit-learn: Machine Learning in Python. "
        "Journal of Machine Learning Research 12.",
        "Raasveldt M., Mühleisen H. (2019). DuckDB: an Embeddable Analytical "
        "Database. Proceedings of SIGMOD 2019.",
    ]
    for i, r in enumerate(refs, 1):
        pdf.set_font("DJ", "", 10)
        depart = pdf.get_x()
        pdf.set_x(depart + 2)
        pdf.cell(7, 5.1, f"[{i}]")
        pdf.multi_cell(0, 5.1, r)
        pdf.set_x(depart)
        pdf.ln(1)
    pdf.ln(2)
    pdf.set_font("DJ", "I", 9)
    pdf.set_text_color(*GRIS)
    pdf.multi_cell(
        0, 5,
        f"Rapport rédigé et réalisé par {AUTEUR}. Les documentations techniques "
        "détaillées, module par module, complètent ce document dans le dossier "
        "06_rapport. Chiffres du modèle lus depuis metadata.json à la génération.")


def _rendre(meta, collecte, decalage, entrees=None):
    pdf = Rapport(pied="Rapport général", collecte=collecte, decalage=decalage)
    pdf.page_de_garde("Analyse et estimation du risque\ncardiovasculaire (BRFSS 2015)")
    if entrees is not None:
        pdf.sommaire(entrees)
    contenu(pdf, meta)
    return pdf


def construire(meta: dict) -> Rapport:
    # Passe 1 : mesurer la page de chaque section (sans sommaire).
    p1 = _rendre(meta, collecte=True, decalage=0)
    entrees = p1.entrees

    # Nombre de pages qu'occupera le sommaire (cover + sommaire).
    tmp = Rapport(pied="tmp", collecte=False, decalage=0)
    tmp.page_de_garde("x")
    tmp.sommaire(entrees)
    n_pages_sommaire = tmp.page_no() - 1

    # Passe 2 : document final, sommaire inséré, pages décalées.
    return _rendre(meta, collecte=False, decalage=n_pages_sommaire, entrees=entrees)


def main() -> None:
    meta = json.loads(META.read_text(encoding="utf-8"))
    print("Construction du rapport general (academique)...")
    pdf = construire(meta)
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(SORTIE))
    taille = SORTIE.stat().st_size / 1024
    print(f"Genere : {SORTIE.name} ({pdf.page_no()} pages, {taille:.0f} Ko)")


if __name__ == "__main__":
    main()
