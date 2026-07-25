"""Libellés lisibles des champs du formulaire, en français et en anglais.

Les accesseurs (age(), sexe()…) renvoient le dictionnaire {code: libellé} dans
la langue active. Reprend le codebook BRFSS 2015 utilisé par l'entrepôt.
"""

from __future__ import annotations

from utils import i18n

# --- Variables ordinales : {code: {fr, en}} --------------------------------

_AGE = {
    1: {"fr": "18-24 ans", "en": "18-24 years"},
    2: {"fr": "25-29 ans", "en": "25-29 years"},
    3: {"fr": "30-34 ans", "en": "30-34 years"},
    4: {"fr": "35-39 ans", "en": "35-39 years"},
    5: {"fr": "40-44 ans", "en": "40-44 years"},
    6: {"fr": "45-49 ans", "en": "45-49 years"},
    7: {"fr": "50-54 ans", "en": "50-54 years"},
    8: {"fr": "55-59 ans", "en": "55-59 years"},
    9: {"fr": "60-64 ans", "en": "60-64 years"},
    10: {"fr": "65-69 ans", "en": "65-69 years"},
    11: {"fr": "70-74 ans", "en": "70-74 years"},
    12: {"fr": "75-79 ans", "en": "75-79 years"},
    13: {"fr": "80 ans et plus", "en": "80 years and over"},
}

_EDUCATION = {
    1: {"fr": "Aucune scolarité", "en": "No schooling"},
    2: {"fr": "Primaire", "en": "Elementary"},
    3: {"fr": "Secondaire non achevé", "en": "Some high school"},
    4: {"fr": "Secondaire achevé", "en": "High school graduate"},
    5: {"fr": "Supérieur non achevé", "en": "Some college"},
    6: {"fr": "Diplômé du supérieur", "en": "College graduate"},
}

_REVENU = {
    1: {"fr": "Moins de 10 000 $", "en": "Less than $10,000"},
    2: {"fr": "10 000 à 15 000 $", "en": "$10,000 to $15,000"},
    3: {"fr": "15 000 à 20 000 $", "en": "$15,000 to $20,000"},
    4: {"fr": "20 000 à 25 000 $", "en": "$20,000 to $25,000"},
    5: {"fr": "25 000 à 35 000 $", "en": "$25,000 to $35,000"},
    6: {"fr": "35 000 à 50 000 $", "en": "$35,000 to $50,000"},
    7: {"fr": "50 000 à 75 000 $", "en": "$50,000 to $75,000"},
    8: {"fr": "75 000 $ et plus", "en": "$75,000 and over"},
}

_SANTE = {
    1: {"fr": "Excellente", "en": "Excellent"},
    2: {"fr": "Très bonne", "en": "Very good"},
    3: {"fr": "Bonne", "en": "Good"},
    4: {"fr": "Moyenne", "en": "Fair"},
    5: {"fr": "Mauvaise", "en": "Poor"},
}

_DIABETE = {
    0: {"fr": "Non", "en": "No"},
    1: {"fr": "Prédiabète", "en": "Prediabetes"},
    2: {"fr": "Diabète", "en": "Diabetes"},
}

_SEXE = {
    0: {"fr": "Femme", "en": "Female"},
    1: {"fr": "Homme", "en": "Male"},
}

_OUI_NON = {0: {"fr": "Non", "en": "No"}, 1: {"fr": "Oui", "en": "Yes"}}

# Noms lisibles des variables (pour les contributions et le comparateur).
_NOMS = {
    "bmi": {"fr": "Indice de masse corporelle", "en": "Body mass index"},
    "ment_hlth_days": {"fr": "Jours de mal-être mental",
                       "en": "Poor mental health days"},
    "phys_hlth_days": {"fr": "Jours de mal-être physique",
                       "en": "Poor physical health days"},
    "gen_hlth": {"fr": "État de santé perçu", "en": "Perceived health"},
    "age_group": {"fr": "Tranche d'âge", "en": "Age group"},
    "education": {"fr": "Niveau d'études", "en": "Education level"},
    "income": {"fr": "Revenu du foyer", "en": "Household income"},
    "diabetes": {"fr": "Diabète", "en": "Diabetes"},
    "high_bp": {"fr": "Hypertension", "en": "High blood pressure"},
    "high_chol": {"fr": "Cholestérol élevé", "en": "High cholesterol"},
    "chol_check": {"fr": "Dosage du cholestérol", "en": "Cholesterol check"},
    "smoker": {"fr": "Tabagisme", "en": "Smoking"},
    "stroke": {"fr": "Antécédent d'AVC", "en": "History of stroke"},
    "phys_activity": {"fr": "Activité physique", "en": "Physical activity"},
    "fruits": {"fr": "Consommation de fruits", "en": "Fruit consumption"},
    "veggies": {"fr": "Consommation de légumes", "en": "Vegetable consumption"},
    "hvy_alcohol": {"fr": "Consommation d'alcool excessive",
                    "en": "Heavy alcohol consumption"},
    "any_healthcare": {"fr": "Couverture santé", "en": "Health coverage"},
    "no_doc_cost": {"fr": "Renoncement aux soins (coût)",
                    "en": "Forwent care (cost)"},
    "diff_walk": {"fr": "Difficulté à marcher", "en": "Difficulty walking"},
    "sex": {"fr": "Sexe", "en": "Sex"},
}


def _localiser(source: dict) -> dict:
    """Convertit {code: {fr, en}} en {code: libellé} pour la langue active."""
    lang = i18n.langue()
    return {code: valeurs.get(lang, valeurs["fr"]) for code, valeurs in source.items()}


def age() -> dict:
    return _localiser(_AGE)


def education() -> dict:
    return _localiser(_EDUCATION)


def revenu() -> dict:
    return _localiser(_REVENU)


def sante() -> dict:
    return _localiser(_SANTE)


def diabete() -> dict:
    return _localiser(_DIABETE)


def sexe() -> dict:
    return _localiser(_SEXE)


def oui_non() -> dict:
    return _localiser(_OUI_NON)


def libelle(variable: str) -> str:
    """Nom lisible d'une variable dans la langue active."""
    valeurs = _NOMS.get(variable)
    if valeurs is None:
        return variable
    return valeurs.get(i18n.langue(), valeurs["fr"])
