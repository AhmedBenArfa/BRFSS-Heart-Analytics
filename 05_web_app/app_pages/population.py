"""Tableau de bord population : où se situe un individu dans le paysage BRFSS.

Reprend les découvertes de l'analyse exploratoire et du data mining, à partir des
données de référence embarquées.
"""

import pandas as pd
import streamlit as st

from utils import codebook, format_fr, reference
from utils.i18n import t

agregats = reference.charger_agregats()
echantillon = reference.charger_echantillon()

if not agregats or echantillon.empty:
    st.warning(t("ref.absente"), icon=":material/warning:")
    st.stop()

st.caption(t("pop.intro"))

# Étiquettes des tranches de risque (identiques dans les deux langues).
TRANCHES = ["< 5 %", "5-10 %", "10-20 %", "20-40 %", "> 40 %"]
BORNES = [0, 0.05, 0.10, 0.20, 0.40, 1.0]

# --- Indicateurs globaux --------------------------------------------------

with st.container(horizontal=True):
    st.metric(t("pop.population"),
              format_fr.entier(agregats["n_population_totale"]), border=True)
    st.metric(t("pop.prevalence"),
              format_fr.pourcent(agregats["prevalence_reelle_pct"] / 100),
              border=True, help=t("pop.prevalence_aide"))
    st.metric(t("pop.nb_profils"), "4", border=True,
              help=t("pop.nb_profils_aide"))

# --- Risque par âge et distribution ---------------------------------------

col1, col2 = st.columns(2)

with col1:
    with st.container(border=True):
        st.markdown(f"**{t('pop.risque_age')}**")
        par_age = pd.Series(
            {codebook.age()[int(a)]: v
             for a, v in agregats["risque_moyen_par_age"].items()},
            name=t("pop.risque_age"),
        )
        st.bar_chart(par_age, color="#C1443F", height=280)

with col2:
    with st.container(border=True):
        st.markdown(f"**{t('pop.distribution')}**")
        tranches = pd.cut(
            echantillon["risque"], bins=BORNES, labels=TRANCHES,
        ).value_counts().sort_index()
        st.bar_chart(tranches, color="#2E5C8A", height=280)

# --- Les quatre profils ---------------------------------------------------

st.markdown(f"### {t('pop.profils_titre')}")
st.caption(t("pop.profils_legende"))

profils = sorted(agregats["profils"], key=lambda p: p["taux_maladie_pct"])
colonnes = st.columns(len(profils))
couleurs_niveau = ["green", "blue", "orange", "red"]

for col, profil, couleur in zip(colonnes, profils, couleurs_niveau):
    nom_profil = t(f"profil.{profil['id']}")
    with col:
        with st.container(border=True):
            st.markdown(f"**{nom_profil}**")
            st.markdown(
                f":{couleur}[**"
                f"{format_fr.pourcent(profil['taux_maladie_pct'] / 100, 0)}** "
                f"{t('pop.atteints')}]"
            )
            st.caption(t(
                "pop.part_imc", part=f"{profil['part_pct']:.0f}",
                imc=format_fr.nombre(profil["imc_moyen"]),
            ))
            if profil["sans_couverture_pct"] > 50:
                st.caption(":orange[" + t(
                    "pop.sans_couverture",
                    pct=f"{profil['sans_couverture_pct']:.0f}",
                ) + "]")

st.info(t("pop.a_retenir"), icon=":material/lightbulb:")

# --- Risque estimé vs réalité ---------------------------------------------

with st.container(border=True):
    st.markdown(f"**{t('pop.calib_titre')}**")
    st.caption(t("pop.calib_legende"))
    ech = echantillon.copy()
    ech["tranche"] = pd.cut(ech["risque"], bins=BORNES, labels=TRANCHES)
    calib = ech.groupby("tranche", observed=True).agg(
        estime=("risque", "mean"),
        reels=("heart_disease", "mean"),
    ) * 100
    calib.columns = [t("pop.calib_estime"), t("pop.calib_reels")]
    st.bar_chart(calib, height=280, color=["#C1443F", "#2E5C8A"], stack=False)

st.divider()
st.caption(t("pop.source"))
