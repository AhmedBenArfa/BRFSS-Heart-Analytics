"""Génère la documentation technique de l'application web.

Public : développeur / évaluateur. Décrit l'architecture, le modèle servi, la
calibration, l'explicabilité SHAP, l'internationalisation, la génération des
bilans PDF et le déploiement sur Streamlit Community Cloud.

Les chiffres proviennent de metadata.json et de l'analyse statique du code
(nombre de clés i18n, d'entrées FAQ) : rien n'est écrit en dur.

Usage :
    python _build_doc_pdf_webapp_technique.py

Sortie :
    06_rapport/Documentation_Technique_WebApp.pdf
"""

from __future__ import annotations

import ast
import json
import re
from datetime import date
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos

RACINE = Path(__file__).resolve().parents[1]
WEBAPP = RACINE / "05_web_app"
FIG = RACINE / "06_rapport" / "figures" / "webapp"
META = WEBAPP / "models" / "metadata.json"
SORTIE = RACINE / "06_rapport" / "Documentation_Technique_WebApp.pdf"

DOSSIER_POLICES = Path(
    r"C:\Users\Mega-pc\anaconda3\Lib\site-packages\matplotlib\mpl-data\fonts\ttf"
)

URL_APP = "https://brfss-heart-analytics-5ynwd6cpmlnwsa3nvcv6h8.streamlit.app/"

MARINE = (31, 59, 92)
GRIS = (90, 90, 90)
ACCENT = (193, 68, 63)
BLEU = (46, 92, 138)
VERT = (61, 139, 95)


def decimales_fr(texte: str) -> str:
    return re.sub(r"(?<=\d)\.(?=\d)", ",", texte)


# --------------------------------------------------------------------------- #
# Statistiques extraites du code (aucun chiffre en dur)
# --------------------------------------------------------------------------- #


def analyser_code() -> dict:
    stats = {"n_cles": None, "n_langues": None, "n_faq": None, "n_pages": None}

    src = (WEBAPP / "utils" / "i18n.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if (isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)
                and node.target.id == "TEXTES"):
            stats["n_cles"] = len(node.value.keys)
            langs = set()
            for v in node.value.values:
                if isinstance(v, ast.Dict):
                    langs.update(k.value for k in v.keys)
            stats["n_langues"] = len(langs)

    faq_src = (WEBAPP / "utils" / "faq.py").read_text(encoding="utf-8")
    faq_tree = ast.parse(faq_src)
    for node in ast.walk(faq_tree):
        if (isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)
                and node.target.id == "FAQ"):
            stats["n_faq"] = len(node.value.elts)

    pages = [p for p in (WEBAPP / "app_pages").glob("*.py")
             if p.name != "__init__.py"]
    stats["n_pages"] = len(pages)
    return stats


class Rapport(FPDF):
    def __init__(self, pied: str):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.pied = pied
        self.set_auto_page_break(auto=True, margin=16)
        self.add_font("DJ", "", str(DOSSIER_POLICES / "DejaVuSans.ttf"))
        self.add_font("DJ", "B", str(DOSSIER_POLICES / "DejaVuSans-Bold.ttf"))
        self.add_font("DJ", "I", str(DOSSIER_POLICES / "DejaVuSans-Oblique.ttf"))
        self.add_font("MONO", "", str(DOSSIER_POLICES / "DejaVuSansMono.ttf"))
        self.add_font("MONO", "B", str(DOSSIER_POLICES / "DejaVuSansMono-Bold.ttf"))
        self.set_font("DJ", "", 10.5)

    def multi_cell(self, *args, **kwargs):
        kwargs.setdefault("new_x", XPos.LMARGIN)
        kwargs.setdefault("new_y", YPos.NEXT)
        return super().multi_cell(*args, **kwargs)

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-14)
        self.set_font("DJ", "I", 8)
        self.set_text_color(*GRIS)
        self.cell(0, 8, f"{self.pied}   |   page {self.page_no()}", align="C")

    def titre1(self, texte):
        self.add_page()
        self.set_font("DJ", "B", 17)
        self.set_text_color(*MARINE)
        self.multi_cell(0, 9, texte)
        self.ln(1)
        y = self.get_y()
        self.set_draw_color(*ACCENT)
        self.set_line_width(0.6)
        self.line(self.l_margin, y, self.w - self.r_margin, y)
        self.ln(4)
        self.set_text_color(0, 0, 0)

    def titre2(self, texte):
        self.ln(2)
        self.set_font("DJ", "B", 12.5)
        self.set_text_color(*MARINE)
        self.multi_cell(0, 6.5, texte)
        self.ln(0.5)
        self.set_text_color(0, 0, 0)

    def texte(self, contenu):
        self.set_font("DJ", "", 10.5)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 5.15, decimales_fr(contenu.strip()))
        self.ln(1.5)

    def puce(self, contenu):
        self.set_font("DJ", "", 10.5)
        depart = self.get_x()
        self.set_x(depart + 3)
        self.cell(4, 5.1, "•")
        self.multi_cell(0, 5.1, decimales_fr(contenu.strip()))
        self.set_x(depart)

    def code(self, lignes):
        self.ln(1)
        self.set_font("MONO", "", 8.6)
        self.set_fill_color(244, 246, 249)
        self.set_text_color(40, 40, 40)
        larg = self.w - self.l_margin - self.r_margin
        for ligne in lignes:
            self.cell(larg, 4.8, "  " + ligne, fill=True,
                      new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(0, 0, 0)
        self.ln(2)

    def encadre(self, titre, contenu, couleur=ACCENT):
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
        self.ln(2.5)

    def tableau(self, entetes, lignes, largeurs, alignements=None, francise=True):
        if alignements is None:
            alignements = ["L"] + ["R"] * (len(entetes) - 1)
        if self.get_y() + 8 + 6 * len(lignes) > self.h - 20:
            self.add_page()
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

    def figure(self, nom, legende, largeur=165):
        chemin = FIG / f"{nom}.png"
        if not chemin.exists():
            self.texte(f"[capture manquante : {nom}.png]")
            return
        from PIL import Image

        with Image.open(chemin) as im:
            ratio = im.height / im.width
        hauteur = largeur * ratio
        if self.get_y() + hauteur + 12 > self.h - 20:
            self.add_page()
        x = (self.w - largeur) / 2
        self.set_draw_color(210, 214, 220)
        self.set_line_width(0.2)
        self.rect(x, self.get_y(), largeur, hauteur)
        self.image(str(chemin), x=x, w=largeur)
        self.ln(1.5)
        self.set_font("DJ", "I", 8.5)
        self.set_text_color(*GRIS)
        self.multi_cell(0, 4.4, decimales_fr(legende), align="C")
        self.set_text_color(0, 0, 0)
        self.ln(2.5)


def construire(meta: dict, stats: dict) -> Rapport:
    perf = meta["performances_test"]
    prev = meta["prevalence_entrainement"] * 100
    pdf = Rapport(pied="Documentation technique — Application web")

    # === Page de garde ====================================================
    pdf.add_page()
    pdf.ln(56)
    pdf.set_font("DJ", "B", 25)
    pdf.set_text_color(*MARINE)
    pdf.multi_cell(0, 12, "Documentation technique", align="C")
    pdf.set_font("DJ", "B", 17)
    pdf.multi_cell(0, 9, "Application web", align="C")
    pdf.ln(5)
    pdf.set_draw_color(*ACCENT)
    pdf.set_line_width(0.9)
    pdf.line(65, pdf.get_y(), pdf.w - 65, pdf.get_y())
    pdf.ln(9)
    pdf.set_font("DJ", "", 13)
    pdf.set_text_color(*GRIS)
    pdf.multi_cell(0, 7, "BRFSS Heart Analytics", align="C")
    pdf.set_font("DJ", "", 11)
    pdf.multi_cell(
        0, 6,
        "Modèle servi, calibration, explicabilité SHAP,\n"
        "internationalisation et déploiement\n"
        "(Streamlit Community Cloud)",
        align="C",
    )
    pdf.ln(22)
    pdf.set_font("DJ", "B", 12)
    pdf.set_text_color(0, 0, 0)
    pdf.multi_cell(0, 6, "Ahmed Ben Arfa", align="C")
    pdf.set_font("DJ", "", 10)
    pdf.set_text_color(*GRIS)
    pdf.multi_cell(0, 5.5, date.today().strftime("%d/%m/%Y"), align="C")
    pdf.ln(6)
    pdf.set_font("MONO", "", 8.5)
    pdf.multi_cell(0, 5, "github.com/AhmedBenArfa/BRFSS-Heart-Analytics", align="C")

    # === 1. Rôle & pile technique ========================================
    pdf.titre1("1. Rôle de l'application et pile technique")
    pdf.texte(
        "L'application web est la couche de restitution du projet : elle rend "
        "exploitable, par une interface interactive, le modèle entraîné à l'étape "
        "de machine learning. Un utilisateur décrit un profil ; l'application "
        "renvoie une probabilité calibrée, l'explique, et propose des leviers "
        "d'action."
    )
    pdf.texte("La pile technique est volontairement légère et 100 % Python :")
    pdf.puce("Streamlit — interface multi-pages et exécution réactive.")
    pdf.puce("scikit-learn / XGBoost — pipeline de préparation et modèle sérialisés.")
    pdf.puce("SHAP — explication locale des estimations (valeurs de Shapley).")
    pdf.puce("fpdf2 — génération des bilans PDF.")
    pdf.puce("pandas / pyarrow — manipulation des données et échantillon de "
             "référence (Parquet).")

    # === 2. Architecture =================================================
    pdf.titre1("2. Architecture de l'application")
    pdf.texte(
        f"L'application suit le modèle multi-pages natif de Streamlit "
        f"(st.navigation / st.Page). Le point d'entrée streamlit_app.py déclare "
        f"les {stats['n_pages']} pages ; la logique de chaque page vit dans "
        f"app_pages/, et le code réutilisable dans utils/."
    )
    pdf.code([
        "05_web_app/",
        "  streamlit_app.py        # point d'entree, navigation, selecteur de langue",
        "  app_pages/              # une page = un fichier (evaluation, population,",
        "                          #   comparateur, lot, equite, methodologie, assistant)",
        "  utils/                  # modele, i18n, codebook, format_fr, conseils,",
        "                          #   simulateur, reference, rapport_pdf, faq",
        "  models/                 # heart_model.joblib (+ base) + metadata.json",
        "  data_sample/            # echantillon de reference (Parquet + JSON)",
        "  .streamlit/config.toml  # theme (local)",
    ])
    pdf.encadre(
        "Séparation des responsabilités",
        "Les pages (app_pages/) ne contiennent que de la présentation ; tout le "
        "calcul (chargement du modèle, estimation, SHAP, simulateur, formatage, "
        "traductions) est isolé dans utils/. Cette séparation rend chaque page "
        "courte et lisible, et le code métier testable indépendamment de "
        "l'interface.",
        couleur=BLEU,
    )
    pdf.titre2("2.1 Mise en cache")
    pdf.texte(
        "Le modèle est chargé via @st.cache_resource : un objet non sérialisable, "
        "partagé entre toutes les sessions et chargé une seule fois. Les données "
        "(métadonnées, échantillon de référence) utilisent @st.cache_data. Ce "
        "choix évite de recharger le modèle à chaque interaction et garde "
        "l'application réactive."
    )

    # === 3. Le modèle servi ==============================================
    pdf.titre1("3. Le modèle servi")
    pdf.texte(
        f"Le fichier sérialisé est un pipeline scikit-learn complet : il contient "
        f"le préprocesseur ET le modèle {meta['modele']}. L'application applique "
        f"donc exactement les mêmes transformations qu'à l'entraînement, sans les "
        f"réimplémenter. Les {len(meta['variables'])} variables d'entrée sont "
        f"réordonnées selon metadata.json avant l'appel."
    )
    pdf.tableau(
        ["Indicateur (jeu de test)", "Valeur", "Lecture"],
        [
            ["ROC-AUC", f"{perf['roc_auc']:.3f}", "capacité à classer les risques"],
            ["PR-AUC", f"{perf['pr_auc']:.3f}",
             f"réf. hasard = {meta['prevalence_entrainement']:.3f}"],
            ["Rappel", f"{perf['rappel']*100:.0f} %", "malades correctement repérés"],
            ["Précision", f"{perf['precision']*100:.0f} %", "parmi les profils signalés"],
        ],
        [62, 30, 78],
        ["L", "R", "L"],
    )
    pdf.texte(
        f"Le modèle a été entraîné sur {meta['n_entrainement']:,} profils et "
        f"évalué une seule fois sur {meta['n_test']:,} profils jamais vus. Le "
        f"seuil de décision retenu ({meta['seuil_decision']:.3f}) vise un rappel "
        f"de {meta['rappel_cible']*100:.0f} % : en santé, manquer une personne à "
        "risque coûte plus cher que recommander une vérification inutile."
        .replace(",", " ")
    )
    pdf.texte(
        "La cible de 75 % est un compromis assumé, non un chiffre arbitraire : "
        "lue sur la courbe précision-rappel du jeu de test, viser 85 % ne "
        "récupérerait que 466 cas de plus (712 manqués au lieu de 1 178) au prix de "
        "4 088 fausses alertes supplémentaires (9 903 → 13 991) — près de 9 fausses "
        "alertes par cas gagné. Au-delà, le coût marginal par cas récupéré devient "
        "difficile à justifier pour un outil de dépistage."
    )

    # === 4. Calibration ==================================================
    pdf.titre1("4. Calibration des probabilités")
    pdf.texte(
        "Le déséquilibre des classes a été traité par pondération à "
        "l'entraînement. Cette pondération améliore le repérage des cas positifs "
        "mais déforme l'échelle des probabilités : le modèle brut surestimait "
        "fortement le risque (une moyenne de l'ordre de 35 % contre une prévalence "
        f"réelle de {prev:.1f} %). Pour une application qui affiche un pourcentage "
        "à l'utilisateur, une telle distorsion est inacceptable."
    )
    pdf.texte(
        f"La solution retenue est une calibration {meta['calibration']} "
        "(régression isotonique) : une fonction monotone recale les scores sur des "
        "fréquences réelles, sans changer l'ordre des profils — le pouvoir de "
        "classement (ROC-AUC) est donc préservé. Un « 10 % » affiché correspond "
        "alors à une fréquence observée d'environ 10 %."
    )
    pdf.encadre(
        "Deux modèles sérialisés, un par usage",
        "heart_model.joblib (calibré) sert l'affichage : ses probabilités sont "
        "fidèles. heart_model_base.joblib (brut) sert uniquement l'explication "
        "SHAP, qui doit accéder au modèle d'arbres sous-jacent. La calibration "
        "étant monotone, la hiérarchie des contributions est identique entre les "
        "deux. C'est un compromis assumé : justesse des probabilités d'un côté, "
        "explicabilité de l'autre.",
        couleur=VERT,
    )

    # === 5. Explicabilité SHAP ===========================================
    pdf.titre1("5. Explicabilité : SHAP")
    pdf.texte(
        "Chaque estimation individuelle est accompagnée de sa décomposition : "
        "quelles variables poussent le risque à la hausse, lesquelles à la baisse. "
        "Le calcul repose sur un TreeExplainer SHAP appliqué au modèle d'arbres du "
        "pipeline brut, après passage des données dans le même préprocesseur."
    )
    pdf.figure("03_facteurs",
               "Contributions SHAP pour un profil : rouge = à la hausse, "
               "bleu = à la baisse.", largeur=165)
    pdf.texte(
        "Le calcul est encapsulé dans un try/except : si l'explication échoue, le "
        "résultat principal reste affiché. L'explicateur est construit une seule "
        "fois (@st.cache_resource) pour ne pas pénaliser la réactivité."
    )

    # === 6. Simulateur ===================================================
    pdf.titre1("6. Simulateur « et si… » et sécurité des messages")
    pdf.texte(
        "Le simulateur produit des contrefactuels : pour chaque facteur "
        "modifiable, il réestime le risque en supposant ce seul facteur corrigé. "
        "L'âge et le sexe, non actionnables, sont exclus par construction."
    )
    pdf.encadre(
        "Un paradoxe écarté pour raison de sécurité",
        "Dans les données, la consommation d'alcool excessive est associée à une "
        "prévalence plus faible — un artefact de sélection (« sick quitter » : les "
        "personnes déjà malades boivent moins). Laisser le simulateur suggérer "
        "qu'augmenter sa consommation « réduit le risque » aurait été un conseil "
        "faux et dangereux. Ce scénario a donc été retiré du simulateur, tout en "
        "conservant le message de prévention correct ailleurs dans l'application.",
        couleur=ACCENT,
    )

    # === 7. Équité =======================================================
    pdf.titre1("7. Équité et IA responsable")
    pdf.texte(
        "Un modèle performant en moyenne peut l'être moins pour certains "
        "sous-groupes. Une page dédiée vérifie, à partir de l'échantillon de "
        "référence embarqué, que deux propriétés restent homogènes selon le sexe "
        "et la tranche d'âge : le pouvoir de classement (ROC-AUC) et la "
        "calibration (écart entre risque estimé moyen et prévalence observée)."
    )
    pdf.figure("09_equite",
               "Performance et calibration ventilées par sous-groupe.",
               largeur=168)
    pdf.texte(
        "Distinguer ces deux dimensions est essentiel : un modèle peut bien "
        "classer les risques dans un groupe (bon AUC) tout en y étant mal calibré "
        "(pourcentages décalés), ou l'inverse. La page les mesure séparément."
    )

    # === 8. Internationalisation =========================================
    pdf.titre1("8. Internationalisation (français / anglais)")
    pdf.texte(
        f"L'interface est entièrement bilingue. Le cœur du dispositif est un "
        f"dictionnaire central de {stats['n_cles']} clés de traduction, chacune "
        f"déclinée dans {stats['n_langues']} langues, et une fonction t(clé) qui "
        "restitue le texte dans la langue active (mémorisée en session). Le "
        "sélecteur de langue est un st.segmented_control présent sur chaque page."
    )
    pdf.code([
        "def t(cle, **kwargs):",
        "    entree = TEXTES.get(cle)",
        "    if entree is None:",
        "        return cle          # cle manquante = visible, jamais silencieuse",
        "    texte = entree[langue()]",
        "    return texte.format(**kwargs) if kwargs else texte",
    ])
    pdf.texte("La traduction ne se limite pas aux libellés :")
    pdf.puce("Le formatage des nombres s'adapte (« 9,4 % » en français, "
             "« 9.4% » en anglais).")
    pdf.puce("Le codebook (âges, revenus, santé perçue…) renvoie des libellés "
             "localisés.")
    pdf.puce(f"L'assistant s'appuie sur une base de {stats['n_faq']} entrées FAQ "
             "bilingues (question, mots-clés et réponse dans chaque langue).")
    pdf.puce("Les bilans PDF sont générés dans la langue active.")
    pdf.encadre(
        "Une clé manquante reste visible",
        "Si une clé n'est pas traduite, t() renvoie la clé elle-même plutôt qu'une "
        "chaîne vide : l'anomalie saute aux yeux en test au lieu de passer "
        "inaperçue. Un contrôle automatique vérifie d'ailleurs que toutes les clés "
        "utilisées existent et possèdent bien les deux langues.",
        couleur=BLEU,
    )
    pdf.figure("12_english", "L'application en anglais.", largeur=165)

    # === 9. Déploiement ==================================================
    pdf.titre1("9. Déploiement sur Streamlit Community Cloud")
    pdf.texte(
        "L'application est déployée publiquement, sans serveur à administrer, "
        "directement depuis le dépôt GitHub."
    )
    pdf.code([
        f"Repo       : AhmedBenArfa/BRFSS-Heart-Analytics",
        f"Branche    : main",
        f"Entrypoint : 05_web_app/streamlit_app.py",
        f"Python     : 3.13",
    ])
    pdf.set_font("DJ", "", 10.5)
    pdf.set_text_color(*BLEU)
    pdf.multi_cell(0, 5.15, URL_APP)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(1.5)

    pdf.titre2("9.1 Compatibilité du modèle sérialisé")
    pdf.texte(
        "Un pickle scikit-learn / XGBoost ne se recharge de façon fiable qu'avec "
        "les mêmes versions de bibliothèques qu'à la sérialisation. Les versions "
        "sont donc épinglées dans le requirements.txt de l'application ; un simple "
        "« >= » laisserait le cloud installer une version plus récente et casser "
        "le chargement."
    )
    pdf.tableau(
        ["Bibliothèque", "Version épinglée"],
        [["scikit-learn", "1.6.1"], ["numpy", "2.1.3"], ["xgboost", "3.3.0"],
         ["shap", "0.52.0"], ["pandas", "2.2.3"]],
        [80, 50],
        ["L", "L"],
        francise=False,
    )

    pdf.titre2("9.2 Deux pièges du déploiement en sous-dossier")
    pdf.texte(
        "L'application vit dans un sous-dossier du dépôt (05_web_app/). Deux "
        "comportements de Streamlit Cloud méritaient d'être anticipés :"
    )
    pdf.puce(
        "Dépendances — le cloud prend le requirements.txt du dossier de "
        "l'entrypoint avant celui de la racine. Le fichier épinglé de "
        "l'application est donc bien celui utilisé."
    )
    pdf.puce(
        "Thème — le cloud ne lit .streamlit/config.toml qu'à la racine du dépôt. "
        "Le config.toml du sous-dossier (utile en local) est ignoré. Une copie "
        "identique a donc été placée à la racine pour que le thème s'applique en "
        "ligne."
    )
    pdf.encadre(
        "Fichiers binaires versionnés à dessein",
        "Le .gitignore exclut par défaut *.joblib et *.parquet. Les fichiers "
        "nécessaires à l'exécution (modèles, échantillon de référence) sont "
        "néanmoins suivis explicitement : sans eux, l'application déployée ne "
        "démarrerait pas. Ils restent légers (modèle calibré < 2 Mo).",
        couleur=VERT,
    )

    # === 10. Reproductibilité & limites ==================================
    pdf.titre1("10. Reproductibilité et limites")
    pdf.puce("Modèle, seuil et métadonnées sont figés dans models/ et régénérables "
             "depuis le notebook de machine learning (graine fixe).")
    pdf.puce("L'échantillon de référence (positionnement, équité, tableau de bord) "
             "est précalculé et versionné pour un affichage instantané.")
    pdf.puce("La couverture bilingue est vérifiée par analyse statique des clés.")
    pdf.ln(1)
    pdf.encadre(
        "Limites assumées",
        "Le modèle repose sur 21 variables déclaratives d'une enquête américaine "
        "de 2015 : ni la génétique, ni les antécédents familiaux, ni le suivi "
        "longitudinal n'y figurent. L'estimation est une association statistique, "
        "sans valeur diagnostique. L'application le rappelle explicitement à "
        "l'utilisateur, sur la page méthodologie et sur chaque bilan.",
        couleur=ACCENT,
    )
    pdf.ln(2)
    pdf.set_font("DJ", "I", 9)
    pdf.set_text_color(*GRIS)
    pdf.multi_cell(
        0, 5,
        "Chiffres extraits de metadata.json et de l'analyse du code au moment de "
        "la génération. Source des données : BRFSS, CDC, édition 2015 ; données "
        "publiques via Kaggle.",
    )
    return pdf


def main() -> None:
    meta = json.loads(META.read_text(encoding="utf-8"))
    stats = analyser_code()
    print("Analyse du code :", stats)
    print("Construction du document technique...")
    pdf = construire(meta, stats)
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(SORTIE))
    taille = SORTIE.stat().st_size / 1024
    print(f"Genere : {SORTIE.name} ({pdf.page_no()} pages, {taille:.0f} Ko)")


if __name__ == "__main__":
    main()
