"""Page de méthodologie : d'où vient le modèle, ce qu'il vaut, ses limites."""

import streamlit as st

from utils import format_fr
from utils.i18n import t
from utils.modele import PREVALENCE_REFERENCE, charger_metadonnees

meta = charger_metadonnees()
perf = meta["performances_test"]

st.caption(t("met.intro"))

# --- Le modèle ------------------------------------------------------------

st.markdown(f"### {t('met.modele_titre')}")

with st.container(horizontal=True):
    st.metric(t("met.algo"), meta["modele"], border=True)
    st.metric("ROC-AUC", format_fr.nombre(perf["roc_auc"], 3), border=True,
              help=t("met.roc_aide"))
    st.metric("PR-AUC", format_fr.nombre(perf["pr_auc"], 3), border=True,
              help=t("met.pr_aide", ref=format_fr.nombre(PREVALENCE_REFERENCE, 3)))
    st.metric(t("met.rappel"), format_fr.pourcent(perf["rappel"], 0), border=True,
              help=t("met.rappel_aide"))
    st.metric(t("met.precision"), format_fr.pourcent(perf["precision"], 0),
              border=True, help=t("met.precision_aide"))

st.markdown(t("met.modele_txt",
              n_train=format_fr.entier(meta["n_entrainement"]),
              n_test=format_fr.entier(meta["n_test"])))

# --- Le seuil -------------------------------------------------------------

st.markdown(f"### {t('met.seuil_titre')}")
st.markdown(t(
    "met.seuil_txt", prev=format_fr.pourcent(PREVALENCE_REFERENCE),
    seuil=format_fr.nombre(meta["seuil_decision"], 3),
    rappel=format_fr.pourcent(meta["rappel_cible"], 0),
    precision=format_fr.pourcent(perf["precision"], 0),
))
st.info(t("met.seuil_info"), icon=":material/lightbulb:")

# --- Les données ----------------------------------------------------------

st.markdown(f"### {t('met.donnees_titre')}")
st.markdown(t("met.donnees_txt"))

# --- Limites --------------------------------------------------------------

st.markdown(f"### {t('met.limites_titre')}")
st.error(t("met.limites_err"), icon=":material/warning:")

for titre, txt in [("met.lim1_titre", "met.lim1_txt"),
                   ("met.lim2_titre", "met.lim2_txt"),
                   ("met.lim3_titre", "met.lim3_txt"),
                   ("met.lim4_titre", "met.lim4_txt")]:
    with st.container(border=True):
        st.markdown(f"**{t(titre)}**")
        st.markdown(t(txt))

st.divider()
st.caption(t("met.footer"))
