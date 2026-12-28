# Rapport de projet

## Page de titre / Métadonnées

**Titre du projet :** Moroccan Banking Performance & Risk Analytics (2025)  
**Auteur :** Anir Ibariken  
**Périmètre :** Comptes consolidés IFRS 2025, 5 banques marocaines majeures, exprimés en Millions de dirhams marocains (MDH)  
**Banques étudiées :** Attijariwafa bank, Bank of Africa, CIH Bank, Crédit du Maroc, CFG Bank  
**Dépôt GitHub :** https://github.com/anirib2003-ui/moroccan-banking-performance-risk-analytics  
**Application Streamlit Cloud :** https://moroccan-banking-performance-risk-analytics-4jzzqnjqwudgvdkk9q.streamlit.app

# Introduction

Le secteur bancaire marocain occupe un rôle central dans le financement de l'économie et la transformation de l'épargne en crédit. Dans ce contexte, l'analyse comparative des établissements financiers exige une lecture simultanée de la rentabilité, du niveau d'activité, de la qualité des risques, de la liquidité et de la solvabilité. Les rapports financiers annuels constituent des sources riches, mais leurs formats, leurs présentations et leurs libellés peuvent varier d'une banque à l'autre.

Le projet **Moroccan Banking Performance & Risk Analytics (2025)** vise à centraliser les données consolidées IFRS 2025 de cinq banques marocaines, à calculer des indicateurs de performance et de risque, puis à les exposer dans un tableau de bord interactif. Les données sont exprimées en millions de dirhams marocains (MAD/MDH). Le périmètre couvre cinq banques : Attijariwafa bank, Bank of Africa, CIH Bank, Crédit du Maroc et CFG Bank.

L'objectif global est de produire une base de données harmonisée, un ensemble de vues analytiques SQL et une interface décisionnelle permettant de comparer les banques selon des métriques communes. Le dépôt fournit également des contrôles de qualité destinés à vérifier la cohérence du jeu final.

# Développement

## 1. Problématique & Enjeux Métiers

### 1.1 Hétérogénéité des rapports PDF

Les rapports financiers annuels PDF ne présentent pas nécessairement les mêmes structures ni les mêmes formulations. Le texte peut être réparti sur plusieurs pages et les tableaux peuvent utiliser des libellés proches mais non identiques. Le projet cherche donc à identifier des concepts financiers clés, notamment le produit net bancaire (PNB), le résultat brut d'exploitation (RBE), le résultat net part du groupe (RNPG), le total du bilan, le coût du risque, les crédits, les dépôts, le Tier 1 et le ratio de solvabilité.

Les scripts d'extraction utilisent `pypdf` pour parcourir les pages et des expressions régulières pour rechercher les mots-clés dans le texte. Les résultats sont conservés sous forme de fichiers d'audit CSV afin de documenter les extraits détectés dans les rapports consolidés.

### 1.2 Arbitrage entre rentabilité et risque

La rentabilité peut être mesurée par le PNB, le RNPG, le ROA, le ROE, la marge nette et le coefficient d'exploitation. Elle doit cependant être interprétée en tenant compte du coût du risque. Un établissement peut afficher une forte activité ou une marge élevée tout en supportant une charge de risque plus importante. Le projet met en relation la performance nette, le coût du risque et les indicateurs de capital afin d'éclairer cet arbitrage.

### 1.3 Équilibre liquidité et solvabilité

Le Loan-to-Deposit Ratio (LDR) rapproche les crédits clientèle des dépôts clientèle :

`LDR = Crédits clientèle / Dépôts clientèle × 100`

Le projet distingue les profils suivants :

- **Tension Liquidité (LDR > 100 %)**
- **Équilibré (90 % à 100 %)**
- **Excédent Liquidité (LDR < 90 %)**

Cette lecture doit être complétée par les ratios de Tier 1 et de solvabilité. Une concentration plus élevée des crédits peut soutenir l'activité, mais elle peut également réduire la capacité de la banque à répondre à des sorties de liquidité ou accroître son exposition au risque de crédit.

## 2. Démarche Technique & Architecture End-to-End

### 2.1 Extraction des rapports PDF

Le module `src/extract_pdfs.py` parcourt les rapports PDF présents dans `data/raw_pdfs/`. Il extrait le texte de chaque page avec `PdfReader`, normalise les espaces et recherche les motifs associés aux principales métriques. Les extraits sont enregistrés dans `data/raw/audit_keywords_found.csv`.

Le module complémentaire `src/extract_loans_deposits.py` cible spécifiquement les crédits, les dépôts consolidés et certains indicateurs associés, notamment pour les fichiers AWB, CIH Bank et Crédit du Maroc. Il produit `data/raw/audit_loans_deposits_conso.csv`.

### 2.2 Construction et préparation des données

Le module `src/build_dataset.py` construit les données brutes consolidées dans `data/raw/moroccan_banks_2025.csv`, puis calcule les ratios dérivés dans `data/processed/moroccan_banks_2025_kpis.csv`. Les données sont en MAD, avec l'unité `Millions`.

Le module `src/compute_kpis.py` reprend le jeu brut et enrichit les données. Il calcule :

- **LDR** : crédits clientèle / dépôts clientèle × 100 ;
- **Coût du risque (%)** : coût du risque / crédits clientèle × 100 ;
- **Coût du risque (bps)** : coût du risque (%) × 100 ;
- **ROA** : RNPG / total du bilan × 100 ;
- **ROE** : RNPG / capitaux propres × 100 ;
- **Marge nette** : RNPG / PNB × 100.

Pour le ROE, les capitaux propres ne sont renseignés que pour CFG Bank dans le script, avec une valeur de 2087.0 MDH ; les autres valeurs de ROE restent donc absentes du jeu final.

### 2.3 Chargement SQL Server

Le module `src/load_to_sqlserver.py` crée si nécessaire la base `MoroccanBankingDB` sur SQL Server Express (`.\SQLEXPRESS`) via une connexion Windows Authentication. Il recrée la table `dbo.fact_bank_kpis_2025` à partir du fichier CSV final et insère les cinq lignes bancaires. Les valeurs `NaN` sont transformées explicitement en valeurs `NULL`.

Le script `src/run_sql_views.py` lit `sql/01_create_views.sql`, découpe les instructions autour des mots-clés `GO`, puis les exécute avec `pyodbc`. Cette étape crée les vues :

- `dbo.vw_bank_summary_2025` : synthèse de performance, parts de PNB, RNPG et actif, ainsi que classements PNB/RNPG ;
- `dbo.vw_bank_risk_and_solvency_2025` : coût du risque, LDR, Tier 1, solvabilité, profil de liquidité et classement du risque.

### 2.4 Dashboard Streamlit / Plotly

L'application `src/app_dashboard.py` utilise Streamlit et Plotly. Elle propose deux pages :

1. **Executive Performance** : PNB, RNPG, total des actifs, marge nette moyenne, PNB vs RNPG, parts d'actif, coefficient d'exploitation, classement et indicateurs de rentabilité ;
2. **Risk, Liquidity & Solvency** : coût du risque en points de base, LDR, matrice risque/rendement, adéquation du capital et synthèse des profils de liquidité.

L'application propose un filtre de sélection des banques, des graphiques interactifs Plotly et un téléchargement CSV des données filtrées.

### 2.5 Source SQL avec fallback CSV

Au démarrage, l'application tente de lire les deux vues SQL Server. En cas d'échec de la connexion, elle charge `data/processed/moroccan_banks_2025_kpis.csv`, calcule les champs nécessaires au fonctionnement du tableau de bord et conserve l'analyse disponible. Cette architecture permet notamment le déploiement sur Streamlit Cloud, où l'accès direct à une instance SQL Server Express locale n'est pas garanti.

### 2.6 Insights dynamiques

Après sélection des banques, le dashboard affiche des insights calculés à partir des lignes visibles : meilleur ROA, coût du risque le plus bas, alertes pour un LDR supérieur à 100 % et messages lorsque aucune valeur exploitable n'est disponible. Ces insights sont donc recalculés selon le filtre utilisateur.

## 3. Difficultés Rencontrées & Solutions Apportées

### 3.1 Valeurs manquantes documentées

Le jeu final contient des valeurs manquantes pour `roe_pct` et `tier1_ratio_pct` :

- `roe_pct` est absent pour Attijariwafa bank, Bank of Africa, CIH Bank et Crédit du Maroc ;
- `tier1_ratio_pct` est absent pour Crédit du Maroc.

Ces absences sont conservées sans fabrication de données. Elles sont documentées dans le test de qualité et traitées comme des valeurs manquantes dans le chargement SQL et les visualisations.

### 3.2 Compatibilité pyodbc / SQL Server sur Streamlit Cloud

Le chargement et l'exécution des vues dépendent de `pyodbc` et du pilote ODBC SQL Server 17 pour la connexion locale à SQL Server Express. Ces dépendances sont placées dans `requirements-local.txt`, tandis que `requirements.txt` reste limité aux dépendances légères nécessaires au Cloud : `pandas`, `streamlit` et `plotly`.

Dans `app_dashboard.py`, `pyodbc` est importé avec gestion d'une éventuelle absence du module. Toute erreur de connexion déclenche le fallback CSV. Ainsi, le dashboard peut fonctionner sur Streamlit Cloud sans SQL Server local tout en conservant une source SQL pour l'environnement local.

### 3.3 Standardisation du LDR, des crédits et des dépôts

Les montants `customer_loans` et `customer_deposits` sont harmonisés en millions de dirhams. Le script calcule ensuite `ldr_pct` à partir de ces deux colonnes. Les contrôles de qualité recalculent le LDR à deux décimales et vérifient qu'il ne diffère pas du ratio enregistré de plus de 0,05 point.

### 3.4 Validation des données

Le test `tests/test_data_quality.py` vérifie :

- la présence de 5 lignes bancaires ;
- l'absence de doublons dans `bank_name` ;
- la positivité et l'absence de valeurs nulles pour `pnb`, `rnpg`, `total_assets`, `customer_loans` et `customer_deposits` ;
- la cohérence du LDR, du ROA et de la marge nette avec les montants sous-jacents ;
- la présence des valeurs manquantes attendues pour `roe_pct` et `tier1_ratio_pct`.

L'exécution locale du test a produit `[OK] Tous les contrôles de qualité et de réconciliation ont réussi !`.

### 3.5 Passage aux insights dynamiques

Les informations textuelles ne sont pas codées pour un jeu statique de cinq banques. Elles sont générées à partir du sous-ensemble sélectionné dans la barre latérale, avec des protections pour les colonnes absentes, les valeurs non numériques et les filtres ne contenant aucune banque.

## 4. Analyse Comparative des 5 Banques Marocaines (2025)

Les tableaux ci-dessous restituent exactement les valeurs du fichier `data/processed/moroccan_banks_2025_kpis.csv`.

### 4.1 Indicateurs d'activité, bilan et résultat en MDH

| Banque | Année | Périmètre | Devise | Unité | PNB | RBE | Coût du risque | RNPG | Total actifs | Crédits clientèle | Dépôts clientèle | Capitaux propres |
|---|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Attijariwafa bank | 2025 | Consolidated | MAD | Millions | 34921.4 | 21698.8 | 3664.6 | 10644.9 | 795461.3 | 447885.6 | 527233.6 | — |
| Bank of Africa | 2025 | Consolidated | MAD | Millions | 20338.7 | 11033.2 | 3287.6 | 3813.0 | 438000.0 | 233406.0 | 275323.0 | — |
| CIH Bank | 2025 | Consolidated | MAD | Millions | 5422.5 | 3094.5 | 1209.4 | 1089.4 | 163688.2 | 118137.3 | 99500.0 | — |
| Crédit du Maroc | 2025 | Consolidated | MAD | Millions | 3568.4 | 1915.9 | 383.1 | 863.6 | 83728.1 | 62862.6 | 61228.5 | — |
| CFG Bank | 2025 | Consolidated | MAD | Millions | 1247.2 | 633.2 | 45.7 | 370.4 | 30415.6 | 19590.0 | 20710.0 | 2087.0 |

### 4.2 Ratios de performance, risque, liquidité et solvabilité

| Banque | Coefficient d'exploitation (%) | Tier 1 (%) | Solvabilité (%) | LDR (%) | Coût du risque (%) | Coût du risque (bps) | ROA (%) | ROE (%) | Marge nette (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Attijariwafa bank | 37.9 | 11.84 | 13.13 | 84.95 | 0.82 | 82.0 | 1.34 | — | 30.48 |
| Bank of Africa | 45.8 | 11.60 | 12.90 | 84.78 | 1.41 | 141.0 | 0.87 | — | 18.75 |
| CIH Bank | 42.9 | 11.22 | 14.38 | 118.73 | 1.02 | 102.0 | 0.67 | — | 20.09 |
| Crédit du Maroc | 46.3 | — | 14.85 | 102.67 | 0.61 | 61.0 | 1.03 | — | 24.20 |
| CFG Bank | 49.0 | 10.50 | 19.18 | 94.59 | 0.23 | 23.0 | 1.22 | 17.75 | 29.70 |

### 4.3 Interprétation métier comparative

#### Performance et efficacité

Attijariwafa bank affiche les montants les plus élevés de PNB (34921.4 MDH), RBE (21698.8 MDH), RNPG (10644.9 MDH) et total d'actifs (795461.3 MDH). Son coefficient d'exploitation est le plus faible du groupe à 37.9 %, tandis que sa marge nette atteint 30.48 % et son ROA 1.34 %. Ces éléments traduisent une position dominante en activité et une efficacité opérationnelle supérieure dans le jeu 2025.

Bank of Africa se situe derrière Attijariwafa bank pour les principaux agrégats. Son coefficient d'exploitation atteint 45.8 %, sa marge nette 18.75 % et son ROA 0.87 %. CFG Bank présente le plus faible niveau d'activité, avec 1247.2 MDH de PNB et 30415.6 MDH d'actifs, mais un ROA de 1.22 % et une marge nette de 29.70 %, proches des niveaux les plus élevés du groupe.

CIH Bank affiche un ROA de 0.67 %, la marge nette la plus basse après Bank of Africa à 20.09 %, et un coefficient d'exploitation de 42.9 %. Crédit du Maroc affiche un ROA de 1.03 % et une marge nette de 24.20 %, tandis que son coefficient d'exploitation est de 46.3 %. Le ROE n'est disponible que pour CFG Bank à 17.75 % ; il ne peut être comparé aux quatre autres banques dans le jeu courant.

#### Coût du risque et solvabilité

CFG Bank présente le coût du risque le plus faible : 0.23 % ou 23 bps. Elle affiche également le ratio de solvabilité le plus élevé à 19.18 %, mais son Tier 1 est à 10.50 %. Crédit du Maroc présente un coût du risque de 0.61 % soit 61 bps et une solvabilité de 14.85 %. Le Tier 1 n'est pas disponible pour cette banque.

Attijariwafa bank affiche un coût du risque de 0.82 % ou 82 bps, avec un Tier 1 de 11.84 % et une solvabilité de 13.13 %. CIH Bank affiche 1.02 % ou 102 bps, un Tier 1 de 11.22 % et une solvabilité de 14.38 %. Bank of Africa présente le coût du risque le plus élevé du groupe à 1.41 % ou 141 bps, avec un Tier 1 de 11.60 % et une solvabilité de 12.90 %.

#### Liquidité LDR

CIH Bank affiche le LDR le plus élevé à 118.73 %, suivi de Crédit du Maroc à 102.67 %. Les deux banques dépassent le seuil de 100 % et sont donc classées en **Tension Liquidité** selon la vue SQL.

CFG Bank affiche un LDR de 94.59 %, ce qui correspond à la catégorie **Équilibré (90 %-100 %)**. Attijariwafa bank à 84.95 % et Bank of Africa à 84.78 % sont classées en **Excédent Liquidité (LDR < 90 %)**. Cet indicateur décrit uniquement la relation crédits/dépôts dans les données disponibles ; il ne remplace pas une analyse complète des maturités ou du marché monétaire.

# Conclusion

Le projet livre un pipeline complet reliant l'extraction des rapports PDF, la construction d'un jeu de données consolidé, le calcul des KPI, le stockage SQL Server et la visualisation Streamlit/Plotly. Les données sont limitées à cinq banques marocaines pour l'année 2025 et aux comptes consolidés IFRS disponibles dans les fichiers source.

Le résultat met en évidence les écarts de taille, d'efficacité, de coût du risque, de liquidité et de solvabilité entre les établissements. Attijariwafa bank se distingue par ses volumes et sa marge nette ; CFG Bank présente une bonne marge, un ROA élevé dans le groupe, une faible charge de risque et la plus forte solvabilité ; CIH Bank et Crédit du Maroc présentent une tension de liquidité selon le seuil LDR retenu ; Bank of Africa affiche le coût du risque le plus élevé du jeu.

Plusieurs limites restent explicitement documentées : le ROE n'est disponible que pour CFG Bank, le Tier 1 n'est pas disponible pour Crédit du Maroc, et le périmètre ne comporte qu'une année de données. Les valeurs absentes ne sont pas remplacées par des estimations.

## 5. Conclusion & Perspectives

Le bilan du projet est positif sur le plan technique : la donnée finale est vérifiable, les ratios dérivés sont contrôlés et le dashboard peut basculer entre SQL Server local et CSV Cloud. Les principales perspectives d'évolution sont :

- étendre l'historique de **2021 à 2025** afin d'analyser les tendances et les variations annuelles ;
- compléter les données **ROE** en intégrant les capitaux propres des quatre autres banques ;
- compléter le **Tier 1** de Crédit du Maroc à partir d'une source consolidée vérifiée ;
- poursuivre l'industrialisation du chargement SQL Server et des vues analytiques ;
- renforcer l'exploitation Cloud en automatisant les mises à jour de données et en assurant une source fiable dans l'environnement Streamlit Cloud ;
- ajouter, à mesure que les données historiques deviennent disponibles, des comparaisons temporelles et des alertes plus complètes.
