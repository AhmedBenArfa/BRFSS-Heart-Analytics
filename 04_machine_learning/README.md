# 04 — Machine Learning

Modélisation du risque de maladie cardiovasculaire (classification binaire,
classes déséquilibrées : 9,42 % de positifs).

## Fichiers

| Fichier | Rôle |
|---|---|
| `config.py` | Listes de variables, chemins, graine aléatoire |
| `data_prep.py` | Chargement depuis DuckDB, découpage entraînement/test |
| `preprocessing.py` | `ColumnTransformer` (mise à l'échelle + encodage), sauvegardé avec le modèle |
| `notebooks/01_ml.ipynb` | Livrable ML complet (généré par `_build_ml.py`) |
| `models/` | Modèle entraîné et ses métadonnées |

## Démarche

Comparaison de plusieurs familles de modèles (régression logistique, kNN, arbre
de décision, SVM, forêt aléatoire, XGBoost), sélection par **ROC-AUC** avec
report du **PR-AUC**, du rappel et du F1 — indispensables sur des classes
déséquilibrées. Interprétation par **SHAP**.

## Résultats (jeu de test)

**XGBoost calibré (isotonique)** — ROC-AUC **0,851** · PR-AUC **0,371**
(référence hasard : 0,094, soit ×3,9) · seuil de décision **0,127** visant un
rappel de **75 %** (précision 27 %). Le seuil est choisi explicitement, et non
laissé à 0,5, car en dépistage un faux négatif (cas manqué) coûte plus qu'un
faux positif (vérification inutile). Probabilités **calibrées** : la moyenne
prédite (~9,4 %) colle à la prévalence réelle, contre une surestimation ×3,7
avant calibration.
