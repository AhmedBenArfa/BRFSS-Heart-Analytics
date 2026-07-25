"""Base de connaissances bilingue de l'assistant (fr / en).

Assistant **à base de règles**, sans modèle de langage : réponses curatées,
exactes et déterministes. Chaque entrée porte question, mots-clés et réponse dans
les deux langues. `repondre()` associe une saisie libre à la meilleure entrée
dans la langue active.
"""

from __future__ import annotations

import re
import unicodedata

from utils import i18n


def _q(fr, en):
    return {"fr": fr, "en": en}


FAQ: list[dict] = [
    # ===================== Variables de santé =====================
    {
        "id": "cholesterol", "categorie": "Variables",
        "question": _q("C'est quoi le cholestérol élevé ?",
                       "What is high cholesterol?"),
        "cles": {"fr": ["cholesterol", "cholestérol", "lipides", "gras"],
                 "en": ["cholesterol", "lipids", "fat"]},
        "reponse": _q(
            "Le **cholestérol** est une graisse présente dans le sang. En excès, "
            "il se dépose sur les parois des artères et les rétrécit "
            "(athérosclérose), ce qui gêne la circulation vers le cœur.\n\n"
            "Cochez **« Cholestérol élevé »** si un médecin vous a dit que votre "
            "cholestérol était trop haut. C'est l'un des facteurs de risque "
            "cardiovasculaire les plus importants.",
            "**Cholesterol** is a fat found in the blood. In excess, it builds up "
            "on artery walls and narrows them (atherosclerosis), impeding blood "
            "flow to the heart.\n\nCheck **“High cholesterol”** if a doctor told "
            "you your cholesterol was too high. It is one of the most important "
            "cardiovascular risk factors."),
        "liees": ["hypertension", "reduire_risque"],
    },
    {
        "id": "hypertension", "categorie": "Variables",
        "question": _q("Qu'est-ce que l'hypertension ?",
                       "What is high blood pressure?"),
        "cles": {"fr": ["hypertension", "tension", "pression", "arterielle"],
                 "en": ["hypertension", "blood pressure", "pressure"]},
        "reponse": _q(
            "L'**hypertension artérielle** est une pression du sang trop élevée "
            "dans les artères, de façon durable. Le cœur doit fournir plus "
            "d'effort, ce qui augmente le risque d'infarctus et d'AVC.\n\nCochez "
            "**« Hypertension »** si un professionnel de santé l'a diagnostiquée. "
            "C'est, avec l'âge, l'un des facteurs les plus déterminants.",
            "**High blood pressure** is blood pressure that stays too high in the "
            "arteries. The heart must work harder, raising the risk of heart "
            "attack and stroke.\n\nCheck **“High blood pressure”** if a health "
            "professional diagnosed it. Alongside age, it is one of the most "
            "decisive factors."),
        "liees": ["cholesterol", "reduire_risque"],
    },
    {
        "id": "imc", "categorie": "Variables",
        "question": _q("C'est quoi l'IMC et comment le calculer ?",
                       "What is BMI and how is it calculated?"),
        "cles": {"fr": ["imc", "masse", "corporelle", "poids"],
                 "en": ["bmi", "body mass", "weight"]},
        "reponse": _q(
            "L'**indice de masse corporelle (IMC)** rapporte le poids à la "
            "taille :\n\n**IMC = poids (kg) ÷ taille (m)²**\n\nExemple : 70 kg "
            "pour 1,75 m → ≈ **22,9**. Repères OMS : < 18,5 insuffisance · 18,5-25 "
            "normal · 25-30 surpoids · ≥ 30 obésité.\n\nFait notable : le risque "
            "cardiaque suit une « courbe en J » — les personnes très maigres sont "
            "aussi un peu plus exposées.",
            "**Body mass index (BMI)** relates weight to height:\n\n**BMI = weight "
            "(kg) ÷ height (m)²**\n\nExample: 70 kg at 1.75 m → ≈ **22.9**. WHO "
            "ranges: < 18.5 underweight · 18.5-25 normal · 25-30 overweight · ≥ 30 "
            "obese.\n\nNotable: cardiac risk is J-shaped — very thin people are "
            "also slightly more exposed."),
        "liees": ["reduire_risque"],
    },
    {
        "id": "diabete", "categorie": "Variables",
        "question": _q("Pourquoi le diabète compte-t-il ?",
                       "Why does diabetes matter?"),
        "cles": {"fr": ["diabete", "diabète", "glycemie", "sucre"],
                 "en": ["diabetes", "glucose", "sugar", "blood sugar"]},
        "reponse": _q(
            "Le **diabète** est un excès de sucre dans le sang qui, à la longue, "
            "abîme les vaisseaux et multiplie le risque cardiovasculaire.\n\nTrois "
            "choix : **Non**, **Prédiabète** (glycémie élevée, avant le seuil), "
            "**Diabète** (diagnostiqué).",
            "**Diabetes** is excess blood sugar that, over time, damages vessels "
            "and multiplies cardiovascular risk.\n\nThree options: **No**, "
            "**Prediabetes** (high blood sugar, below the threshold), **Diabetes** "
            "(diagnosed)."),
        "liees": ["reduire_risque", "hypertension"],
    },
    {
        "id": "tabac", "categorie": "Variables",
        "question": _q("Quels sont les risques du tabagisme ?",
                       "What are the risks of smoking?"),
        "cles": {"fr": ["tabac", "tabagisme", "fumer", "fumeur", "cigarette"],
                 "en": ["tobacco", "smoking", "smoke", "smoker", "cigarette"]},
        "reponse": _q(
            "Le **tabac** endommage les artères, favorise les caillots et réduit "
            "l'oxygène apporté au cœur. C'est l'un des principaux facteurs "
            "évitables.\n\n**Bonne nouvelle** : l'arrêt fait baisser le risque dès "
            "les premières semaines. Testez son effet dans le **simulateur « et "
            "si… »**.",
            "**Smoking** damages arteries, promotes clots and reduces oxygen to "
            "the heart. It is one of the main avoidable factors.\n\n**Good news**: "
            "quitting lowers risk within weeks. Test its effect in the **“what "
            "if…” simulator**."),
        "liees": ["simulateur", "reduire_risque"],
    },
    {
        "id": "sante_percue", "categorie": "Variables",
        "question": _q("Que signifie « santé perçue » ?",
                       "What does “perceived health” mean?"),
        "cles": {"fr": ["sante", "santé", "percue", "generale", "etat"],
                 "en": ["perceived", "general health", "health status"]},
        "reponse": _q(
            "La **santé perçue** est votre propre appréciation de votre état "
            "général, d'**Excellente** à **Mauvaise**. Bien que subjective, c'est "
            "une variable puissante : les personnes se déclarant en mauvaise santé "
            "sont environ dix fois plus touchées.",
            "**Perceived health** is your own assessment of your general "
            "condition, from **Excellent** to **Poor**. Though subjective, it is a "
            "powerful variable: people reporting poor health are about ten times "
            "more affected."),
        "liees": ["score"],
    },
    {
        "id": "acces_soins", "categorie": "Variables",
        "question": _q("Couverture santé et renoncement aux soins ?",
                       "Health coverage and forgoing care?"),
        "cles": {"fr": ["couverture", "assurance", "soins", "medecin",
                        "renoncement", "acces"],
                 "en": ["coverage", "insurance", "care", "doctor", "access"]},
        "reponse": _q(
            "Deux cases décrivent votre accès aux soins : **couverture santé** "
            "(assurance) et **renoncement aux soins** (avoir renoncé à un médecin "
            "pour raison financière). L'analyse a même identifié un groupe défini "
            "par l'absence de couverture santé.",
            "Two boxes describe your access to care: **health coverage** "
            "(insurance) and **forgoing care** (having skipped a doctor for "
            "financial reasons). The analysis even identified a group defined by "
            "the lack of health coverage."),
        "liees": ["profils", "tableau_bord"],
    },
    # ===================== Fonctionnalités =====================
    {
        "id": "simulateur", "categorie": "Fonctionnalités",
        "question": _q("Comment utiliser le simulateur « et si… » ?",
                       "How do I use the “what if…” simulator?"),
        "cles": {"fr": ["simulateur", "et si", "scenario", "changement"],
                 "en": ["simulator", "what if", "scenario", "change"]},
        "reponse": _q(
            "Le **simulateur** montre l'effet de changements sur lesquels vous "
            "pouvez agir. Remplissez le formulaire (en cochant vos facteurs), "
            "cliquez sur **Estimer le risque**, puis faites défiler jusqu'à "
            "« Simulateur ». Pour chaque facteur modifiable, il affiche votre "
            "risque **s'il était corrigé**. L'âge et le sexe n'y figurent pas.",
            "The **simulator** shows the effect of changes you can act on. Fill in "
            "the form (checking your factors), click **Estimate risk**, then "
            "scroll to “Simulator”. For each modifiable factor it shows your risk "
            "**if it were corrected**. Age and sex are not included."),
        "liees": ["reduire_risque", "score"],
    },
    {
        "id": "score", "categorie": "Fonctionnalités",
        "question": _q("Que signifie le pourcentage de risque ?",
                       "What does the risk percentage mean?"),
        "cles": {"fr": ["score", "pourcentage", "probabilite", "resultat",
                        "signifie"],
                 "en": ["score", "percentage", "probability", "result", "mean"]},
        "reponse": _q(
            "Le **risque estimé** est la probabilité, pour un profil comme le "
            "vôtre, de présenter une maladie cardiaque — d'après 253 680 "
            "répondants. **12 %** signifie qu'environ 12 personnes sur 100 au même "
            "profil sont concernées. La moyenne est de **9,4 %**.\n\n⚠️ C'est une "
            "**association statistique**, pas un diagnostic.",
            "The **estimated risk** is the probability, for a profile like yours, "
            "of having heart disease — based on 253,680 respondents. **12%** means "
            "about 12 of 100 people with the same profile are concerned. The "
            "average is **9.4%**.\n\n⚠️ It is a **statistical association**, not a "
            "diagnosis."),
        "liees": ["niveau", "positionnement", "diagnostic"],
    },
    {
        "id": "niveau", "categorie": "Fonctionnalités",
        "question": _q("Comment sont définis les niveaux de risque ?",
                       "How are the risk levels defined?"),
        "cles": {"fr": ["niveau", "faible", "eleve", "élevé", "moyen"],
                 "en": ["level", "low", "high", "average"]},
        "reponse": _q(
            "Le **niveau** situe le risque par rapport à la moyenne (9,4 %) : "
            "**Faible** (< moitié), **Proche de la moyenne**, **Élevé** (~1,5 à 3×) "
            "et **Très élevé** (> 3×). C'est une lecture plus parlante que le "
            "pourcentage seul.",
            "The **level** places risk relative to the average (9.4%): **Low** "
            "(< half), **Near average**, **High** (~1.5 to 3×) and **Very high** "
            "(> 3×). It is more meaningful than the percentage alone."),
        "liees": ["score", "positionnement"],
    },
    {
        "id": "positionnement", "categorie": "Fonctionnalités",
        "question": _q("Qu'est-ce que le positionnement / le centile ?",
                       "What is the positioning / percentile?"),
        "cles": {"fr": ["positionnement", "centile", "percentile", "pairs",
                        "position"],
                 "en": ["positioning", "percentile", "peers", "position"]},
        "reponse": _q(
            "Le **positionnement** vous compare aux personnes de **même âge et "
            "sexe**. Le **centile** indique la part d'entre elles dont le risque "
            "est inférieur au vôtre. Au 80ᵉ centile, votre risque dépasse celui de "
            "80 % de ce groupe — utile car le risque augmente naturellement avec "
            "l'âge.",
            "**Positioning** compares you to people of the **same age and sex**. "
            "The **percentile** shows the share of them whose risk is lower than "
            "yours. At the 80th percentile, your risk exceeds that of 80% of the "
            "group — useful since risk naturally rises with age."),
        "liees": ["score", "tableau_bord"],
    },
    {
        "id": "scoring_lot", "categorie": "Fonctionnalités",
        "question": _q("À quoi sert le scoring par lot ?",
                       "What is batch scoring for?"),
        "cles": {"fr": ["lot", "csv", "fichier", "masse", "plusieurs"],
                 "en": ["batch", "csv", "file", "bulk", "several"]},
        "reponse": _q(
            "La page **Scoring par lot** estime le risque pour **plusieurs "
            "personnes à la fois** : importez un CSV (une ligne par personne), et "
            "obtenez la distribution, les profils les plus exposés, et un export "
            "**CSV** ou **PDF**. Un gabarit vide est téléchargeable.",
            "The **Batch scoring** page estimates risk for **several people at "
            "once**: upload a CSV (one row per person) and get the distribution, "
            "the most-exposed profiles, and a **CSV** or **PDF** export. An empty "
            "template is downloadable."),
        "liees": ["score", "pdf"],
    },
    {
        "id": "pdf", "categorie": "Fonctionnalités",
        "question": _q("Comment obtenir un bilan PDF ?",
                       "How do I get a PDF report?"),
        "cles": {"fr": ["pdf", "telecharger", "bilan", "rapport", "document"],
                 "en": ["pdf", "download", "report", "document"]},
        "reponse": _q(
            "Après une estimation, un bouton **« Télécharger le bilan (PDF) »** "
            "apparaît en bas de la page d'évaluation : profil, risque, facteurs, "
            "conseils, avertissement. La page **Scoring par lot** propose une "
            "**synthèse PDF** de l'ensemble.",
            "After an estimate, a **“Download report (PDF)”** button appears at "
            "the bottom of the assessment page: profile, risk, factors, tips, "
            "disclaimer. The **Batch scoring** page offers a **PDF summary** of "
            "the whole set."),
        "liees": ["score", "scoring_lot"],
    },
    {
        "id": "tableau_bord", "categorie": "Fonctionnalités",
        "question": _q("Que montre le tableau de bord ?",
                       "What does the dashboard show?"),
        "cles": {"fr": ["tableau", "bord", "dashboard", "population", "tendance"],
                 "en": ["dashboard", "population", "trend", "overview"]},
        "reponse": _q(
            "Le **Tableau de bord** présente la population de référence : risque "
            "moyen par âge, distribution des risques, et les **quatre profils** "
            "identifiés par l'analyse. Il inclut un graphique de calibration.",
            "The **Dashboard** presents the reference population: average risk by "
            "age, risk distribution, and the **four profiles** identified by the "
            "analysis. It includes a calibration chart."),
        "liees": ["profils", "positionnement"],
    },
    # ===================== Général =====================
    {
        "id": "diagnostic", "categorie": "Général",
        "question": _q("Est-ce un diagnostic médical ?",
                       "Is this a medical diagnosis?"),
        "cles": {"fr": ["diagnostic", "medical", "medecin", "confiance", "malade"],
                 "en": ["diagnosis", "medical", "doctor", "trust", "sick"]},
        "reponse": _q(
            "**Non, absolument pas.** Cet outil fournit une **estimation "
            "statistique à visée pédagogique**. Il ne pose aucun diagnostic, ne "
            "prédit pas ce qui vous arrivera, et **ne remplace jamais l'avis d'un "
            "professionnel de santé**.",
            "**No, absolutely not.** This tool provides a **statistical estimate "
            "for educational purposes**. It makes no diagnosis, does not predict "
            "what will happen to you, and **never replaces the advice of a health "
            "professional**."),
        "liees": ["score", "donnees"],
    },
    {
        "id": "donnees", "categorie": "Général",
        "question": _q("D'où viennent les données ?",
                       "Where does the data come from?"),
        "cles": {"fr": ["donnees", "données", "source", "brfss", "cdc", "origine"],
                 "en": ["data", "source", "brfss", "cdc", "origin"]},
        "reponse": _q(
            "Les données proviennent du **BRFSS 2015**, une grande enquête de "
            "santé des **CDC** aux États-Unis : **253 680 répondants**, 21 "
            "variables déclaratives. Ce sont des **données publiques**. La "
            "population est américaine et l'enquête date de 2015.",
            "The data comes from **BRFSS 2015**, a large **CDC** health survey in "
            "the USA: **253,680 respondents**, 21 self-reported variables. It is "
            "**public data**. The population is American and the survey is from "
            "2015."),
        "liees": ["diagnostic", "fiabilite"],
    },
    {
        "id": "fiabilite", "categorie": "Général",
        "question": _q("Le modèle est-il fiable ?", "Is the model reliable?"),
        "cles": {"fr": ["fiabilite", "fiable", "performance", "precision",
                        "qualite"],
                 "en": ["reliable", "reliability", "performance", "accuracy",
                        "quality"]},
        "reponse": _q(
            "Le modèle atteint un **ROC-AUC d'environ 0,85** et ses probabilités "
            "sont **calibrées** (un « 10 % » correspond bien à une fréquence "
            "réelle de 10 %). Mais 21 variables ne suffisent pas à tout expliquer "
            "(génétique, antécédents… absents) : c'est une **tendance**, pas une "
            "certitude.",
            "The model reaches a **ROC-AUC of about 0.85** and its probabilities "
            "are **calibrated** (a “10%” matches an actual 10% frequency). But 21 "
            "variables cannot explain everything (genetics, family history… are "
            "absent): it is a **trend**, not a certainty."),
        "liees": ["diagnostic", "score"],
    },
    {
        "id": "reduire_risque", "categorie": "Général",
        "question": _q("Comment réduire mon risque ?", "How can I reduce my risk?"),
        "cles": {"fr": ["reduire", "réduire", "baisser", "diminuer", "prevention",
                        "conseils"],
                 "en": ["reduce", "lower", "decrease", "prevention", "tips",
                        "advice"]},
        "reponse": _q(
            "Plusieurs leviers **modifiables** sont associés à un risque plus "
            "faible : arrêter de fumer, bouger régulièrement, maintenir un poids "
            "sain, contrôler tension, cholestérol et glycémie, manger fruits et "
            "légumes. Le **simulateur « et si… »** chiffre l'effet de chacun sur "
            "**votre** profil.",
            "Several **modifiable** levers are linked to lower risk: quit smoking, "
            "move regularly, keep a healthy weight, control blood pressure, "
            "cholesterol and blood sugar, eat fruit and vegetables. The **“what "
            "if…” simulator** quantifies each one's effect on **your** profile."),
        "liees": ["simulateur", "diagnostic"],
    },
    {
        "id": "profils", "categorie": "Général",
        "question": _q("Quels sont les quatre profils de population ?",
                       "What are the four population profiles?"),
        "cles": {"fr": ["profils", "profil", "groupes", "clustering", "types"],
                 "en": ["profiles", "groups", "clustering", "types"]},
        "reponse": _q(
            "Une analyse non supervisée a dégagé **quatre profils**, du moins au "
            "plus exposé : **Jeunes actifs** (~2 %), **Adultes non assurés** "
            "(~7 %), **Seniors autonomes** (~13 %), **Seniors multi-morbides "
            "fragiles** (~24 %). Détails sur le **Tableau de bord**.",
            "An unsupervised analysis found **four profiles**, from least to most "
            "exposed: **Young active** (~2%), **Uninsured adults** (~7%), "
            "**Independent seniors** (~13%), **Frail multimorbid seniors** (~24%). "
            "Details on the **Dashboard**."),
        "liees": ["tableau_bord", "acces_soins"],
    },
]

# Questions mises en avant au démarrage.
SUGGESTIONS_INITIALES = [
    "cholesterol", "tabac", "simulateur", "score", "diagnostic", "reduire_risque",
]

_PAR_ID = {e["id"]: e for e in FAQ}


def _normaliser(texte: str) -> str:
    texte = unicodedata.normalize("NFD", texte.lower())
    texte = "".join(c for c in texte if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]", " ", texte)


def entree(identifiant: str) -> dict | None:
    e = _PAR_ID.get(identifiant)
    if e is None:
        return None
    lang = i18n.langue()
    return {
        "id": e["id"],
        "question": e["question"][lang],
        "reponse": e["reponse"][lang],
        "liees": e.get("liees", []),
    }


def repondre(question: str) -> dict:
    """Associe une saisie libre à la meilleure entrée, dans la langue active."""
    lang = i18n.langue()
    texte = _normaliser(question)
    mots = set(texte.split())

    meilleur, meilleur_score = None, 0
    for e in FAQ:
        score = 0
        for cle in {_normaliser(c) for c in e["cles"][lang]}:
            if " " in cle:
                if cle in texte:
                    score += 3
            elif cle in mots:
                score += 2
            elif len(cle) >= 5 and cle in texte:
                score += 1
        if score > meilleur_score:
            meilleur, meilleur_score = e, score

    if meilleur is None or meilleur_score < 2:
        return {
            "trouve": False,
            "reponse": i18n.t("assist.fallback"),
            "liees": SUGGESTIONS_INITIALES[:4],
        }

    return {
        "trouve": True,
        "reponse": meilleur["reponse"][lang],
        "question": meilleur["question"][lang],
        "liees": meilleur.get("liees", []),
    }
