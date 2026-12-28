# Moroccan Banking Performance & Risk Analytics (2025)

Analyse comparative de la performance financière, de la liquidité, du risque de crédit et de la solvabilité de **5 banques marocaines majeures** (Attijariwafa bank, Bank of Africa, CIH Bank, Crédit du Maroc, CFG Bank) sur la base de leurs données **consolidées IFRS 2025** exprimées en **Millions de MAD (MDH)**.

## Live Dashboard
[Accéder au tableau de bord interactif Streamlit](https://moroccan-banking-performance-risk-analytics-4jzzqnjqwudgvdkk9q.streamlit.app)

---

## Aperçu du Tableau de Bord

![Aperçu 1](assets/1.png)
![Aperçu 2](assets/2.png)
![Aperçu 3](assets/3.png)
![Aperçu 4](assets/4.png)

---

## Architecture du Projet

```text
moroccan-banking-performance-risk-analytics/
├── assets/
│   └── 1.png – 4.png                      # Captures d'écran du tableau de bord
├── data/
│   ├── raw/
│   │   ├── moroccan_banks_2025.csv        # Données brutes consolidées (UTF-8-SIG)
│   │   ├── audit_keywords_found.csv       # Extraits textuels d'audit PDF
│   │   ├── audit_loans_deposits_conso.csv # Extraits ciblés crédits/dépôts
│   │   └── extracted_banks_raw.csv        # Inventaire brut du texte extrait
│   └── processed/
│       └── moroccan_banks_2025_kpis.csv   # Jeu final enrichi avec KPI dérivés
├── sql/
│   └── 01_create_views.sql                # Vues analytiques SQL Server
├── src/
│   ├── extract_pdfs.py                    # Extraction textuelle des rapports PDF
│   ├── extract_loans_deposits.py          # Recherche ciblée (crédits, dépôts, Tier 1)
│   ├── build_dataset.py                   # Construction du dataset brut CSV
│   ├── compute_kpis.py                    # Calcul des ratios (LDR, CoR, ROA, ROE, Marge)
│   ├── load_to_sqlserver.py               # Chargement ETL vers SQL Server Express
│   ├── run_sql_views.py                   # Exécution des vues analytiques via pyodbc
│   └── app_dashboard.py                   # Application interactive Streamlit (fallback CSV)
├── requirements.txt                       # Dépendances légères (Streamlit Cloud)
├── requirements-local.txt                 # Dépendances complètes (ETL / PDF / SQL Server)
└── README.md
## 📄 Rapport de Projet
Consultez le rapport complet du projet ici : [RAPPORT_PROJET.md](RAPPORT_PROJET.md)