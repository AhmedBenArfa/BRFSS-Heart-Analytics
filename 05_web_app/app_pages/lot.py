"""Page de scoring par lot : estimation du risque sur un fichier entier."""

import pandas as pd
import streamlit as st

from utils import codebook, format_fr, rapport_pdf
from utils.i18n import langue, t
from utils.modele import PREVALENCE_REFERENCE, charger_metadonnees, estimer

meta = charger_metadonnees()
variables = meta["variables"]
seuil = meta["seuil_decision"]

TRANCHES = ["< 5 %", "5-10 %", "10-20 %", "20-40 %", "> 40 %"]
BORNES = [0, 0.05, 0.10, 0.20, 0.40, 1.0]

st.caption(t("lot.intro", n=len(variables)))

with st.expander(t("lot.format"), icon=":material/table_view:"):
    st.markdown(t("lot.format_texte"))
    st.code(", ".join(variables), language=None)
    st.download_button(
        t("lot.gabarit"),
        pd.DataFrame(columns=variables).to_csv(index=False).encode("utf-8"),
        "gabarit_profils.csv", "text/csv", icon=":material/download:",
    )

fichier = st.file_uploader(t("lot.fichier"), type="csv")

if fichier is None:
    st.info(t("lot.aucun"), icon=":material/info:")
    st.stop()

try:
    donnees = pd.read_csv(fichier)
except Exception as erreur:
    st.error(t("lot.lecture_ko", err=erreur))
    st.stop()

# --- Contrôle des colonnes ------------------------------------------------

manquantes = [v for v in variables if v not in donnees.columns]
if manquantes:
    st.error(t("lot.manquantes", n=len(manquantes),
              liste=", ".join(f"`{c}`" for c in manquantes)))
    st.stop()

if donnees.empty:
    st.warning(t("lot.vide"))
    st.stop()

nb_nuls = int(donnees[variables].isna().sum().sum())
if nb_nuls:
    st.error(t("lot.nuls", n=nb_nuls))
    st.stop()

# --- Estimation -----------------------------------------------------------

with st.spinner(t("lot.spinner", n=format_fr.entier(len(donnees)))):
    resultats = donnees.copy()
    resultats["risque_estime"] = estimer(donnees)
    resultats["signale"] = (resultats["risque_estime"] >= seuil).astype(int)

nb_signales = int(resultats["signale"].sum())

st.success(t("lot.analyses", n=format_fr.entier(len(resultats))),
           icon=":material/check_circle:")

with st.container(horizontal=True):
    st.metric(t("lot.m_analyses"), format_fr.entier(len(resultats)), border=True)
    st.metric(t("lot.m_signales"), format_fr.entier(nb_signales), border=True,
              help=t("lot.m_signales_aide", seuil=format_fr.nombre(seuil, 3)))
    st.metric(t("lot.m_part"), format_fr.pourcent(nb_signales / len(resultats)),
              border=True)
    st.metric(t("lot.m_moyen"), format_fr.pourcent(resultats["risque_estime"].mean()),
              border=True,
              help=t("lot.m_moyen_aide", ref=format_fr.pourcent(PREVALENCE_REFERENCE)))

# --- Distribution ---------------------------------------------------------

col_gauche, col_droite = st.columns([3, 2])

with col_gauche:
    with st.container(border=True):
        st.markdown(f"**{t('lot.distribution')}**")
        tranches = pd.cut(resultats["risque_estime"], bins=BORNES,
                          labels=TRANCHES).value_counts().sort_index()
        st.bar_chart(tranches, color="#C1443F", height=260)

with col_droite:
    with st.container(border=True):
        st.markdown(f"**{t('lot.plus_exposes')}**")
        top = resultats.nlargest(10, "risque_estime")[
            ["risque_estime", "age_group", "gen_hlth", "high_bp"]].copy()
        top["risque_estime"] *= 100  # la barre formate la valeur brute
        top["age_group"] = top["age_group"].map(codebook.age())
        top["gen_hlth"] = top["gen_hlth"].map(codebook.sante())
        top["high_bp"] = top["high_bp"].map(codebook.oui_non())
        top.columns = [t("lot.col_risque"), t("lot.col_age"),
                       t("lot.col_sante"), t("lot.col_hta")]
        st.dataframe(
            top, hide_index=True, height=260,
            column_config={
                t("lot.col_risque"): st.column_config.ProgressColumn(
                    t("lot.col_risque"), format="%.1f %%",
                    min_value=0.0, max_value=100.0,
                ),
            },
        )

# --- Export : CSV détaillé + synthèse PDF ---------------------------------

apercu_pdf = resultats.nlargest(8, "risque_estime")[
    ["risque_estime", "age_group", "gen_hlth", "high_bp"]].copy()
apercu_pdf["risque_estime"] = (apercu_pdf["risque_estime"] * 100).map(
    lambda v: format_fr.pourcent(v / 100)
)
apercu_pdf["age_group"] = apercu_pdf["age_group"].map(codebook.age())
apercu_pdf["gen_hlth"] = apercu_pdf["gen_hlth"].map(codebook.sante())
apercu_pdf["high_bp"] = apercu_pdf["high_bp"].map(codebook.oui_non())
apercu_pdf.columns = [t("lot.col_risque"), t("lot.col_age"),
                      t("lot.col_sante"), t("lot.col_hta")]

pdf_lot = rapport_pdf.synthese_lot(
    nb_total=len(resultats), nb_signales=nb_signales,
    risque_moyen=float(resultats["risque_estime"].mean()),
    seuil=seuil, distribution=tranches, top_profils=apercu_pdf, lang=langue(),
)

col_csv, col_pdf = st.columns(2)
col_csv.download_button(
    t("lot.dl_csv"), resultats.to_csv(index=False).encode("utf-8"),
    "profils_scores.csv", "text/csv", type="primary", icon=":material/download:",
)
col_pdf.download_button(
    t("lot.dl_pdf"), pdf_lot, "synthese_scoring.pdf", "application/pdf",
    icon=":material/picture_as_pdf:",
)

with st.expander(t("lot.voir_tout")):
    st.dataframe(resultats, height=340)

st.warning(t("lot.avertissement"), icon=":material/warning:")
