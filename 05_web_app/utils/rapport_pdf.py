"""Génération des rapports PDF téléchargeables.

Deux rapports :
  - bilan individuel (page Évaluation),
  - synthèse d'un scoring par lot (page Scoring par lot).

Contrainte de déploiement : sur Streamlit Community Cloud, aucun fichier de
police externe n'est garanti. On utilise donc les **polices intégrées** de fpdf2
(Helvetica), encodées en Latin-1. Le texte est assaini au préalable pour
remplacer les caractères hors Latin-1 (tirets longs, guillemets courbes, flèches).
"""

from __future__ import annotations

from datetime import date

import pandas as pd
from fpdf import FPDF
from fpdf.enums import XPos, YPos

MARINE = (31, 59, 92)
ROUGE = (193, 68, 63)
VERT = (61, 139, 95)
GRIS = (90, 90, 90)
GRIS_CLAIR = (244, 246, 249)

# Remplacements des caractères hors Latin-1 les plus courants.
_REMPLACEMENTS = {
    "—": "-", "–": "-", "’": "'", "‘": "'",
    "“": '"', "”": '"', "…": "...", "→": "->",
    "≤": "<=", "≥": ">=", "×": "x", "•": "-",
    "œ": "oe", "Œ": "OE", "æ": "ae", "Æ": "AE",
}


def _l1(texte: str) -> str:
    """Rend une chaîne compatible avec l'encodage Latin-1 des polices intégrées."""
    for source, cible in _REMPLACEMENTS.items():
        texte = texte.replace(source, cible)
    return texte.encode("latin-1", "replace").decode("latin-1")


# Chaînes fixes des PDF, par langue.
PDF_TXT = {
    "fr": {
        "pied_bilan": "Bilan individuel d'estimation du risque",
        "titre_bilan": "Bilan individuel d'estimation du risque cardiovasculaire",
        "genere": "Genere le {date}",
        "resultat": "Resultat de l'estimation",
        "niveau": "Niveau de risque",
        "comparaison": "Comparaison a la population",
        "comparaison_val": "x {ratio} le risque moyen (9,4 %)",
        "position": "Position parmi vos pairs",
        "position_val": "{c}e centile (personnes de meme age et sexe)",
        "profil": "Profil renseigne",
        "facteurs": "Facteurs les plus influents",
        "facteurs_txt": "Contribution de chaque facteur a l'ecart par rapport au "
                        "risque moyen. Un signe + augmente le risque estime, un "
                        "signe - le diminue.",
        "conseils": "Conseils de prevention",
        "avert": "Avertissement : ce document n'est pas un diagnostic medical. "
                 "L'estimation traduit une association statistique observee dans "
                 "une population, a un instant donne. Elle ne predit pas la "
                 "survenue d'un accident cardiaque et ne remplace pas l'avis d'un "
                 "professionnel de sante.",
        "pied_lot": "Synthese d'un scoring par lot",
        "titre_lot": "Synthese d'un scoring par lot",
        "indicateurs": "Indicateurs cles",
        "profils_analyses": "Profils analyses",
        "profils_signales": "Profils signales",
        "seuil": "Seuil de decision",
        "risque_moyen": "Risque moyen estime",
        "distribution": "Distribution des risques estimes",
        "tranche": "Tranche de risque",
        "nombre": "Nombre de profils",
        "plus_exposes": "Profils les plus exposes",
    },
    "en": {
        "pied_bilan": "Individual cardiovascular risk report",
        "titre_bilan": "Individual cardiovascular risk assessment report",
        "genere": "Generated on {date}",
        "resultat": "Assessment result",
        "niveau": "Risk level",
        "comparaison": "Comparison to population",
        "comparaison_val": "x {ratio} the average risk (9.4%)",
        "position": "Position among peers",
        "position_val": "{c}th percentile (people of same age and sex)",
        "profil": "Entered profile",
        "facteurs": "Most influential factors",
        "facteurs_txt": "Contribution of each factor to the gap from the average "
                        "risk. A + sign increases the estimated risk, a - sign "
                        "lowers it.",
        "conseils": "Prevention tips",
        "avert": "Warning: this document is not a medical diagnosis. The estimate "
                 "reflects a statistical association observed in a population at a "
                 "single point in time. It does not predict the occurrence of a "
                 "cardiac event and does not replace the advice of a health "
                 "professional.",
        "pied_lot": "Batch scoring summary",
        "titre_lot": "Batch scoring summary",
        "indicateurs": "Key indicators",
        "profils_analyses": "Profiles analyzed",
        "profils_signales": "Flagged profiles",
        "seuil": "Decision threshold",
        "risque_moyen": "Mean estimated risk",
        "distribution": "Distribution of estimated risk",
        "tranche": "Risk band",
        "nombre": "Number of profiles",
        "plus_exposes": "Most-exposed profiles",
    },
}


class _Rapport(FPDF):
    def __init__(self, pied: str):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.pied = pied
        self.set_auto_page_break(auto=True, margin=16)
        self.set_font("Helvetica", "", 10.5)

    def footer(self):
        self.set_y(-14)
        self.set_font("Helvetica", "I", 7.5)
        self.set_text_color(*GRIS)
        self.cell(0, 8, _l1(f"{self.pied}  -  page {self.page_no()}"),
                  align="C")

    def titre(self, texte, taille=13):
        self.ln(2)
        self.set_font("Helvetica", "B", taille)
        self.set_text_color(*MARINE)
        self.cell(0, 7, _l1(texte), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1)
        self.set_text_color(0, 0, 0)

    def para(self, texte, taille=10):
        self.set_font("Helvetica", "", taille)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 5, _l1(texte), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1)

    def ligne_cle_valeur(self, cle, valeur):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*GRIS)
        self.cell(70, 6, _l1(cle))
        self.set_text_color(0, 0, 0)
        self.set_font("Helvetica", "B", 10)
        self.cell(0, 6, _l1(str(valeur)), new_x=XPos.LMARGIN, new_y=YPos.NEXT)


def _entete(pdf, sous_titre):
    pdf.set_fill_color(*MARINE)
    pdf.rect(0, 0, pdf.w, 26, "F")
    pdf.set_y(7)
    pdf.set_font("Helvetica", "B", 15)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 8, _l1("BRFSS Heart Analytics"),
             new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 5, _l1(sous_titre), align="C",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)
    pdf.set_y(32)


def _avertissement(pdf, lang="fr"):
    pdf.ln(2)
    pdf.set_fill_color(255, 249, 219)
    pdf.set_draw_color(230, 200, 90)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(120, 90, 0)
    pdf.multi_cell(
        0, 4.5, _l1(PDF_TXT[lang]["avert"]),
        fill=True, border=1, new_x=XPos.LMARGIN, new_y=YPos.NEXT,
    )
    pdf.set_text_color(0, 0, 0)


def _nb(valeur: float, lang: str, dec: int = 1) -> str:
    """Nombre formaté selon la langue (virgule fr / point en)."""
    brut = f"{valeur:.{dec}f}"
    return brut if lang == "en" else brut.replace(".", ",")


# --------------------------------------------------------------------------- #
# Rapport individuel
# --------------------------------------------------------------------------- #


def bilan_individuel(
    resume_profil: dict,
    probabilite: float,
    niveau: str,
    ratio: float,
    positionnement: dict | None,
    contributions: pd.Series,
    conseils: list,
    libelle_variable,
    lang: str = "fr",
) -> bytes:
    """Construit le bilan individuel et renvoie le PDF en octets."""
    T = PDF_TXT[lang]
    pdf = _Rapport(pied=T["pied_bilan"])
    pdf.add_page()
    _entete(pdf, T["titre_bilan"])

    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(*GRIS)
    pdf.cell(0, 5, _l1(T["genere"].format(date=date.today().strftime("%d/%m/%Y"))),
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)

    # --- Résultat ---
    pdf.titre(T["resultat"])
    couleur = ROUGE if probabilite >= 0.15 else (VERT if probabilite < 0.05 else MARINE)
    pct = f"{probabilite * 100:.1f}%" if lang == "en" else \
        f"{_nb(probabilite * 100, lang)} %"
    pdf.set_font("Helvetica", "B", 26)
    pdf.set_text_color(*couleur)
    pdf.cell(0, 12, _l1(pct), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)
    pdf.ligne_cle_valeur(T["niveau"], niveau)
    pdf.ligne_cle_valeur(T["comparaison"],
                         T["comparaison_val"].format(ratio=_nb(ratio, lang)))
    if positionnement:
        pdf.ligne_cle_valeur(
            T["position"],
            T["position_val"].format(c=f"{positionnement['percentile']:.0f}"),
        )

    # --- Profil ---
    pdf.titre(T["profil"])
    for cle, valeur in resume_profil.items():
        pdf.ligne_cle_valeur(cle, valeur)

    # --- Facteurs contributifs ---
    if contributions is not None and not contributions.empty:
        pdf.titre(T["facteurs"])
        pdf.para(T["facteurs_txt"], taille=9)
        top = contributions.reindex(
            contributions.abs().sort_values(ascending=False).index
        ).head(6)
        for variable, valeur in top.items():
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(*(ROUGE if valeur > 0 else VERT))
            pdf.cell(8, 5.5, "+" if valeur > 0 else "-")
            pdf.set_text_color(0, 0, 0)
            pdf.cell(0, 5.5, _l1(libelle_variable(variable)),
                     new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # --- Conseils ---
    pdf.titre(T["conseils"])
    for _icone, titre, message in conseils:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(*MARINE)
        pdf.multi_cell(0, 5, _l1(titre), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Helvetica", "", 9.5)
        pdf.multi_cell(0, 4.6, _l1(message), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(1.5)

    _avertissement(pdf, lang)
    return bytes(pdf.output())


# --------------------------------------------------------------------------- #
# Rapport de synthèse d'un lot
# --------------------------------------------------------------------------- #


def synthese_lot(
    nb_total: int,
    nb_signales: int,
    risque_moyen: float,
    seuil: float,
    distribution: pd.Series,
    top_profils: pd.DataFrame,
    lang: str = "fr",
) -> bytes:
    """Construit la synthèse d'un scoring par lot et renvoie le PDF en octets."""
    T = PDF_TXT[lang]
    sep = "," if lang == "en" else " "  # séparateur de milliers
    pct = (lambda v: f"{v:.1f}%") if lang == "en" else \
        (lambda v: f"{_nb(v, lang)} %")
    ent = lambda n: f"{n:,}".replace(",", sep)

    pdf = _Rapport(pied=T["pied_lot"])
    pdf.add_page()
    _entete(pdf, T["titre_lot"])

    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(*GRIS)
    pdf.cell(0, 5, _l1(T["genere"].format(date=date.today().strftime("%d/%m/%Y"))),
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)

    # --- Indicateurs clés ---
    pdf.titre(T["indicateurs"])
    pdf.ligne_cle_valeur(T["profils_analyses"], ent(nb_total))
    pdf.ligne_cle_valeur(
        T["profils_signales"],
        f"{ent(nb_signales)}  ({pct(nb_signales / nb_total * 100)})",
    )
    pdf.ligne_cle_valeur(T["seuil"], _nb(seuil, lang, 3))
    pdf.ligne_cle_valeur(T["risque_moyen"], pct(risque_moyen * 100))

    # --- Distribution ---
    pdf.titre(T["distribution"])
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(*MARINE)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(60, 6, _l1(T["tranche"]), fill=True)
    pdf.cell(40, 6, _l1(T["nombre"]), fill=True,
             new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="R")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 9)
    for i, (tranche, nb) in enumerate(distribution.items()):
        pdf.set_fill_color(*(GRIS_CLAIR if i % 2 == 0 else (255, 255, 255)))
        pdf.cell(60, 5.5, _l1(str(tranche)), fill=True)
        pdf.cell(40, 5.5, _l1(ent(int(nb))), fill=True,
                 new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="R")

    # --- Profils les plus exposés ---
    pdf.titre(T["plus_exposes"])
    colonnes = list(top_profils.columns)
    largeurs = [30] + [ (160 / (len(colonnes) - 1)) ] * (len(colonnes) - 1)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_fill_color(*MARINE)
    pdf.set_text_color(255, 255, 255)
    for col, w in zip(colonnes, largeurs):
        pdf.cell(w, 6, _l1(str(col)), fill=True, align="C")
    pdf.ln()
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 8.5)
    for i, (_, ligne) in enumerate(top_profils.iterrows()):
        pdf.set_fill_color(*(GRIS_CLAIR if i % 2 == 0 else (255, 255, 255)))
        for valeur, w in zip(ligne, largeurs):
            pdf.cell(w, 5.5, _l1(str(valeur)), fill=True, align="C")
        pdf.ln()

    _avertissement(pdf, lang)
    return bytes(pdf.output())
