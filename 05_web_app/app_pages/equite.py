"""Page « Équité du modèle » — performances et calibration par sous-groupe.

Démarche d'IA responsable : un modèle peut être performant en moyenne tout en
l'étant moins pour certains groupes. On vérifie ici que la qualité et la
calibration restent homogènes selon le sexe et l'âge. Tout est calculé depuis
l'échantillon de référence embarqué.
"""

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import roc_auc_score

from utils import codebook, format_fr, reference
from utils.i18n import t

st.caption(t("eq.intro"))

ech = reference.charger_echantillon()
if ech.empty:
    st.warning(t("ref.absente"), icon=":material/warning:")
    st.stop()


@st.cache_data
def metriques_par_groupe(colonne: str, avec_codebook: bool,
                         bandes: dict | None = None) -> pd.DataFrame:
    """Performance et calibration par modalité d'un sous-groupe."""
    data = ech.copy()
    if bandes is not None:
        data["_groupe"] = pd.cut(data[colonne], bins=bandes["bornes"],
                                 labels=bandes["labels"], right=False)
        cle = "_groupe"
    else:
        cle = colonne

    lignes = []
    for modalite, sous in data.groupby(cle, observed=True):
        n = len(sous)
        positifs = int(sous["heart_disease"].sum())
        auc = (roc_auc_score(sous["heart_disease"], sous["risque"])
               if 0 < positifs < n and n >= 100 else np.nan)
        nom = codebook.sexe().get(int(modalite), str(modalite)) if avec_codebook \
            else str(modalite)
        lignes.append({
            t("eq.groupe"): nom,
            t("eq.effectif"): n,
            t("eq.prevalence"): sous["heart_disease"].mean() * 100,
            t("eq.estime"): sous["risque"].mean() * 100,
            "AUC": auc,
        })
    return pd.DataFrame(lignes)


# --- Performance globale --------------------------------------------------

auc_global = roc_auc_score(ech["heart_disease"], ech["risque"])
ecart_calib = abs(ech["risque"].mean() - ech["heart_disease"].mean()) * 100

with st.container(horizontal=True):
    st.metric(t("eq.auc_global"), format_fr.nombre(auc_global, 3), border=True,
              help=t("eq.auc_global_aide"))
    st.metric(t("eq.calib_global"), f"{format_fr.nombre(ecart_calib, 2)} pts",
              border=True, help=t("eq.calib_global_aide"))
    st.metric(t("eq.taille"), format_fr.entier(len(ech)), border=True)

st.caption(t("eq.calcul_note", n=format_fr.entier(len(ech))))

_config = {
    t("eq.effectif"): st.column_config.NumberColumn(format="%d"),
    t("eq.prevalence"): st.column_config.NumberColumn(format="%.1f"),
    t("eq.estime"): st.column_config.NumberColumn(format="%.1f"),
    "AUC": st.column_config.NumberColumn(format="%.3f"),
}

# --- Par sexe -------------------------------------------------------------

st.markdown(f"### {t('eq.selon_sexe')}")
par_sexe = metriques_par_groupe("sex", avec_codebook=True)
st.dataframe(par_sexe, hide_index=True, width="stretch", column_config=_config)

# --- Par tranche d'âge ----------------------------------------------------

st.markdown(f"### {t('eq.selon_age')}")
bandes_age = {
    "bornes": [1, 5, 8, 11, 14],
    "labels": [t("eq.age_18_39"), t("eq.age_40_54"), t("eq.age_55_69"),
               t("eq.age_70")],
}
par_age = metriques_par_groupe("age_group", avec_codebook=False, bandes=bandes_age)
st.dataframe(par_age, hide_index=True, width="stretch", column_config=_config)

# --- Interprétation -------------------------------------------------------

ecart_sexe = abs(par_sexe["AUC"].dropna().max() - par_sexe["AUC"].dropna().min())
tous = pd.concat([par_sexe, par_age], ignore_index=True)
calib_ok = (tous[t("eq.estime")] - tous[t("eq.prevalence")]).abs().max() < 1.5

st.markdown(f"### {t('eq.interpretation')}")

if ecart_sexe < 0.03 and calib_ok:
    st.success(t("eq.pas_biais", ecart=format_fr.nombre(ecart_sexe, 3)),
               icon=":material/verified:")

st.info(t("eq.classement_calibration"), icon=":material/insights:")

with st.container(border=True):
    st.markdown(f"**{t('eq.comment_lire')}**")
    st.markdown(t("eq.comment_lire_texte"))

st.info(t("eq.pourquoi"), icon=":material/balance:")

st.divider()
st.caption(t("eq.limite"))
