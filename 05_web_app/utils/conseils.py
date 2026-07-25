"""Moteur de conseils de santé, bilingue (fr / en).

Génère des recommandations **éducatives générales** à partir des facteurs de
risque réellement présents. Ce ne sont jamais des prescriptions médicales : le
principe reste de renvoyer vers un professionnel de santé.
"""

from __future__ import annotations

import pandas as pd

from utils import i18n

# Chaque règle : (condition, icône, {titre fr/en}, {message fr/en}).
REGLES = [
    (
        lambda p: p["high_bp"] == 1,
        ":material/cardiology:",
        {"fr": "Hypertension artérielle", "en": "High blood pressure"},
        {"fr": "L'hypertension est l'un des principaux facteurs de risque "
               "cardiovasculaire. Un suivi régulier de la tension, une "
               "alimentation moins salée et l'activité physique y contribuent "
               "favorablement. Discutez de votre tension avec votre médecin.",
         "en": "High blood pressure is a leading cardiovascular risk factor. "
               "Regular monitoring, a lower-salt diet and physical activity all "
               "help. Discuss your blood pressure with your doctor."},
    ),
    (
        lambda p: p["smoker"] == 1,
        ":material/smoke_free:",
        {"fr": "Tabagisme", "en": "Smoking"},
        {"fr": "L'arrêt du tabac est l'action isolée la plus bénéfique pour le "
               "cœur : le risque cardiovasculaire commence à baisser dès les "
               "premières semaines. Des dispositifs d'aide au sevrage existent — "
               "un professionnel de santé peut vous accompagner.",
         "en": "Quitting smoking is the single most beneficial action for the "
               "heart: cardiovascular risk begins to fall within weeks. Support "
               "programs exist — a health professional can help you."},
    ),
    (
        lambda p: p["high_chol"] == 1,
        ":material/water_drop:",
        {"fr": "Cholestérol élevé", "en": "High cholesterol"},
        {"fr": "Un cholestérol élevé favorise l'athérosclérose. Une alimentation "
               "riche en fibres, pauvre en graisses saturées, et l'activité "
               "physique aident à le réguler. Un bilan lipidique régulier est "
               "recommandé.",
         "en": "High cholesterol promotes atherosclerosis. A fibre-rich diet low "
               "in saturated fat, together with physical activity, helps control "
               "it. Regular lipid checks are recommended."},
    ),
    (
        lambda p: p["diabetes"] >= 1,
        ":material/glucose:",
        {"fr": "Diabète ou prédiabète", "en": "Diabetes or prediabetes"},
        {"fr": "Le diabète multiplie le risque cardiovasculaire. Un bon contrôle "
               "de la glycémie, une alimentation équilibrée et une activité "
               "physique régulière sont essentiels. Un suivi médical adapté est "
               "indispensable.",
         "en": "Diabetes multiplies cardiovascular risk. Good blood-sugar "
               "control, a balanced diet and regular activity are essential. "
               "Appropriate medical follow-up is indispensable."},
    ),
    (
        lambda p: p["phys_activity"] == 0,
        ":material/directions_run:",
        {"fr": "Sédentarité", "en": "Physical inactivity"},
        {"fr": "L'activité physique régulière est associée à une réduction nette "
               "du risque cardiovasculaire. Les recommandations générales "
               "évoquent environ 150 minutes d'activité modérée par semaine — "
               "même la marche compte. Commencez progressivement.",
         "en": "Regular physical activity is linked to a clear reduction in "
               "cardiovascular risk. General guidelines suggest about 150 minutes "
               "of moderate activity per week — even walking counts. Start "
               "gradually."},
    ),
    (
        lambda p: p["bmi"] >= 30,
        ":material/monitor_weight:",
        {"fr": "Surpoids important (IMC ≥ 30)", "en": "Significant excess weight (BMI ≥ 30)"},
        {"fr": "Un excès de poids sollicite le système cardiovasculaire. Une "
               "perte de poids même modérée, par une alimentation équilibrée et "
               "de l'activité, améliore plusieurs facteurs de risque à la fois. "
               "Un accompagnement diététique peut aider.",
         "en": "Excess weight strains the cardiovascular system. Even modest "
               "weight loss, through a balanced diet and activity, improves "
               "several risk factors at once. Dietary support can help."},
    ),
    (
        lambda p: (p["fruits"] == 0) or (p["veggies"] == 0),
        ":material/nutrition:",
        {"fr": "Alimentation", "en": "Diet"},
        {"fr": "Une consommation quotidienne de fruits et de légumes est associée "
               "à une meilleure santé cardiovasculaire. Viser au moins cinq "
               "portions par jour est un objectif simple et bénéfique.",
         "en": "Daily fruit and vegetable intake is associated with better "
               "cardiovascular health. Aiming for at least five servings a day is "
               "a simple, beneficial goal."},
    ),
    (
        lambda p: p["hvy_alcohol"] == 1,
        ":material/no_drinks:",
        {"fr": "Consommation d'alcool", "en": "Alcohol consumption"},
        {"fr": "Une consommation excessive d'alcool pèse sur le cœur et la "
               "tension. Réduire sa consommation est bénéfique ; un professionnel "
               "de santé peut vous orienter si besoin.",
         "en": "Heavy alcohol consumption strains the heart and blood pressure. "
               "Cutting back is beneficial; a health professional can guide you "
               "if needed."},
    ),
    (
        lambda p: (p["any_healthcare"] == 0) or (p["no_doc_cost"] == 1),
        ":material/local_hospital:",
        {"fr": "Accès aux soins", "en": "Access to care"},
        {"fr": "Un suivi médical régulier permet de détecter et traiter tôt les "
               "facteurs de risque. Si l'accès aux soins est difficile, des "
               "dispositifs d'aide existent selon votre situation — renseignez-vous "
               "auprès des structures de santé locales.",
         "en": "Regular medical follow-up helps detect and treat risk factors "
               "early. If access to care is difficult, support may be available "
               "depending on your situation — ask local health services."},
    ),
]

CONSEIL_FAVORABLE = (
    ":material/check_circle:",
    {"fr": "Profil favorable", "en": "Favorable profile"},
    {"fr": "Aucun facteur de risque modifiable majeur n'a été signalé dans votre "
           "profil. Maintenir une activité physique régulière, une alimentation "
           "équilibrée et un suivi médical périodique reste la meilleure "
           "prévention.",
     "en": "No major modifiable risk factor was reported in your profile. "
           "Maintaining regular physical activity, a balanced diet and periodic "
           "medical follow-up remains the best prevention."},
)


def generer(profil: pd.DataFrame) -> list[tuple[str, str, str]]:
    """Renvoie la liste des conseils (icône, titre, message) dans la langue active."""
    lang = i18n.langue()
    ligne = profil.iloc[0]
    conseils = [
        (icone, titre[lang], message[lang])
        for condition, icone, titre, message in REGLES
        if condition(ligne)
    ]
    if conseils:
        return conseils
    icone, titre, message = CONSEIL_FAVORABLE
    return [(icone, titre[lang], message[lang])]
