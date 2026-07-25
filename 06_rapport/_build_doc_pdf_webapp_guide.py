"""Génère le « Guide utilisateur » de l'application web.

Document non technique, destiné à toute personne qui utilise l'application :
il décrit page par page ce que l'outil fait et comment s'en servir, captures à
l'appui.

Prérequis : les captures d'écran doivent exister dans
06_rapport/figures/webapp/ (voir le script de capture Playwright).

Usage :
    python _build_doc_pdf_webapp_guide.py

Sortie :
    06_rapport/Documentation_Guide_Utilisateur_WebApp.pdf
"""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos

RACINE = Path(__file__).resolve().parents[1]
FIG = RACINE / "06_rapport" / "figures" / "webapp"
META = RACINE / "05_web_app" / "models" / "metadata.json"
SORTIE = RACINE / "06_rapport" / "Documentation_Guide_Utilisateur_WebApp.pdf"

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


class Rapport(FPDF):
    def __init__(self, pied: str):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.pied = pied
        self.set_auto_page_break(auto=True, margin=16)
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

    def etape(self, numero, contenu):
        self.set_font("DJ", "B", 10.5)
        self.set_text_color(*ACCENT)
        depart = self.get_x()
        self.set_x(depart + 2)
        self.cell(7, 5.1, f"{numero}.")
        self.set_font("DJ", "", 10.5)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 5.1, decimales_fr(contenu.strip()))
        self.set_x(depart)
        self.ln(0.6)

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
        # léger cadre gris autour de la capture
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


def construire(meta: dict) -> Rapport:
    prev = meta["prevalence_entrainement"] * 100
    pdf = Rapport(pied="Guide utilisateur — Application web")

    # === Page de garde ====================================================
    pdf.add_page()
    pdf.ln(52)
    pdf.set_font("DJ", "B", 25)
    pdf.set_text_color(*MARINE)
    pdf.multi_cell(0, 12, "Guide utilisateur", align="C")
    pdf.set_font("DJ", "B", 16)
    pdf.multi_cell(0, 9, "Application web d'estimation\ndu risque cardiovasculaire",
                   align="C")
    pdf.ln(5)
    pdf.set_draw_color(*ACCENT)
    pdf.set_line_width(0.9)
    pdf.line(65, pdf.get_y(), pdf.w - 65, pdf.get_y())
    pdf.ln(9)
    pdf.set_font("DJ", "", 12)
    pdf.set_text_color(*GRIS)
    pdf.multi_cell(0, 7, "BRFSS Heart Analytics", align="C")
    pdf.set_font("DJ", "", 10.5)
    pdf.multi_cell(
        0, 6,
        "Comprendre et utiliser chaque page de l'outil,\n"
        "de l'estimation individuelle à l'assistant.",
        align="C",
    )
    pdf.ln(16)
    pdf.set_font("DJ", "B", 12)
    pdf.set_text_color(0, 0, 0)
    pdf.multi_cell(0, 6, "Ahmed Ben Arfa", align="C")
    pdf.set_font("DJ", "", 10)
    pdf.set_text_color(*GRIS)
    pdf.multi_cell(0, 5.5, date.today().strftime("%d/%m/%Y"), align="C")
    pdf.ln(6)
    pdf.set_font("MONO", "", 8.5)
    pdf.multi_cell(0, 5, "Application en ligne :", align="C")
    pdf.set_text_color(*BLEU)
    pdf.multi_cell(0, 5, URL_APP, align="C")

    # === 1. Présentation ==================================================
    pdf.titre1("1. À quoi sert cette application ?")
    pdf.texte(
        "Cette application estime, à titre pédagogique, la probabilité qu'une "
        "personne soit concernée par une maladie cardiaque, à partir d'un profil "
        "de santé simple à renseigner. Elle s'appuie sur les réponses de 253 680 "
        "personnes à une grande enquête de santé publique (BRFSS, CDC, 2015)."
    )
    pdf.texte(
        "Au-delà d'un simple pourcentage, elle explique ce qui pèse dans "
        "l'estimation, permet de simuler l'effet de changements d'hygiène de vie, "
        "de comparer plusieurs profils, de traiter une liste de personnes d'un "
        "coup, et de poser des questions à un assistant. L'interface existe en "
        "français et en anglais."
    )
    pdf.encadre(
        "Avertissement important",
        "Cet outil ne pose aucun diagnostic et ne remplace jamais l'avis d'un "
        "professionnel de santé. Le pourcentage affiché est une association "
        "statistique observée dans une population, pas une prédiction de ce qui "
        "arrivera à une personne en particulier.",
        couleur=ACCENT,
    )

    # === 2. Prise en main =================================================
    pdf.titre1("2. Prise en main")
    pdf.texte(
        "L'application s'ouvre dans un navigateur, sans installation. La barre en "
        "haut de la page donne accès aux sept pages de l'outil ; le sélecteur en "
        "haut à droite bascule entre français et anglais à tout moment."
    )
    pdf.titre2("Les sept pages")
    pdf.puce("Évaluation du risque — l'estimation individuelle (page principale).")
    pdf.puce("Tableau de bord — les grandes tendances de la population.")
    pdf.puce("Comparateur — deux profils mis face à face.")
    pdf.puce("Scoring par lot — l'estimation pour une liste de personnes.")
    pdf.puce("Équité du modèle — la qualité de l'outil selon les groupes.")
    pdf.puce("Méthodologie — comment le modèle est construit et ses limites.")
    pdf.puce("Assistant — des réponses aux questions sur l'outil.")

    # === 3. Évaluation ====================================================
    pdf.titre1("3. Évaluer un risque individuel")
    pdf.texte(
        "C'est la page centrale. On y décrit un profil, puis l'outil renvoie une "
        "estimation détaillée et des pistes d'action."
    )
    pdf.titre2("3.1 Renseigner le profil")
    pdf.texte(
        "Le formulaire regroupe les informations en cinq blocs : profil "
        "socio-démographique, état de santé, antécédents médicaux, habitudes de "
        "vie et accès aux soins. Aucune donnée n'est demandée nominativement ; "
        "rien n'est envoyé ni conservé sur un serveur."
    )
    pdf.figure("01_formulaire",
               "Le formulaire de saisie, organisé en sections thématiques.",
               largeur=165)
    pdf.etape(1, "Renseignez les listes déroulantes (âge, sexe, santé perçue…).")
    pdf.etape(2, "Ajustez l'indice de masse corporelle et les curseurs de mal-être.")
    pdf.etape(3, "Cochez les antécédents, habitudes et éléments d'accès aux soins "
                 "qui vous concernent.")
    pdf.etape(4, "Cliquez sur « Estimer le risque ».")

    pdf.titre2("3.2 Lire le résultat")
    pdf.texte(
        "Le résultat s'affiche sous forme de quatre indicateurs."
    )
    pdf.figure("02_resultat",
               "Les quatre indicateurs clés du résultat.", largeur=170)
    pdf.puce("Risque estimé — la probabilité, en pourcentage.")
    pdf.puce(f"Niveau — une lecture qualitative (Faible, Proche de la moyenne, "
             f"Élevé, Très élevé), située par rapport à la moyenne de la "
             f"population ({prev:.1f} %).")
    pdf.puce("Comparaison — combien de fois le risque moyen ce profil représente.")
    pdf.puce("Position — le rang parmi les personnes de même âge et même sexe.")

    pdf.titre2("3.3 Comprendre ce qui pèse")
    pdf.texte(
        "Un graphique montre les facteurs qui tirent l'estimation vers le haut "
        "(en rouge) ou vers le bas (en bleu) pour ce profil précis. Il répond à la "
        "question « pourquoi ce chiffre ? »."
    )
    pdf.figure("03_facteurs",
               "Les facteurs qui augmentent (rouge) ou diminuent (bleu) le risque "
               "estimé.", largeur=170)

    pdf.titre2("3.4 Simuler des changements")
    pdf.texte(
        "Le simulateur « et si… ? » estime le risque après un changement sur "
        "lequel il est possible d'agir : arrêter de fumer, reprendre une activité "
        "physique, etc. Chaque ligne indique le risque corrigé et le gain "
        "correspondant. L'âge et le sexe, non modifiables, n'y figurent pas."
    )
    pdf.figure("04_simulateur",
               "Le simulateur chiffre l'effet de chaque changement d'hygiène de "
               "vie.", largeur=165)

    pdf.titre2("3.5 Conseils et bilan téléchargeable")
    pdf.texte(
        "Des conseils de prévention adaptés au profil sont proposés. Un bouton "
        "permet enfin de télécharger un bilan PDF complet (profil, risque, "
        "facteurs, conseils, avertissement), utile pour garder une trace ou en "
        "discuter avec un médecin."
    )
    pdf.figure("05_conseils",
               "Les conseils de prévention et le téléchargement du bilan.",
               largeur=165)
    pdf.encadre(
        "Historique de session",
        "Les estimations réalisées pendant la visite sont conservées le temps de "
        "la session. Vous pouvez les exporter dans un fichier puis les réimporter "
        "plus tard : rien n'est stocké à votre insu, vous gardez la main sur vos "
        "données.",
        couleur=BLEU,
    )

    # === 4. Tableau de bord ===============================================
    pdf.titre1("4. Le tableau de bord")
    pdf.texte(
        "Cette page donne le contexte : à quoi ressemble le risque dans "
        "l'ensemble de la population. On y voit le risque moyen selon l'âge, la "
        "répartition des risques, et les quatre grands profils de population "
        "dégagés par l'analyse."
    )
    pdf.figure("06_dashboard",
               "Le tableau de bord : tendances de la population de référence.",
               largeur=170)

    # === 5. Comparateur ===================================================
    pdf.titre1("5. Le comparateur")
    pdf.texte(
        "Après avoir réalisé au moins deux estimations, cette page met deux "
        "profils face à face : leurs risques respectifs, un constat automatique "
        "des facteurs qui expliquent l'écart, et le détail complet de leurs "
        "caractéristiques. C'est l'outil idéal pour répondre à « qu'est-ce qui "
        "fait la différence ? »."
    )
    pdf.figure("07_comparateur",
               "Deux profils comparés côte à côte, avec l'écart de risque.",
               largeur=170)

    # === 6. Scoring par lot ===============================================
    pdf.titre1("6. Le scoring par lot")
    pdf.texte(
        "Pour estimer le risque de plusieurs personnes d'un coup, cette page "
        "accepte un fichier CSV (une ligne par personne). Un gabarit vide est "
        "téléchargeable pour connaître les colonnes attendues."
    )
    pdf.etape(1, "Téléchargez le gabarit, remplissez une ligne par personne.")
    pdf.etape(2, "Importez le fichier complété.")
    pdf.etape(3, "Consultez la distribution des risques et les profils les plus "
                 "exposés.")
    pdf.etape(4, "Exportez les résultats en CSV, ou une synthèse en PDF.")
    pdf.figure("08_lot",
               "L'import d'un fichier pour l'estimation en masse.", largeur=170)

    # === 7. Équité ========================================================
    pdf.titre1("7. L'équité du modèle")
    pdf.texte(
        "Un outil peut être bon en moyenne tout en l'étant moins pour certains "
        "groupes. Cette page vérifie, en toute transparence, que la qualité et la "
        "justesse des estimations restent comparables selon le sexe et l'âge. "
        "C'est une démarche d'intelligence artificielle responsable."
    )
    pdf.figure("09_equite",
               "La performance du modèle vérifiée par sous-groupe.", largeur=170)

    # === 8. Méthodologie ==================================================
    pdf.titre1("8. La méthodologie")
    pdf.texte(
        "Cette page explique, sans jargon inutile, comment le modèle a été "
        "construit, ce qu'il vaut, et surtout ce qu'il ne dit pas. Elle rappelle "
        "les limites à garder en tête avant toute interprétation."
    )
    pdf.figure("10_methodologie",
               "Les indicateurs de performance du modèle.", largeur=170)

    # === 9. Assistant =====================================================
    pdf.titre1("9. L'assistant")
    pdf.texte(
        "L'assistant répond aux questions sur les variables (« c'est quoi le "
        "cholestérol ? »), les valeurs à saisir, ou le fonctionnement de l'outil. "
        "Ses réponses proviennent d'une base documentaire vérifiée : elles sont "
        "exactes et stables, adaptées à un contexte de santé. Cliquez sur une "
        "question suggérée ou saisissez la vôtre."
    )
    pdf.figure("11_assistant",
               "L'assistant répond à partir d'une base de connaissances vérifiée.",
               largeur=170)

    # === 10. Version anglaise =============================================
    pdf.titre1("10. La version anglaise")
    pdf.texte(
        "Le sélecteur en haut à droite bascule l'ensemble de l'interface — "
        "libellés, explications, assistant, bilans PDF et même le format des "
        "nombres — entre le français et l'anglais, à tout moment et sans perdre "
        "la saisie en cours."
    )
    pdf.figure("12_english",
               "La même application, en anglais.", largeur=170)
    pdf.ln(3)
    pdf.set_font("DJ", "I", 9)
    pdf.set_text_color(*GRIS)
    pdf.multi_cell(
        0, 5,
        "Rappel : outil éducatif, sans valeur diagnostique. En cas de doute sur "
        "votre santé, consultez un professionnel. Données : BRFSS, CDC, 2015 "
        "(publiques, via Kaggle).",
    )
    return pdf


def main() -> None:
    meta = json.loads(META.read_text(encoding="utf-8"))
    print("Construction du guide utilisateur...")
    pdf = construire(meta)
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(SORTIE))
    taille = SORTIE.stat().st_size / 1024
    print(f"Genere : {SORTIE.name} ({pdf.page_no()} pages, {taille:.0f} Ko)")


if __name__ == "__main__":
    main()
