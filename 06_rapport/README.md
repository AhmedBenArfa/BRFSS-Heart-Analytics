# 06 — Rapport

Documentations techniques et guides, **générés par script** (`fpdf2`).

Les générateurs `_build_*.py` lisent les fichiers sources vivants du dépôt
(entrepôt, modèle, métadonnées, code) : la documentation ne peut donc pas
diverger du code, et aucun chiffre n'est écrit en dur.

## Documents

| Générateur | PDF produit |
|---|---|
| `_build_doc_pdf_rapport_general.py` | **Rapport général** — synthèse de tout le projet |
| `_build_doc_pdf_cadrage.py` | Documentation de cadrage |
| `_build_doc_pdf_eda.py` | Documentation technique — ETL & EDA |
| `_build_doc_pdf_dwh_powerbi.py` | Documentation technique — Star Schema & Power BI |
| `_build_doc_pdf_datamining.py` | Documentation technique — Data Mining |
| `_build_doc_pdf_ml.py` | Documentation technique — Machine Learning |
| `_build_doc_pdf_webapp_technique.py` | Documentation technique — Application web |
| `_build_doc_pdf_webapp_guide.py` | Guide utilisateur — Application web |

## Régénérer

```bash
python _build_doc_pdf_webapp_technique.py   # doc technique de la web app
python _build_doc_pdf_webapp_guide.py       # guide utilisateur de la web app
```

Les deux générateurs de l'application web utilisent les captures d'écran de
`figures/webapp/` et les métadonnées de `05_web_app/models/metadata.json`.
