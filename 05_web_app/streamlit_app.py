"""BRFSS Heart Analytics — application d'estimation du risque cardiovasculaire.

Point d'entrée : configure la page, le sélecteur de langue et la navigation.

Lancement :
    streamlit run streamlit_app.py
"""

import streamlit as st

from utils import i18n

st.set_page_config(
    page_title=i18n.t("app.titre"),
    page_icon=":material/cardiology:",
    layout="wide",
)

# Sélecteur de langue, aligné à droite au-dessus du contenu.
_, colonne_langue = st.columns([5, 1])
with colonne_langue:
    i18n.selecteur()

pages = [
    st.Page("app_pages/evaluation.py", title=i18n.t("nav.evaluation"),
            icon=":material/monitor_heart:", default=True),
    st.Page("app_pages/population.py", title=i18n.t("nav.tableau"),
            icon=":material/bar_chart:"),
    st.Page("app_pages/comparateur.py", title=i18n.t("nav.comparateur"),
            icon=":material/compare_arrows:"),
    st.Page("app_pages/lot.py", title=i18n.t("nav.lot"),
            icon=":material/table_view:"),
    st.Page("app_pages/equite.py", title=i18n.t("nav.equite"),
            icon=":material/balance:"),
    st.Page("app_pages/methodologie.py", title=i18n.t("nav.methodologie"),
            icon=":material/science:"),
    st.Page("app_pages/assistant.py", title=i18n.t("nav.assistant"),
            icon=":material/robot_2:"),
]

page = st.navigation(pages, position="top")

# Titre commun à toutes les pages : elles n'appellent donc pas st.title.
st.title(f"{page.icon} {page.title}")

page.run()
