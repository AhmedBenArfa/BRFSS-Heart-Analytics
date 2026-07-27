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

### Pourquoi un rappel de 75 % ? Le compromis, chiffré

Sur le jeu de test (50 736 lignes, 4 779 positifs), performances au seuil qui
atteint chaque cible de rappel :

| Cible rappel | Seuil | Précision | Cas détectés | Manqués | Fausses alertes |
|---|---|---|---|---|---|
| 70 % | 0,147 | 29,0 % | 3 346 | 1 433 | 8 176 |
| **75 %** | **0,127** | **26,7 %** | **3 601** | **1 178** | **9 903** |
| 80 % | 0,109 | 25,0 % | 3 824 | 955 | 11 495 |
| 85 % | 0,082 | 22,5 % | 4 067 | 712 | 13 991 |
| 90 % | 0,054 | 20,1 % | 4 305 | 474 | 17 110 |

Les rendements décroissent : passer de 75 % à 85 % ne récupère que **466 cas
supplémentaires** mais coûte **4 088 fausses alertes de plus** (~9 par cas gagné).
75 % attrape les trois quarts des cas tout en gardant une charge de fausses
alertes soutenable : c'est le **compromis retenu**, au-delà duquel le coût
marginal par cas récupéré devient difficile à justifier pour un outil de
dépistage.

*(Compromis lu par inférence sur le modèle sauvegardé, sans ré-entraînement. Le
seuil retenu est ici sélectionné sur le test à titre illustratif ; en production
il serait figé sur un jeu de validation dédié.)*
