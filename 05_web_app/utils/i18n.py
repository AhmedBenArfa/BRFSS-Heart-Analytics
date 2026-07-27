"""Internationalisation (français / anglais).

La langue est conservée dans st.session_state. `t(cle)` renvoie la chaîne dans
la langue active. Les traductions sont regroupées par page dans TEXTES.

Convention des clés : « page.element » (ex. « eval.titre »).
"""

from __future__ import annotations

import streamlit as st

LANGUES = {"fr": "Français", "en": "English"}
DEFAUT = "fr"


def langue() -> str:
    """Langue active (code « fr » ou « en »)."""
    return st.session_state.get("langue", DEFAUT)


def definir_langue(code: str) -> None:
    st.session_state["langue"] = code if code in LANGUES else DEFAUT


def selecteur() -> None:
    """Affiche le sélecteur de langue et mémorise le choix."""
    actuel = langue()
    choix = st.segmented_control(
        "Langue / Language",
        options=list(LANGUES),
        format_func=lambda c: LANGUES[c],
        default=actuel,
        label_visibility="collapsed",
        key="_selecteur_langue",
    )
    if choix and choix != actuel:
        definir_langue(choix)
        st.rerun()


def t(cle: str, **kwargs) -> str:
    """Traduit une clé dans la langue active. Interpole les {paramètres}."""
    entree = TEXTES.get(cle)
    if entree is None:
        return cle  # clé manquante : visible, donc corrigeable
    texte = entree.get(langue(), entree.get(DEFAUT, cle))
    return texte.format(**kwargs) if kwargs else texte


# ===========================================================================
# Traductions
# ===========================================================================

TEXTES: dict[str, dict[str, str]] = {
    # ---- Navigation ----
    "nav.evaluation": {"fr": "Évaluation du risque", "en": "Risk assessment"},
    "nav.tableau": {"fr": "Tableau de bord", "en": "Dashboard"},
    "nav.comparateur": {"fr": "Comparateur", "en": "Comparator"},
    "nav.lot": {"fr": "Scoring par lot", "en": "Batch scoring"},
    "nav.equite": {"fr": "Équité du modèle", "en": "Model fairness"},
    "nav.methodologie": {"fr": "Méthodologie", "en": "Methodology"},
    "nav.assistant": {"fr": "Assistant", "en": "Assistant"},
    "app.titre": {
        "fr": "Risque cardiovasculaire — BRFSS",
        "en": "Cardiovascular risk — BRFSS",
    },

    # ---- Commun ----
    "commun.avertissement": {
        "fr": "**Ceci n'est pas un diagnostic médical.** Cette estimation "
              "statistique traduit une association observée dans une population, "
              "à un instant donné. Elle ne prédit pas la survenue d'un accident "
              "cardiaque et ne remplace en aucun cas l'avis d'un professionnel de "
              "santé.",
        "en": "**This is not a medical diagnosis.** This statistical estimate "
              "reflects an association observed in a population at a single point "
              "in time. It does not predict the occurrence of a cardiac event and "
              "is in no way a substitute for the advice of a health professional.",
    },
    "commun.usage_pedago": {
        "fr": "**Usage pédagogique uniquement.** Ces estimations traduisent des "
              "associations statistiques, non des diagnostics.",
        "en": "**Educational use only.** These estimates reflect statistical "
              "associations, not diagnoses.",
    },
    "commun.risque_moyen_pop": {
        "fr": "risque moyen de la population", "en": "population average risk",
    },

    # ---- Page évaluation ----
    "eval.intro": {
        "fr": "Renseignez le profil ci-dessous. L'estimation repose sur les "
              "déclarations de 253 680 répondants à l'enquête de santé BRFSS 2015.",
        "en": "Fill in the profile below. The estimate is based on the responses "
              "of 253,680 participants in the BRFSS 2015 health survey.",
    },
    "eval.sec_socio": {"fr": "Profil socio-démographique",
                       "en": "Socio-demographic profile"},
    "eval.sec_sante": {"fr": "État de santé", "en": "Health status"},
    "eval.sec_antecedents": {"fr": "Antécédents médicaux",
                             "en": "Medical history"},
    "eval.sec_habitudes": {"fr": "Habitudes de vie", "en": "Lifestyle"},
    "eval.sec_soins": {"fr": "Accès aux soins", "en": "Access to care"},
    "eval.age": {"fr": "Tranche d'âge", "en": "Age group"},
    "eval.sexe": {"fr": "Sexe", "en": "Sex"},
    "eval.education": {"fr": "Niveau d'études", "en": "Education level"},
    "eval.revenu": {"fr": "Revenu du foyer", "en": "Household income"},
    "eval.sante_percue": {"fr": "Santé perçue", "en": "Perceived health"},
    "eval.imc": {"fr": "Indice de masse corporelle", "en": "Body mass index"},
    "eval.imc_aide": {"fr": "Poids (kg) divisé par la taille au carré (m²)",
                      "en": "Weight (kg) divided by height squared (m²)"},
    "eval.diabete": {"fr": "Diabète", "en": "Diabetes"},
    "eval.jours_mental": {"fr": "Jours de mal-être mental (sur 30)",
                          "en": "Days of poor mental health (out of 30)"},
    "eval.jours_physique": {"fr": "Jours de mal-être physique (sur 30)",
                            "en": "Days of poor physical health (out of 30)"},
    "eval.hypertension": {"fr": "Hypertension", "en": "High blood pressure"},
    "eval.cholesterol": {"fr": "Cholestérol élevé", "en": "High cholesterol"},
    "eval.avc": {"fr": "Antécédent d'AVC", "en": "History of stroke"},
    "eval.marche": {"fr": "Difficulté à marcher", "en": "Difficulty walking"},
    "eval.fumeur": {"fr": "Fumeur (ou ancien)", "en": "Smoker (or former)"},
    "eval.activite": {"fr": "Activité physique", "en": "Physical activity"},
    "eval.fruits": {"fr": "Fruits quotidiens", "en": "Daily fruit"},
    "eval.legumes": {"fr": "Légumes quotidiens", "en": "Daily vegetables"},
    "eval.assurance": {"fr": "Couverture santé", "en": "Health coverage"},
    "eval.renoncement": {"fr": "Renoncement aux soins (coût)",
                         "en": "Forwent care (cost)"},
    "eval.depistage": {"fr": "Cholestérol dosé (5 ans)",
                       "en": "Cholesterol checked (5 yrs)"},
    "eval.alcool": {"fr": "Consommation d'alcool excessive",
                    "en": "Heavy alcohol consumption"},
    "eval.alcool_aide": {
        "fr": "Attention : dans ces données, la consommation excessive d'alcool "
              "est paradoxalement associée à un risque plus faible (biais de "
              "sélection — les personnes déjà malades arrêtent souvent de boire). "
              "Cocher cette case peut donc faire légèrement baisser l'estimation. "
              "Cela ne signifie pas que l'alcool protège le cœur, au contraire.",
        "en": "Note: in this data, heavy alcohol consumption is paradoxically "
              "associated with lower risk (selection bias — people who are "
              "already ill often stop drinking). Checking this box may therefore "
              "slightly lower the estimate. This does not mean alcohol protects "
              "the heart — quite the opposite.",
    },
    "eval.bouton": {"fr": "Estimer le risque", "en": "Estimate risk"},
    "eval.invite": {
        "fr": "Complétez le formulaire puis cliquez sur **Estimer le risque**.",
        "en": "Fill in the form then click **Estimate risk**.",
    },
    "eval.resultat": {"fr": "Résultat de l'estimation", "en": "Estimate result"},
    "eval.risque_estime": {"fr": "Risque estimé", "en": "Estimated risk"},
    "eval.niveau": {"fr": "Niveau", "en": "Level"},
    "eval.comparaison": {"fr": "Comparaison", "en": "Comparison"},
    "eval.comparaison_aide": {
        "fr": "Rapport au risque moyen de la population de référence (9,4 %)",
        "en": "Ratio to the reference population's average risk (9.4%)",
    },
    "eval.position": {"fr": "Position", "en": "Position"},
    "eval.position_aide": {
        "fr": "Parmi les personnes de même âge et sexe : part dont le risque "
              "estimé est inférieur au vôtre",
        "en": "Among people of the same age and sex: share whose estimated risk "
              "is lower than yours",
    },
    "eval.phrase_risque": {
        "fr": "Ce profil présente un risque estimé de **:{couleur}[{risque}]**, "
              "soit **{ratio} fois** le risque moyen de la population ({moyenne}).",
        "en": "This profile has an estimated risk of **:{couleur}[{risque}]**, "
              "i.e. **{ratio} times** the population average risk ({moyenne}).",
    },
    "eval.position_texte": {
        "fr": "Votre risque est **{comparatif}** la moyenne des personnes de "
              "même âge et sexe ({moyenne}). Vous vous situez au **{centile}ᵉ "
              "centile** de ce groupe : {centile} % d'entre elles ont un risque "
              "estimé inférieur au vôtre.",
        "en": "Your risk is **{comparatif}** the average of people of the same "
              "age and sex ({moyenne}). You are at the **{centile}th percentile** "
              "of this group: {centile}% of them have a lower estimated risk than "
              "you.",
    },
    "eval.superieur": {"fr": "supérieur à", "en": "above"},
    "eval.inferieur": {"fr": "inférieur à", "en": "below"},
    "eval.comparable": {"fr": "comparable à", "en": "comparable to"},
    "eval.facteurs_titre": {"fr": "Ce qui pèse dans cette estimation",
                            "en": "What drives this estimate"},
    "eval.facteurs_legende": {
        "fr": "Contribution de chaque variable à l'écart par rapport au risque "
              "moyen. En rouge, ce qui augmente le risque ; en bleu, ce qui le "
              "diminue.",
        "en": "Contribution of each variable to the gap from the average risk. "
              "In red, what increases risk; in blue, what lowers it.",
    },
    "eval.augmente": {"fr": "Augmente le risque", "en": "Increases risk"},
    "eval.diminue": {"fr": "Diminue le risque", "en": "Lowers risk"},
    "eval.sim_titre": {"fr": "Simulateur : et si… ?", "en": "Simulator: what if…?"},
    "eval.sim_legende": {
        "fr": "Impact estimé de changements sur lesquels il est possible d'agir. "
              "L'âge et le sexe, non modifiables, ne figurent pas ici.",
        "en": "Estimated impact of changes you can act on. Age and sex, which "
              "cannot be changed, are not shown here.",
    },
    "eval.sim_combine": {
        "fr": "En cumulant l'ensemble de ces changements, le risque estimé "
              "passerait de **{avant}** à **{apres}** — une baisse de **{gain}**.",
        "en": "Combining all these changes, the estimated risk would drop from "
              "**{avant}** to **{apres}** — a decrease of **{gain}**.",
    },
    "eval.sim_negligeable": {"fr": "_effet négligeable_",
                             "en": "_negligible effect_"},
    "eval.conseils_titre": {"fr": "Conseils de prévention",
                            "en": "Prevention tips"},
    "eval.pdf_bouton": {"fr": "Télécharger le bilan (PDF)",
                        "en": "Download report (PDF)"},
    "eval.hist_titre": {
        "fr": "Mes {n} estimation(s) — comparer, sauvegarder, restaurer",
        "en": "My {n} estimate(s) — compare, save, restore",
    },
    "eval.hist_compare": {
        "fr": "Comparez vos profils côte à côte sur la page **Comparateur**.",
        "en": "Compare your profiles side by side on the **Comparator** page.",
    },
    "eval.hist_sauver": {"fr": "**Sauvegarder ou restaurer**",
                         "en": "**Save or restore**"},
    "eval.hist_exporter": {"fr": "Exporter mon historique",
                           "en": "Export my history"},
    "eval.hist_restaurer": {"fr": "Restaurer depuis un fichier",
                            "en": "Restore from a file"},
    "eval.hist_restaure_ok": {"fr": "{n} estimation(s) restaurée(s).",
                              "en": "{n} estimate(s) restored."},
    "eval.hist_invalide": {"fr": "Fichier invalide : format non reconnu.",
                           "en": "Invalid file: unrecognized format."},
    "eval.hist_illisible": {"fr": "Fichier illisible.", "en": "Unreadable file."},
    "eval.hist_effacer": {"fr": "Effacer l'historique", "en": "Clear history"},
    "col.risque_estime": {"fr": "Risque estimé", "en": "Estimated risk"},

    # ---- Niveaux de risque ----
    "niveau.faible": {"fr": "Faible", "en": "Low"},
    "niveau.moyen": {"fr": "Proche de la moyenne", "en": "Near average"},
    "niveau.eleve": {"fr": "Élevé", "en": "High"},
    "niveau.tres_eleve": {"fr": "Très élevé", "en": "Very high"},

    # ---- Données de référence manquantes ----
    "ref.absente": {
        "fr": "Données de référence indisponibles. Exécutez "
              "`python _build_reference.py` dans le dossier de l'application.",
        "en": "Reference data unavailable. Run `python _build_reference.py` in "
              "the application folder.",
    },

    # ---- Tableau de bord (population) ----
    "pop.intro": {
        "fr": "Vue d'ensemble de la population de référence (BRFSS 2015) et des "
              "grands profils identifiés par l'analyse.",
        "en": "Overview of the reference population (BRFSS 2015) and the main "
              "profiles identified by the analysis.",
    },
    "pop.population": {"fr": "Population étudiée", "en": "Study population"},
    "pop.prevalence": {"fr": "Prévalence réelle", "en": "Actual prevalence"},
    "pop.prevalence_aide": {"fr": "Part réellement atteinte dans la population",
                            "en": "Share actually affected in the population"},
    "pop.nb_profils": {"fr": "Profils de population", "en": "Population profiles"},
    "pop.nb_profils_aide": {"fr": "Groupes identifiés par clustering non supervisé",
                            "en": "Groups found by unsupervised clustering"},
    "pop.risque_age": {"fr": "Risque moyen estimé par tranche d'âge",
                       "en": "Average estimated risk by age group"},
    "pop.distribution": {"fr": "Distribution des risques dans la population",
                         "en": "Distribution of risk in the population"},
    "pop.profils_titre": {"fr": "Les quatre profils de population",
                          "en": "The four population profiles"},
    "pop.profils_legende": {
        "fr": "Groupes obtenus par clustering (k-means) sur les seules variables "
              "de santé, sans utiliser la maladie. Leur taux de maladie n'est "
              "mesuré qu'ensuite.",
        "en": "Groups obtained by clustering (k-means) on health variables only, "
              "without using the disease. Their disease rate is measured only "
              "afterwards.",
    },
    "pop.atteints": {"fr": "atteints", "en": "affected"},
    "pop.part_imc": {"fr": "{part} % de la population · IMC moyen {imc}",
                     "en": "{part}% of the population · avg BMI {imc}"},
    "pop.sans_couverture": {"fr": "{pct} % sans couverture santé",
                            "en": "{pct}% without health coverage"},
    "pop.a_retenir": {
        "fr": "**À retenir** : le clustering distingue deux populations âgées que "
              "l'âge seul confondrait — les seniors autonomes et les seniors "
              "fragiles. Ce qui les sépare tient à la mobilité et au cumul de "
              "pathologies, pas à l'âge. Il isole aussi un groupe défini par "
              "l'accès aux soins (les non-assurés).",
        "en": "**Key insight**: the clustering distinguishes two older populations "
              "that age alone would merge — independent seniors and frail "
              "seniors. What separates them is mobility and accumulated "
              "conditions, not age. It also isolates a group defined by access "
              "to care (the uninsured).",
    },
    "pop.calib_titre": {"fr": "Le modèle est-il bien calibré ?",
                        "en": "Is the model well calibrated?"},
    "pop.calib_legende": {
        "fr": "Pour chaque tranche de risque estimé, part réellement atteinte "
              "dans la population de référence. Une bonne calibration aligne les "
              "deux.",
        "en": "For each estimated-risk band, the share actually affected in the "
              "reference population. Good calibration aligns the two.",
    },
    "pop.calib_estime": {"fr": "Risque estimé moyen (%)",
                         "en": "Mean estimated risk (%)"},
    "pop.calib_reels": {"fr": "Atteints réels (%)", "en": "Actually affected (%)"},
    "pop.source": {
        "fr": "Source : BRFSS 2015, CDC — données publiques. Estimations "
              "produites par le modèle calibré du projet.",
        "en": "Source: BRFSS 2015, CDC — public data. Estimates produced by the "
              "project's calibrated model.",
    },
    # Noms des 4 profils (par id).
    "profil.0": {"fr": "Jeunes actifs en bonne santé", "en": "Young, active & healthy"},
    "profil.1": {"fr": "Adultes non assurés", "en": "Uninsured adults"},
    "profil.2": {"fr": "Seniors autonomes", "en": "Independent seniors"},
    "profil.3": {"fr": "Seniors multi-morbides fragiles",
                 "en": "Frail multimorbid seniors"},

    # ---- Comparateur ----
    "comp.intro": {
        "fr": "Comparez côte à côte les profils que vous avez évalués. Réalisez "
              "d'abord plusieurs estimations sur la page « Évaluation du risque ».",
        "en": "Compare side by side the profiles you have assessed. First make "
              "several estimates on the “Risk assessment” page.",
    },
    "comp.besoin_deux": {
        "fr": "Il faut **au moins deux estimations** pour comparer. Rendez-vous "
              "sur la page « Évaluation du risque » et évaluez plusieurs profils — "
              "ils s'ajoutent automatiquement ici.",
        "en": "You need **at least two estimates** to compare. Go to the “Risk "
              "assessment” page and evaluate several profiles — they are added "
              "here automatically.",
    },
    "comp.profil": {"fr": "Profil", "en": "Profile"},
    "comp.a_comparer": {"fr": "Profils à comparer", "en": "Profiles to compare"},
    "comp.selectionner": {"fr": "Sélectionnez au moins deux profils.",
                          "en": "Select at least two profiles."},
    "comp.presentation": {
        "fr": "Cette page met vos profils **face à face** pour comprendre **ce "
              "qui fait la différence de risque**. Vous y trouvez : le risque de "
              "chacun, un constat automatique des facteurs qui expliquent l'écart, "
              "et le détail complet des caractéristiques.",
        "en": "This page puts your profiles **head to head** to understand **what "
              "drives the difference in risk**. You'll find: each one's risk, an "
              "automatic summary of the factors explaining the gap, and the full "
              "detail of characteristics.",
    },
    "comp.risque_titre": {"fr": "Risque estimé", "en": "Estimated risk"},
    "comp.risque_legende": {
        "fr": "Le pourcentage est la probabilité estimée de maladie cardiaque "
              "pour ce profil ; la flèche indique l'écart au risque moyen de la "
              "population (9,4 %).",
        "en": "The percentage is the estimated probability of heart disease for "
              "this profile; the arrow shows the gap from the population average "
              "risk (9.4%).",
    },
    "comp.graphe": {"fr": "Risque estimé (%)", "en": "Estimated risk (%)"},
    "comp.revele_titre": {"fr": "Ce que révèle la comparaison",
                          "en": "What the comparison reveals"},
    "comp.tres_proche": {
        "fr": "Les profils sélectionnés présentent un risque estimé **très "
              "proche**. Leurs caractéristiques se compensent, ou diffèrent peu "
              "sur les facteurs déterminants.",
        "en": "The selected profiles have a **very similar** estimated risk. "
              "Their characteristics offset each other, or differ little on the "
              "key factors.",
    },
    "comp.constat_ratio": {
        "fr": "Le **profil {max}** ({rmax}) présente un risque estimé **{ratio} "
              "fois** supérieur à celui du **profil {min}** ({rmin}).",
        "en": "**Profile {max}** ({rmax}) has an estimated risk **{ratio} times** "
              "higher than **profile {min}** ({rmin}).",
    },
    "comp.constat_facteurs": {
        "fr": "\n\nCet écart s'explique en grande partie par **{liste}**, "
              "présent(s) chez le profil {max} mais pas chez le profil {min}.",
        "en": "\n\nThis gap is largely explained by **{liste}**, present in "
              "profile {max} but not in profile {min}.",
    },
    "comp.et": {"fr": " et ", "en": " and "},
    "comp.diff_diabete": {"fr": "le diabète", "en": "diabetes"},
    "comp.diff_age": {"fr": "un âge plus élevé", "en": "higher age"},
    "comp.diff_bmi": {"fr": "un IMC plus élevé", "en": "higher BMI"},
    "comp.constat_note": {
        "fr": "Ce constat compare le profil le moins exposé au plus exposé de "
              "votre sélection. Le détail complet figure dans le tableau "
              "ci-dessous.",
        "en": "This summary compares the least- and most-exposed profiles in your "
              "selection. Full detail is in the table below.",
    },
    "comp.comprendre": {
        "fr": "Comprendre chaque différence (profil {a} vs profil {b})",
        "en": "Understand each difference (profile {a} vs profile {b})",
    },
    "comp.detail_titre": {"fr": "Profils en détail", "en": "Profiles in detail"},
    "comp.detail_legende": {
        "fr": "Toutes les caractéristiques saisies, côte à côte. Les lignes où "
              "les profils diffèrent sont surlignées pour repérer d'un coup "
              "d'œil ce qui les distingue.",
        "en": "All entered characteristics, side by side. Rows where profiles "
              "differ are highlighted to spot at a glance what sets them apart.",
    },
    "comp.caracteristique": {"fr": "Caractéristique", "en": "Characteristic"},
    "comp.surligne": {"fr": "Les lignes surlignées indiquent une différence entre "
                            "les profils.",
                      "en": "Highlighted rows indicate a difference between the "
                            "profiles."},

    # ---- Effet des facteurs (comparateur) ----
    "effet.age_group": {
        "fr": "Le risque augmente fortement et régulièrement avec l'âge — c'est "
              "le facteur le plus déterminant.",
        "en": "Risk rises steeply and steadily with age — the most decisive "
              "factor.",
    },
    "effet.sex": {
        "fr": "À âge égal, les hommes présentent en moyenne un risque cardiaque "
              "plus élevé que les femmes.",
        "en": "At equal age, men on average have a higher cardiac risk than "
              "women.",
    },
    "effet.gen_hlth": {
        "fr": "La santé perçue résume beaucoup d'information : se sentir en "
              "mauvaise santé va de pair avec un risque nettement plus élevé.",
        "en": "Perceived health summarizes a lot: feeling in poor health goes "
              "with a markedly higher risk.",
    },
    "effet.diabetes": {
        "fr": "Le diabète abîme les vaisseaux et multiplie le risque "
              "cardiovasculaire ; le prédiabète l'élève déjà.",
        "en": "Diabetes damages blood vessels and multiplies cardiovascular "
              "risk; prediabetes already raises it.",
    },
    "effet.bmi": {
        "fr": "Un IMC élevé sollicite le cœur. La relation est en « J » : "
              "l'insuffisance pondérale est aussi un peu plus à risque.",
        "en": "A high BMI strains the heart. The relationship is J-shaped: being "
              "underweight also carries slightly more risk.",
    },
    "effet.high_bp": {
        "fr": "L'hypertension force le cœur à travailler davantage — un des "
              "principaux facteurs de risque.",
        "en": "High blood pressure forces the heart to work harder — a leading "
              "risk factor.",
    },
    "effet.high_chol": {
        "fr": "Un cholestérol élevé favorise le dépôt de graisses dans les "
              "artères (athérosclérose).",
        "en": "High cholesterol promotes fatty deposits in the arteries "
              "(atherosclerosis).",
    },
    "effet.smoker": {
        "fr": "Le tabac endommage les artères et réduit l'oxygène apporté au "
              "cœur ; son arrêt fait baisser le risque rapidement.",
        "en": "Smoking damages the arteries and reduces oxygen to the heart; "
              "quitting lowers risk quickly.",
    },
    "effet.stroke": {
        "fr": "Un antécédent d'AVC traduit une fragilité vasculaire et élève "
              "nettement le risque.",
        "en": "A history of stroke reflects vascular fragility and markedly "
              "raises risk.",
    },
    "effet.diff_walk": {
        "fr": "La difficulté à marcher signale souvent une perte d'autonomie et "
              "un mauvais état de santé général.",
        "en": "Difficulty walking often signals reduced autonomy and poorer "
              "overall health.",
    },
    "effet.phys_activity": {
        "fr": "L'activité physique régulière est protectrice : elle est associée "
              "à un risque plus faible.",
        "en": "Regular physical activity is protective: it is associated with "
              "lower risk.",
    },
    "effet.any_healthcare": {
        "fr": "Disposer d'une couverture santé facilite le dépistage et le suivi "
              "des facteurs de risque.",
        "en": "Having health coverage makes screening and follow-up of risk "
              "factors easier.",
    },

    # ---- Scoring par lot ----
    "lot.intro": {
        "fr": "Importez un fichier CSV contenant une ligne par personne et les "
              "{n} variables attendues. Chaque ligne reçoit une estimation.",
        "en": "Upload a CSV file with one row per person and the {n} expected "
              "variables. Each row receives an estimate.",
    },
    "lot.format": {"fr": "Format attendu du fichier", "en": "Expected file format"},
    "lot.format_texte": {
        "fr": "Le fichier doit contenir les colonnes suivantes, avec les mêmes "
              "codages que l'enquête BRFSS :",
        "en": "The file must contain the following columns, with the same coding "
              "as the BRFSS survey:",
    },
    "lot.gabarit": {"fr": "Télécharger un gabarit vide",
                    "en": "Download an empty template"},
    "lot.fichier": {"fr": "Fichier CSV", "en": "CSV file"},
    "lot.aucun": {"fr": "Aucun fichier chargé.", "en": "No file loaded."},
    "lot.lecture_ko": {"fr": "Lecture impossible : {err}",
                       "en": "Could not read file: {err}"},
    "lot.manquantes": {"fr": "{n} colonne(s) manquante(s) : {liste}",
                       "en": "{n} missing column(s): {liste}"},
    "lot.vide": {"fr": "Le fichier ne contient aucune ligne.",
                 "en": "The file contains no rows."},
    "lot.nuls": {
        "fr": "{n} valeur(s) manquante(s) dans les colonnes attendues. Le modèle "
              "exige un profil complet : corrigez le fichier.",
        "en": "{n} missing value(s) in the expected columns. The model requires a "
              "complete profile: fix the file.",
    },
    "lot.spinner": {"fr": "Estimation sur {n} profils…",
                    "en": "Scoring {n} profiles…"},
    "lot.analyses": {"fr": "{n} profils analysés.", "en": "{n} profiles analyzed."},
    "lot.m_analyses": {"fr": "Profils analysés", "en": "Profiles analyzed"},
    "lot.m_signales": {"fr": "Profils signalés", "en": "Flagged profiles"},
    "lot.m_signales_aide": {"fr": "Risque estimé supérieur au seuil ({seuil})",
                            "en": "Estimated risk above threshold ({seuil})"},
    "lot.m_part": {"fr": "Part signalée", "en": "Flagged share"},
    "lot.m_moyen": {"fr": "Risque moyen", "en": "Average risk"},
    "lot.m_moyen_aide": {"fr": "Référence population : {ref}",
                         "en": "Population reference: {ref}"},
    "lot.distribution": {"fr": "Distribution des risques estimés",
                         "en": "Distribution of estimated risk"},
    "lot.plus_exposes": {"fr": "Profils les plus exposés",
                         "en": "Most-exposed profiles"},
    "lot.col_risque": {"fr": "Risque", "en": "Risk"},
    "lot.col_age": {"fr": "Âge", "en": "Age"},
    "lot.col_sante": {"fr": "Santé perçue", "en": "Perceived health"},
    "lot.col_hta": {"fr": "Hypertension", "en": "High BP"},
    "lot.dl_csv": {"fr": "Télécharger les résultats (CSV)",
                   "en": "Download results (CSV)"},
    "lot.dl_pdf": {"fr": "Télécharger la synthèse (PDF)",
                   "en": "Download summary (PDF)"},
    "lot.voir_tout": {"fr": "Voir les résultats complets",
                      "en": "View full results"},
    "lot.avertissement": {
        "fr": "**Usage pédagogique uniquement.** Ces estimations traduisent des "
              "associations statistiques, non des diagnostics. Elles ne doivent "
              "pas fonder de décision individuelle de santé.",
        "en": "**Educational use only.** These estimates reflect statistical "
              "associations, not diagnoses. They must not be the basis for any "
              "individual health decision.",
    },

    # ---- Équité ----
    "eq.intro": {
        "fr": "Un bon modèle doit rester fiable pour tous les groupes, pas "
              "seulement en moyenne. Cette page compare sa qualité selon le sexe "
              "et l'âge.",
        "en": "A good model must stay reliable for all groups, not just on "
              "average. This page compares its quality by sex and age.",
    },
    "eq.auc_global": {"fr": "AUC global", "en": "Overall AUC"},
    "eq.auc_global_aide": {"fr": "Sur l'échantillon de référence",
                           "en": "On the reference sample"},
    "eq.calib_global": {"fr": "Écart de calibration global",
                        "en": "Overall calibration gap"},
    "eq.calib_global_aide": {
        "fr": "Écart entre risque moyen estimé et prévalence réelle",
        "en": "Gap between mean estimated risk and actual prevalence",
    },
    "eq.taille": {"fr": "Taille de l'échantillon", "en": "Sample size"},
    "eq.calcul_note": {
        "fr": "Calculs réalisés sur un échantillon de référence de {n} répondants "
              "(avec maladie réelle connue).",
        "en": "Computed on a reference sample of {n} respondents (with known "
              "actual disease).",
    },
    "eq.selon_sexe": {"fr": "Selon le sexe", "en": "By sex"},
    "eq.selon_age": {"fr": "Selon l'âge", "en": "By age"},
    "eq.groupe": {"fr": "Groupe", "en": "Group"},
    "eq.effectif": {"fr": "Effectif", "en": "Count"},
    "eq.prevalence": {"fr": "Prévalence réelle (%)", "en": "Actual prevalence (%)"},
    "eq.estime": {"fr": "Risque estimé moyen (%)", "en": "Mean estimated risk (%)"},
    "eq.age_18_39": {"fr": "18-39 ans", "en": "18-39 yrs"},
    "eq.age_40_54": {"fr": "40-54 ans", "en": "40-54 yrs"},
    "eq.age_55_69": {"fr": "55-69 ans", "en": "55-69 yrs"},
    "eq.age_70": {"fr": "70 ans et plus", "en": "70 yrs and over"},
    "eq.interpretation": {"fr": "Interprétation", "en": "Interpretation"},
    "eq.pas_biais": {
        "fr": "**Pas de biais entre femmes et hommes** : l'AUC est quasi "
              "identique (écart de {ecart}), et le risque estimé colle à la "
              "prévalence réelle dans chaque groupe. Le modèle traite les deux "
              "sexes de façon équilibrée.",
        "en": "**No bias between women and men**: the AUC is almost identical "
              "(gap of {ecart}), and estimated risk matches actual prevalence in "
              "each group. The model treats both sexes evenly.",
    },
    "eq.classement_calibration": {
        "fr": "**Le point important — classement vs calibration.** Le modèle "
              "reste bien **calibré partout** : dans chaque groupe, le risque "
              "estimé moyen égale presque la prévalence réelle (par ex. 19,3 % "
              "réel contre 19,7 % estimé chez les 70 ans et plus). En revanche, sa "
              "capacité à **classer** les individus (AUC) faiblit chez les plus "
              "âgés (~0,75 contre ~0,86 ailleurs). C'est attendu : passé 70 ans, "
              "presque tout le monde présente un risque élevé, ce qui rend plus "
              "difficile de distinguer qui sera atteint. Ce n'est pas un biais "
              "injuste, mais une limite honnête à connaître.",
        "en": "**The key point — ranking vs calibration.** The model stays well "
              "**calibrated everywhere**: in each group, mean estimated risk "
              "nearly equals actual prevalence (e.g. 19.3% actual vs 19.7% "
              "estimated among those 70+). However, its ability to **rank** "
              "individuals (AUC) weakens for the oldest (~0.75 vs ~0.86 "
              "elsewhere). This is expected: past 70, almost everyone is at high "
              "risk, making it harder to tell who will be affected. This is not "
              "an unfair bias, but an honest limitation to be aware of.",
    },
    "eq.comment_lire": {"fr": "Comment lire ces tableaux",
                        "en": "How to read these tables"},
    "eq.comment_lire_texte": {
        "fr": "- **AUC** proche entre les groupes → le modèle ordonne le risque "
              "aussi bien pour chacun.\n- **Risque estimé moyen ≈ prévalence "
              "réelle** → le modèle est bien calibré pour ce groupe (il n'exagère "
              "ni ne minimise).\n- Un écart systématique sur un groupe signalerait "
              "un **biais** à corriger.",
        "en": "- **AUC** close across groups → the model ranks risk equally well "
              "for each.\n- **Mean estimated risk ≈ actual prevalence** → the "
              "model is well calibrated for that group (neither over- nor "
              "under-stating).\n- A systematic gap for one group would signal a "
              "**bias** to fix.",
    },
    "eq.pourquoi": {
        "fr": "**Pourquoi cette page ?** Vérifier l'équité d'un modèle est une "
              "exigence d'IA responsable, surtout en santé : un outil qui se "
              "tromperait davantage pour un sexe ou une tranche d'âge pourrait "
              "aggraver des inégalités. La transparence sur ces mesures fait "
              "partie d'une démarche sérieuse.",
        "en": "**Why this page?** Checking a model's fairness is a responsible-AI "
              "requirement, especially in health: a tool that erred more for one "
              "sex or age band could worsen inequalities. Being transparent about "
              "these measures is part of a serious approach.",
    },
    "eq.limite": {
        "fr": "Limite : ces mesures portent sur la population BRFSS 2015 "
              "(États-Unis). L'absence de disparité ici ne garantit pas l'équité "
              "dans un autre contexte.",
        "en": "Limitation: these measures apply to the BRFSS 2015 population "
              "(USA). The absence of disparity here does not guarantee fairness "
              "in another context.",
    },

    # ---- Méthodologie ----
    "met.intro": {
        "fr": "Comment cette estimation est produite, et ce qu'elle ne dit pas.",
        "en": "How this estimate is produced, and what it does not say.",
    },
    "met.modele_titre": {"fr": "Le modèle", "en": "The model"},
    "met.algo": {"fr": "Algorithme", "en": "Algorithm"},
    "met.roc_aide": {"fr": "Capacité à ordonner les risques (0,5 = hasard, 1 = "
                           "parfait)",
                     "en": "Ability to rank risks (0.5 = chance, 1 = perfect)"},
    "met.pr_aide": {"fr": "Référence du hasard : {ref}",
                    "en": "Chance baseline: {ref}"},
    "met.rappel": {"fr": "Rappel", "en": "Recall"},
    "met.rappel_aide": {"fr": "Part des personnes atteintes effectivement "
                              "détectées",
                        "en": "Share of affected people actually detected"},
    "met.precision": {"fr": "Précision", "en": "Precision"},
    "met.precision_aide": {"fr": "Part de personnes réellement atteintes parmi "
                                 "celles signalées",
                           "en": "Share of truly affected among those flagged"},
    "met.modele_txt": {
        "fr": "Le modèle a été sélectionné parmi **six familles d'algorithmes** "
              "(régression logistique, k plus proches voisins, arbre de décision, "
              "forêt aléatoire, XGBoost, SVM linéaire), chacune optimisée par "
              "recherche sur grille en validation croisée. Il a été entraîné sur "
              "**{n_train} profils** et évalué une seule fois sur **{n_test} "
              "profils** jamais utilisés pendant la sélection.",
        "en": "The model was selected among **six algorithm families** (logistic "
              "regression, k-nearest neighbors, decision tree, random forest, "
              "XGBoost, linear SVM), each optimized by grid search with "
              "cross-validation. It was trained on **{n_train} profiles** and "
              "evaluated once on **{n_test} profiles** never used during "
              "selection.",
    },
    "met.seuil_titre": {"fr": "Le seuil de décision", "en": "The decision threshold"},
    "met.seuil_txt": {
        "fr": "Le modèle produit une **probabilité continue**. Pour signaler un "
              "profil, il faut un seuil — et celui par défaut (50 %) n'a aucune "
              "pertinence lorsque seulement {prev} de la population est concernée.\n\n"
              "Le seuil retenu est **{seuil}**, choisi pour atteindre un rappel "
              "d'environ **{rappel}**. Ce choix assume un arbitrage : en santé, ne "
              "pas repérer une personne à risque coûte plus cher que recommander "
              "une vérification inutile. La contrepartie est une précision de "
              "**{precision}** : parmi les profils signalés, une minorité "
              "seulement sera effectivement concernée.\n\nCette cible de 75 % est "
              "un compromis assumé : viser 85 % ne récupérerait qu'environ 470 "
              "cas de plus, mais générerait près de 4 000 fausses alertes "
              "supplémentaires — au-delà, le coût marginal par cas devient "
              "difficile à justifier.",
        "en": "The model produces a **continuous probability**. To flag a "
              "profile you need a threshold — and the default (50%) is "
              "irrelevant when only {prev} of the population is concerned.\n\n"
              "The chosen threshold is **{seuil}**, set to reach a recall of about "
              "**{rappel}**. This choice accepts a trade-off: in health, missing "
              "an at-risk person costs more than recommending an unnecessary "
              "check. The counterpart is a precision of **{precision}**: among "
              "flagged profiles, only a minority will actually be concerned.\n\n"
              "This 75% target is a chosen trade-off: aiming for 85% would recover "
              "only about 470 more cases but generate nearly 4,000 additional "
              "false alerts — beyond it, the marginal cost per case becomes hard "
              "to justify.",
    },
    "met.seuil_info": {
        "fr": "Choisir le modèle et choisir le seuil sont **deux décisions "
              "distinctes**. Le modèle a été sélectionné sur sa capacité à "
              "ordonner les risques (indépendamment de tout seuil) ; le seuil a "
              "été fixé ensuite, selon le coût relatif des erreurs.",
        "en": "Choosing the model and choosing the threshold are **two distinct "
              "decisions**. The model was selected on its ability to rank risks "
              "(independently of any threshold); the threshold was set afterwards, "
              "based on the relative cost of errors.",
    },
    "met.donnees_titre": {"fr": "Les données", "en": "The data"},
    "met.donnees_txt": {
        "fr": "**Source** : *Behavioral Risk Factor Surveillance System* (BRFSS "
              "2015), enquête téléphonique annuelle des *Centers for Disease "
              "Control and Prevention* (CDC) aux États-Unis. 253 680 répondants, "
              "21 variables déclaratives.\n\nLe jeu de données est **public**, et "
              "versionné avec le projet pour garantir la reproductibilité complète "
              "de la chaîne d'analyse.",
        "en": "**Source**: *Behavioral Risk Factor Surveillance System* (BRFSS "
              "2015), the annual telephone survey of the *Centers for Disease "
              "Control and Prevention* (CDC) in the USA. 253,680 respondents, 21 "
              "self-reported variables.\n\nThe dataset is **public** and versioned "
              "with the project to ensure full reproducibility of the analysis "
              "pipeline.",
    },
    "met.limites_titre": {"fr": "Limites — à lire avant toute interprétation",
                          "en": "Limitations — read before any interpretation"},
    "met.limites_err": {
        "fr": "**Ceci n'est pas un outil de diagnostic.** L'estimation produite "
              "est une association statistique observée dans une population, "
              "jamais un avis médical individuel.",
        "en": "**This is not a diagnostic tool.** The estimate is a statistical "
              "association observed in a population, never individual medical "
              "advice.",
    },
    "met.lim1_titre": {"fr": "Association, et non causalité ni prédiction",
                       "en": "Association, not causation or prediction"},
    "met.lim1_txt": {
        "fr": "Les variables explicatives ont été déclarées **au même moment** "
              "que la maladie, lors d'un unique entretien. Le modèle ne peut donc "
              "établir ni un lien de cause à effet, ni une prédiction dans le "
              "temps : il décrit un profil, il n'annonce pas un événement futur.",
        "en": "The explanatory variables were reported **at the same time** as "
              "the disease, in a single interview. The model can therefore "
              "establish neither cause and effect nor a prediction over time: it "
              "describes a profile, it does not foretell a future event.",
    },
    "met.lim2_titre": {"fr": "Données auto-déclarées", "en": "Self-reported data"},
    "met.lim2_txt": {
        "fr": "Tout repose sur les déclarations des répondants, avec les biais "
              "que cela suppose : mémoire imparfaite, désirabilité sociale, "
              "pathologies non diagnostiquées donc non déclarées.",
        "en": "Everything relies on respondents' statements, with the biases that "
              "implies: imperfect memory, social desirability, undiagnosed and "
              "therefore unreported conditions.",
    },
    "met.lim3_titre": {"fr": "Une part du risque reste inexplicable",
                       "en": "Part of the risk remains unexplained"},
    "met.lim3_txt": {
        "fr": "Vingt et une variables ne suffisent pas à décrire un état de "
              "santé. Génétique, antécédents familiaux, environnement et qualité "
              "du suivi médical n'y figurent pas. Des personnes au profil déclaré "
              "identique présentent parfois des états de santé opposés.",
        "en": "Twenty-one variables are not enough to describe a health status. "
              "Genetics, family history, environment and quality of medical "
              "follow-up are absent. People with identical reported profiles "
              "sometimes have opposite health outcomes.",
    },
    "met.lim4_titre": {"fr": "Population américaine de 2015",
                       "en": "2015 US population"},
    "met.lim4_txt": {
        "fr": "Le modèle reflète une population et une époque précises. Sa "
              "transposition à un autre contexte demanderait une revalidation.",
        "en": "The model reflects a specific population and era. Applying it to "
              "another context would require revalidation.",
    },
    "met.footer": {
        "fr": "Projet BRFSS Heart Analytics — Ahmed Ben Arfa · Code et "
              "documentation : github.com/AhmedBenArfa/BRFSS-Heart-Analytics",
        "en": "BRFSS Heart Analytics project — Ahmed Ben Arfa · Code and "
              "documentation: github.com/AhmedBenArfa/BRFSS-Heart-Analytics",
    },

    # ---- Assistant ----
    "assist.intro": {
        "fr": "Posez une question sur les variables (cholestérol, IMC…), les "
              "valeurs à saisir, ou le fonctionnement de l'outil. Réponses issues "
              "d'une base documentaire vérifiée.",
        "en": "Ask a question about the variables (cholesterol, BMI…), the values "
              "to enter, or how the tool works. Answers come from a verified "
              "knowledge base.",
    },
    "assist.accueil": {
        "fr": "Bonjour 👋 Je peux expliquer les variables du formulaire, ce que "
              "signifient les résultats, et comment utiliser l'application. "
              "Choisissez une suggestion ci-dessous ou posez votre question.",
        "en": "Hello 👋 I can explain the form's variables, what the results mean, "
              "and how to use the app. Pick a suggestion below or ask your "
              "question.",
    },
    "assist.suggestions": {"fr": "Questions suggérées :", "en": "Suggested questions:"},
    "assist.placeholder": {"fr": "Posez votre question…", "en": "Ask your question…"},
    "assist.nouvelle": {"fr": "Nouvelle conversation", "en": "New conversation"},
    "assist.disclaimer": {
        "fr": "Cet assistant fournit des informations générales et éducatives. Il "
              "ne remplace pas l'avis d'un professionnel de santé.",
        "en": "This assistant provides general, educational information. It does "
              "not replace the advice of a health professional.",
    },
    "assist.fallback": {
        "fr": "Je n'ai pas de réponse précise à cette question. Voici quelques "
              "sujets que je maîtrise — cliquez ou reformulez avec un mot-clé "
              "(cholestérol, tabac, IMC, simulateur, risque…).",
        "en": "I don't have a precise answer to that. Here are some topics I know "
              "— click one or rephrase with a keyword (cholesterol, smoking, BMI, "
              "simulator, risk…).",
    },
}
