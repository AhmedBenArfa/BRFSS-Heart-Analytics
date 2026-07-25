"""Page d'évaluation individuelle du risque cardiovasculaire.

Le résultat est conservé dans st.session_state : il persiste ainsi lorsque
l'utilisateur télécharge le bilan PDF ou explore le simulateur, actions qui
provoquent un rerun sans nouvelle soumission du formulaire.
"""

import json

import pandas as pd
import streamlit as st

from utils import codebook, conseils, format_fr, rapport_pdf, reference, simulateur
from utils.i18n import langue, t
from utils.modele import (
    PREVALENCE_REFERENCE,
    charger_metadonnees,
    contributions,
    estimer,
    niveau_de_risque,
)

meta = charger_metadonnees()

st.caption(t("eval.intro"))

# --- Formulaire -----------------------------------------------------------

with st.form("profil"):
    st.markdown(f"##### {t('eval.sec_socio')}")
    c1, c2, c3, c4 = st.columns(4)
    age = c1.selectbox(t("eval.age"), list(codebook.age()),
                       format_func=codebook.age().get, index=8)
    sexe = c2.selectbox(t("eval.sexe"), list(codebook.sexe()),
                        format_func=codebook.sexe().get)
    education = c3.selectbox(t("eval.education"), list(codebook.education()),
                            format_func=codebook.education().get, index=3)
    revenu = c4.selectbox(t("eval.revenu"), list(codebook.revenu()),
                          format_func=codebook.revenu().get, index=4)

    st.markdown(f"##### {t('eval.sec_sante')}")
    c1, c2, c3 = st.columns(3)
    sante = c1.selectbox(t("eval.sante_percue"), list(codebook.sante()),
                         format_func=codebook.sante().get, index=2)
    imc = c2.number_input(t("eval.imc"), 12.0, 98.0, 27.0, 0.5,
                          help=t("eval.imc_aide"))
    diabete = c3.selectbox(t("eval.diabete"), list(codebook.diabete()),
                           format_func=codebook.diabete().get)

    c1, c2 = st.columns(2)
    jours_mental = c1.slider(t("eval.jours_mental"), 0, 30, 0)
    jours_physique = c2.slider(t("eval.jours_physique"), 0, 30, 0)

    st.markdown(f"##### {t('eval.sec_antecedents')}")
    c1, c2, c3, c4 = st.columns(4)
    hypertension = c1.checkbox(t("eval.hypertension"))
    cholesterol = c2.checkbox(t("eval.cholesterol"))
    avc = c3.checkbox(t("eval.avc"))
    marche = c4.checkbox(t("eval.marche"))

    st.markdown(f"##### {t('eval.sec_habitudes')}")
    c1, c2, c3, c4 = st.columns(4)
    fumeur = c1.checkbox(t("eval.fumeur"))
    activite = c2.checkbox(t("eval.activite"), value=True)
    fruits = c3.checkbox(t("eval.fruits"), value=True)
    legumes = c4.checkbox(t("eval.legumes"), value=True)

    st.markdown(f"##### {t('eval.sec_soins')}")
    c1, c2, c3 = st.columns(3)
    assurance = c1.checkbox(t("eval.assurance"), value=True)
    renoncement = c2.checkbox(t("eval.renoncement"))
    depistage = c3.checkbox(t("eval.depistage"), value=True)
    alcool = st.checkbox(t("eval.alcool"), help=t("eval.alcool_aide"))

    valide = st.form_submit_button(t("eval.bouton"), type="primary")

# --- Calcul à la soumission, stocké en session ----------------------------

if valide:
    profil = pd.DataFrame([{
        "bmi": imc, "ment_hlth_days": jours_mental,
        "phys_hlth_days": jours_physique, "gen_hlth": sante, "age_group": age,
        "education": education, "income": revenu, "diabetes": diabete,
        "high_bp": int(hypertension), "high_chol": int(cholesterol),
        "chol_check": int(depistage), "smoker": int(fumeur), "stroke": int(avc),
        "phys_activity": int(activite), "fruits": int(fruits),
        "veggies": int(legumes), "hvy_alcohol": int(alcool),
        "any_healthcare": int(assurance), "no_doc_cost": int(renoncement),
        "diff_walk": int(marche), "sex": sexe,
    }])
    probabilite = float(estimer(profil).iloc[0])

    st.session_state["eval_resultat"] = {
        "profil": profil, "probabilite": probabilite,
        "age": age, "sexe": sexe, "imc": imc, "sante": sante,
    }
    # Historique : on stocke le profil complet (codes, indépendant de la langue),
    # le risque et les codes de résumé — les libellés sont rendus à l'affichage.
    historique = st.session_state.setdefault("eval_historique", [])
    historique.append({
        "codes": {"age": age, "sexe": sexe, "imc": imc, "sante": sante},
        "risque": probabilite,
        "profil": {k: (int(v) if isinstance(v, bool) else v)
                   for k, v in profil.iloc[0].to_dict().items()},
    })

if "eval_resultat" not in st.session_state:
    st.info(t("eval.invite"), icon=":material/info:")
    st.stop()

# --- Restitution du dernier résultat --------------------------------------

res = st.session_state["eval_resultat"]
profil = res["profil"]
probabilite = res["probabilite"]
niveau_cle, couleur = niveau_de_risque(probabilite)
niveau = t(niveau_cle)
ratio = probabilite / PREVALENCE_REFERENCE
position = reference.positionner(probabilite, res["age"], res["sexe"])

st.divider()
st.markdown(f"### {t('eval.resultat')}")

with st.container(horizontal=True):
    st.metric(t("eval.risque_estime"), format_fr.pourcent(probabilite), border=True)
    st.metric(t("eval.niveau"), niveau, border=True)
    st.metric(
        t("eval.comparaison"), f"× {format_fr.nombre(ratio)}",
        delta=format_fr.points(probabilite - PREVALENCE_REFERENCE),
        border=True, help=t("eval.comparaison_aide"),
    )
    if position:
        st.metric(
            t("eval.position"), f"{position['percentile']:.0f}e", border=True,
            help=t("eval.position_aide"),
        )

st.progress(min(probabilite, 1.0))
st.markdown(t(
    "eval.phrase_risque", couleur=couleur,
    risque=format_fr.pourcent(probabilite), ratio=format_fr.nombre(ratio),
    moyenne=format_fr.pourcent(PREVALENCE_REFERENCE),
))

# --- D : positionnement dans la population --------------------------------

if position:
    ecart = probabilite - position["moyenne_pairs"]
    comparatif = t(
        "eval.superieur" if ecart > 0.005
        else "eval.inferieur" if ecart < -0.005 else "eval.comparable"
    )
    st.markdown(t(
        "eval.position_texte", comparatif=comparatif,
        moyenne=format_fr.pourcent(position["moyenne_pairs"]),
        centile=f"{position['percentile']:.0f}",
    ))

# --- Contributions (facteurs) ---------------------------------------------

shap_valeurs = contributions(profil)
if not shap_valeurs.empty:
    st.markdown(f"### {t('eval.facteurs_titre')}")
    st.caption(t("eval.facteurs_legende"))
    top = shap_valeurs.reindex(
        shap_valeurs.abs().sort_values(ascending=False).index
    ).head(8).sort_values()
    tableau = pd.DataFrame({
        "facteur": [codebook.libelle(v) for v in top.index],
        t("eval.augmente"): [v if v > 0 else None for v in top.values],
        t("eval.diminue"): [v if v <= 0 else None for v in top.values],
    }).set_index("facteur")
    st.bar_chart(tableau, horizontal=True, color=["#C1443F", "#2E5C8A"],
                 height=300)

# --- B : simulateur « et si… » --------------------------------------------

scenarios = simulateur.scenarios(profil, probabilite)
if scenarios:
    st.markdown(f"### {t('eval.sim_titre')}")
    st.caption(t("eval.sim_legende"))

    combine = simulateur.scenario_combine(profil)
    if combine and (probabilite - combine["risque"]) > 0.005:
        gain = probabilite - combine["risque"]
        st.success(t(
            "eval.sim_combine", avant=format_fr.pourcent(probabilite),
            apres=format_fr.pourcent(combine["risque"]),
            gain=format_fr.points(-gain).replace("-", ""),
        ), icon=":material/trending_down:")

    for s in scenarios:
        gain = -s["delta"]
        cols = st.columns([5, 2, 2])
        cols[0].markdown(f"{s['icone']} {s['libelle']}")
        cols[1].metric("r", format_fr.pourcent(s["risque"]),
                       label_visibility="collapsed")
        cols[2].markdown(
            f":green[**−{format_fr.points(gain).replace('+', '').replace('-', '')}**]"
            if gain > 0.0005 else t("eval.sim_negligeable")
        )

# --- C : conseils ---------------------------------------------------------

liste_conseils = conseils.generer(profil)
st.markdown(f"### {t('eval.conseils_titre')}")
for icone, titre, message in liste_conseils:
    with st.container(border=True):
        st.markdown(f"**{icone} {titre}**")
        st.markdown(message)

# --- A : téléchargement du bilan PDF --------------------------------------

resume_profil = {
    codebook.libelle("age_group"): codebook.age()[res["age"]],
    codebook.libelle("sex"): codebook.sexe()[res["sexe"]],
    codebook.libelle("bmi"): format_fr.nombre(res["imc"]),
    codebook.libelle("gen_hlth"): codebook.sante()[res["sante"]],
}
pdf_octets = rapport_pdf.bilan_individuel(
    resume_profil, probabilite, niveau, ratio, position, shap_valeurs,
    liste_conseils, codebook.libelle, lang=langue(),
)
st.download_button(
    t("eval.pdf_bouton"), pdf_octets, "bilan_risque_cardiaque.pdf",
    "application/pdf", type="primary", icon=":material/download:",
)

# --- G : historique de session + export / import --------------------------

historique = st.session_state.get("eval_historique", [])
if historique:
    with st.expander(
        ":material/history: " + t("eval.hist_titre", n=len(historique))
    ):
        if len(historique) > 1:
            hist = pd.DataFrame([{
                t("eval.age"): codebook.age()[h["codes"]["age"]],
                t("eval.sexe"): codebook.sexe()[h["codes"]["sexe"]],
                t("eval.imc"): h["codes"]["imc"],
                t("eval.sante_percue"): codebook.sante()[h["codes"]["sante"]],
                t("col.risque_estime"): h["risque"] * 100,
            } for h in historique])
            st.dataframe(
                hist, hide_index=True,
                column_config={
                    t("col.risque_estime"): st.column_config.ProgressColumn(
                        t("col.risque_estime"), format="%.1f %%",
                        min_value=0.0, max_value=100.0,
                    ),
                },
            )
            st.caption(t("eval.hist_compare"))

        st.markdown(t("eval.hist_sauver"))
        c1, c2 = st.columns(2)
        c1.download_button(
            t("eval.hist_exporter"),
            json.dumps(historique, ensure_ascii=False, indent=2).encode("utf-8"),
            "mon_historique_risque.json", "application/json",
            icon=":material/save:", width="stretch",
        )
        fichier = c2.file_uploader(
            t("eval.hist_restaurer"), type="json", label_visibility="collapsed",
        )
        if fichier is not None:
            try:
                importe = json.loads(fichier.getvalue().decode("utf-8"))
                if isinstance(importe, list) and all(
                    "profil" in e and "risque" in e for e in importe
                ):
                    st.session_state["eval_historique"] = importe
                    st.success(t("eval.hist_restaure_ok", n=len(importe)))
                    st.rerun()
                else:
                    st.error(t("eval.hist_invalide"))
            except Exception:
                st.error(t("eval.hist_illisible"))

        if st.button(t("eval.hist_effacer"), icon=":material/delete:"):
            st.session_state["eval_historique"] = []
            st.rerun()

st.divider()
st.warning(t("commun.avertissement"), icon=":material/warning:")
