# Moroccan Banking Performance & Risk Analytics (2025)

Projet portfolio **end-to-end** en **Data Analytics & Analyse Financière** portant sur la performance, la liquidité, la rentabilité et le risque de crédit de **5 grandes banques marocaines**, basé sur leurs rapports annuels consolidés IFRS 2025 (normalisés en **Millions de dirhams — MDH**).

---

## 🎯 Objectif métier
Comparer la solidité financière et l'efficacité opérationnelle des principaux groupes bancaires marocains à travers des **KPIs bancaires clés** — notamment le **Loan-to-Deposit Ratio (LDR)**, le **Coût du Risque (CoR en % et bps)**, le **ROA**, le **ROE** et la **Marge Nette** — via un pipeline ETL Python automatisé, des vues analytiques SQL Server et un tableau de bord interactif Streamlit.

---

## 🏦 Périmètre & Banques analysées
- **Attijariwafa bank (AWB)**
- **Bank of Africa (BOA)**
- **CIH Bank (CIH)**
- **Crédit du Maroc (CDM)**
- **CFG Bank (CFG)**

*Note : L'ensemble des indicateurs est consolidé selon les normes IFRS et exprimé en **Millions de dirhams (MDH)**.*

---

## 🛠️ Stack Technique
- **Langage & ETL :** Python (`pandas`, `pypdf`, `pyodbc`)
- **Base de données :** Microsoft SQL Server Express (`.\SQLEXPRESS` — `MoroccanBankingDB`)
- **Visualisation & App :** Streamlit & Plotly
- **Environnement & Versioning :** VS Code, Git & GitHub

---

## 📁 Architecture du projet
```text
moroccan-banking-performance-risk-analytics/
│
├── assets/
│   ├── 1.png                            # Executive Performance Overview
│   ├── 2.png                            # Cost-to-Income & Ranking Metrics
│   ├── 3.png                            # Risk, Liquidity & Solvency Analysis
│   └── 4.png                            # Risk vs Return Matrix & Capital Adequacy
│
├── data/
│   └── raw/
│       └── moroccan_banks_2025.csv      # Jeu de données brut consolidé (MDH)
│
├── src/
│   ├── extract_loans_deposits.py        # Extraction des crédits & dépôts depuis les PDF (AWB, CIH, CDM)
│   ├── compute_kpis.py                  # Calcul des ratios et KPIs financiers (LDR, CoR, ROA, ROE, Marge Nette)
│   └── app_dashboard.py                 # Tableau de bord exécutif interactif (Streamlit + Plotly)
│
├── requirements.txt                     # Dépendances Python
├── .gitignore
└── README.md

```

## Aperçu du Tableau de Bord

![1](assets/1.png)
![2](assets/2.png)
![3](assets/3.png)
![4](assets/4.png)


---

## Live Dashboard
[Accéder au tableau de bord interactif Streamlit](https://moroccan-banking-performance-risk-analytics-4jzzqnjqwudgvdkk9q.streamlit.app)
