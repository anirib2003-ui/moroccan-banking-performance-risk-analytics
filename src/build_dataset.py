import os
import pandas as pd

RAW_OUT = "data/raw/moroccan_banks_2025.csv"
PROC_OUT = "data/processed/moroccan_banks_2025_kpis.csv"

def build_datasets():
    os.makedirs(os.path.dirname(RAW_OUT), exist_ok=True)
    os.makedirs(os.path.dirname(PROC_OUT), exist_ok=True)

    # المعطيات المجمّعة المدققة (Consolidé IFRS - بالمليون درهم MDH)
    data = [
        {
            "bank_name": "Attijariwafa bank",
            "year": 2025,
            "scope": "Consolidated",
            "currency": "MAD",
            "unit": "Millions",
            "pnb": 34921.4,
            "rbe": 21698.8,
            "cost_to_income_pct": 37.9,
            "cost_of_risk": 3664.6,
            "rnpg": 10644.9,
            "total_assets": 795461.3,
            "customer_loans": 447885.6,
            "customer_deposits": 527233.6,
            "tier1_ratio_pct": 11.84,
            "solvency_ratio_pct": 13.13,
        },
        {
            "bank_name": "Bank of Africa",
            "year": 2025,
            "scope": "Consolidated",
            "currency": "MAD",
            "unit": "Millions",
            "pnb": 20338.7,
            "rbe": 11033.2,
            "cost_to_income_pct": 45.8,
            "cost_of_risk": 3287.6,
            "rnpg": 3813.0,
            "total_assets": 438000.0,
            "customer_loans": 233406.0,
            "customer_deposits": 275323.0,
            "tier1_ratio_pct": 11.60,
            "solvency_ratio_pct": 12.90,
        },
        {
            "bank_name": "CIH Bank",
            "year": 2025,
            "scope": "Consolidated",
            "currency": "MAD",
            "unit": "Millions",
            "pnb": 5422.5,
            "rbe": 3094.5,
            "cost_to_income_pct": 42.9,
            "cost_of_risk": 1209.4,
            "rnpg": 1089.4,
            "total_assets": 163688.2,
            "customer_loans": 118137.3,
            "customer_deposits": 99500.0,
            "tier1_ratio_pct": 11.22,
            "solvency_ratio_pct": 14.38,
        },
        {
            "bank_name": "Crédit du Maroc",
            "year": 2025,
            "scope": "Consolidated",
            "currency": "MAD",
            "unit": "Millions",
            "pnb": 3568.4,
            "rbe": 1915.9,
            "cost_to_income_pct": 46.3,
            "cost_of_risk": 383.1,
            "rnpg": 863.6,
            "total_assets": 83728.1,
            "customer_loans": 62862.6,
            "customer_deposits": 61228.5,
            "tier1_ratio_pct": None,
            "solvency_ratio_pct": 14.85,
        },
        {
            "bank_name": "CFG Bank",
            "year": 2025,
            "scope": "Consolidated",
            "currency": "MAD",
            "unit": "Millions",
            "pnb": 1247.2,
            "rbe": 633.2,
            "cost_to_income_pct": 49.0,
            "cost_of_risk": 45.7,
            "rnpg": 370.4,
            "total_assets": 30415.6,
            "customer_loans": 19590.0,
            "customer_deposits": 20710.0,
            "tier1_ratio_pct": 10.50,
            "solvency_ratio_pct": 19.18,
        },
    ]

    df = pd.DataFrame(data)
    df.to_csv(RAW_OUT, index=False, encoding="utf-8-sig")

    # حساب المؤشرات المالية (Derived KPIs) للتحليل والـ Dashboard
    df_kpi = df.copy()
    df_kpi["loan_to_deposit_pct"] = (df_kpi["customer_loans"] / df_kpi["customer_deposits"] * 100).round(2)
    df_kpi["roa_pct"] = (df_kpi["rnpg"] / df_kpi["total_assets"] * 100).round(2)
    df_kpi["cost_of_risk_bps"] = (df_kpi["cost_of_risk"] / df_kpi["customer_loans"] * 10000).round(0)
    df_kpi["net_margin_pct"] = (df_kpi["rnpg"] / df_kpi["pnb"] * 100).round(2)

    df_kpi.to_csv(PROC_OUT, index=False, encoding="utf-8-sig")

    print(f"OK! Raw CSV saved -> {RAW_OUT}")
    print(f"OK! KPIs CSV saved -> {PROC_OUT}\n")
    print(df_kpi[["bank_name", "pnb", "rnpg", "loan_to_deposit_pct", "roa_pct", "cost_of_risk_bps"]].to_string(index=False))

if __name__ == "__main__":
    build_datasets()