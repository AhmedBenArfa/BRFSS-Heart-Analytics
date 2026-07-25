"""Comparateur : met en regard plusieurs estimations de la session.

S'appuie sur l'historique constitué depuis la page « Évaluation du risque »
(chaque estimation y est empilée). Aucune donnée n'est stockée en ligne.
"""

import pandas as pd
import streamlit as st

from utils import codebook, format_fr
from utils.i18n import t
from utils.modele import PREVALENCE_REFERENCE, niveau_de_risque

st.caption(t("comp.intro"))

historique = st.session_state.get("eval_historique", [])

if len(historique) < 2:
    st.info(t("comp.besoin_deux"), icon=":material/info:")
    st.stop()

# --- Choix des profils à comparer -----------------------------------------

P = t("comp.profil")
libelles = [
    f"{P} {i + 1} — {codebook.age()[h['codes']['age']]}, "
    f"{codebook.sexe()[h['codes']['sexe']]} ({format_fr.pourcent(h['risque'])})"
    for i, h in enumerate(historique)
]

choix = st.multiselect(
    t("comp.a_comparer"), libelles, default=libelles[-2:], max_selections=4,
)
indices = [libelles.index(c) for c in choix]

if len(indices) < 2:
    st.warning(t("comp.selectionner"))
    st.stop()

st.info(t("comp.presentation"), icon=":material/compare:")

# --- Comparaison du risque ------------------------------------------------

st.markdown(f"### {t('comp.risque_titre')}")
st.caption(t("comp.risque_legende"))

colonnes = st.columns(len(indices))
for col, i in zip(colonnes, indices):
    h = historique[i]
    niveau_cle, couleur = niveau_de_risque(h["risque"])
    with col:
        st.markdown(f"**{P} {i + 1}**")
        st.metric("r", format_fr.pourcent(h["risque"]),
                  delta=format_fr.points(h["risque"] - PREVALENCE_REFERENCE),
                  delta_color="inverse", border=True, label_visibility="collapsed")
        st.markdown(f":{couleur}[{t(niveau_cle)}]")

graphe = pd.Series(
    {f"{P} {i + 1}": historique[i]["risque"] * 100 for i in indices},
    name=t("comp.graphe"),
)
st.bar_chart(graphe, color="#C1443F", height=240, horizontal=True)

# Variables affichées dans le détail : (clé libellé, correspondance de valeurs).
VARIABLES = ["age_group", "sex", "gen_hlth", "diabetes", "bmi", "high_bp",
             "high_chol", "smoker", "stroke", "diff_walk", "phys_activity",
             "any_healthcare"]
CORRESPONDANCES = {
    "age_group": codebook.age, "sex": codebook.sexe, "gen_hlth": codebook.sante,
    "diabetes": codebook.diabete,
}


def afficher(variable: str, valeur) -> str:
    if variable == "bmi":
        return format_fr.nombre(float(valeur))
    if variable in CORRESPONDANCES:
        return CORRESPONDANCES[variable]().get(int(valeur), str(valeur))
    return codebook.oui_non().get(int(valeur), str(valeur))  # binaires


# --- Constat automatique : ce qui explique l'écart -------------------------

st.markdown(f"### {t('comp.revele_titre')}")

i_min = min(indices, key=lambda i: historique[i]["risque"])
i_max = max(indices, key=lambda i: historique[i]["risque"])
r_min = historique[i_min]["risque"]
r_max = historique[i_max]["risque"]
numero_max, numero_min = i_max + 1, i_min + 1

if r_max - r_min < 0.005:
    st.info(t("comp.tres_proche"), icon=":material/info:")
else:
    profil_max = historique[i_max]["profil"]
    profil_min = historique[i_min]["profil"]
    # Facteurs de risque binaires présents chez le plus exposé, absents chez
    # le moins exposé (libellés localisés via le codebook).
    differences = [
        codebook.libelle(var).lower()
        for var in ["high_bp", "high_chol", "smoker", "stroke", "diff_walk"]
        if int(profil_max.get(var, 0)) == 1 and int(profil_min.get(var, 0)) == 0
    ]
    if profil_max.get("diabetes", 0) > profil_min.get("diabetes", 0):
        differences.append(t("comp.diff_diabete"))
    if profil_max.get("age_group", 0) > profil_min.get("age_group", 0):
        differences.append(t("comp.diff_age"))
    if profil_max.get("bmi", 0) - profil_min.get("bmi", 0) >= 3:
        differences.append(t("comp.diff_bmi"))

    ratio = r_max / r_min if r_min > 0.001 else float("inf")
    message = t(
        "comp.constat_ratio", max=numero_max, min=numero_min,
        rmax=format_fr.pourcent(r_max), rmin=format_fr.pourcent(r_min),
        ratio=format_fr.nombre(ratio),
    )
    if differences:
        liste = (differences[0] if len(differences) == 1
                 else ", ".join(differences[:-1]) + t("comp.et") + differences[-1])
        message += t("comp.constat_facteurs", liste=liste,
                     max=numero_max, min=numero_min)
    st.warning(message, icon=":material/emoji_objects:")

st.caption(t("comp.constat_note"))

# --- Explication de chaque différence -------------------------------------

profil_a = historique[i_min]["profil"]
profil_b = historique[i_max]["profil"]

differences_detaillees = [
    var for var in VARIABLES
    if str(profil_a.get(var)) != str(profil_b.get(var))
]

if differences_detaillees:
    with st.expander(
        ":material/menu_book: " + t("comp.comprendre", a=numero_min, b=numero_max),
        expanded=True,
    ):
        for var in differences_detaillees:
            val_a = afficher(var, profil_a[var])
            val_b = afficher(var, profil_b[var])
            st.markdown(
                f"**{codebook.libelle(var)}** — {P} {numero_min} : *{val_a}* · "
                f"{P} {numero_max} : *{val_b}*"
            )
            st.caption(t(f"effet.{var}"))

# --- Tableau détaillé -----------------------------------------------------

CARAC = t("comp.caracteristique")
lignes = []
for variable in VARIABLES:
    ligne = {CARAC: codebook.libelle(variable)}
    for i in indices:
        ligne[f"{P} {i + 1}"] = afficher(variable, historique[i]["profil"][variable])
    lignes.append(ligne)

tableau = pd.DataFrame(lignes).set_index(CARAC)

st.markdown(f"### {t('comp.detail_titre')}")
st.caption(t("comp.detail_legende"))


def surligner_differences(ligne):
    couleur = ("background-color: rgba(193,68,63,0.12)"
               if len(set(ligne.values)) > 1 else "")
    return [couleur] * len(ligne)


st.dataframe(tableau.style.apply(surligner_differences, axis=1), width="stretch")
st.caption(t("comp.surligne"))

st.divider()
st.warning(t("commun.usage_pedago"), icon=":material/warning:")
