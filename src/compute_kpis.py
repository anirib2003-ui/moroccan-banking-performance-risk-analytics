import os
import pandas as pd

RAW_IN = "data/raw/moroccan_banks_2025.csv"
PROC_OUT = "data/processed/moroccan_banks_2025_kpis.csv"

def compute_kpis():
    if not os.path.exists(RAW_IN):
        print(f"Error: '{RAW_IN}' ma kaynch! Khdam build_dataset.py l-wwel.")
        return

    os.makedirs(os.path.dirname(PROC_OUT), exist_ok=True)
    df = pd.read_csv(RAW_IN)

    # إضافة Capitaux Propres (equity) باش يتحسب ROE غير للبنوك لي عندنا الرقم ديالها
    if "equity" not in df.columns:
        equity_map = {
            "CFG Bank": 2087.0,  # MDH (CFG_RFA_2025.pdf p.8 / p.16)
        }
        df["equity"] = df["bank_name"].map(equity_map)

    # 1. Loan-to-Deposit Ratio (LDR %) = Crédits / Dépôts * 100
    df["ldr_pct"] = (df["customer_loans"] / df["customer_deposits"] * 100).round(2)

    # 2. Cost of Risk (%) = Coût du risque / Crédits clientèle * 100
    df["cost_of_risk_pct"] = (df["cost_of_risk"] / df["customer_loans"] * 100).round(2)

    # 3. Cost of Risk (bps) = Cost of Risk % * 100
    df["cost_of_risk_bps"] = (df["cost_of_risk_pct"] * 100).round(0)

    # 4. ROA (%) = RNPG / Total Bilan * 100
    df["roa_pct"] = (df["rnpg"] / df["total_assets"] * 100).round(2)

    # 5. ROE (%) = RNPG / Capitaux Propres * 100
    df["roe_pct"] = (df["rnpg"] / df["equity"] * 100).round(2)

    # 6. Marge Nette (%) = RNPG / PNB * 100
    df["net_margin_pct"] = (df["rnpg"] / df["pnb"] * 100).round(2)

    df.to_csv(PROC_OUT, index=False, encoding="utf-8-sig")

    print(f"OK! KPIs saved -> {PROC_OUT}\n")
    cols = [
        "bank_name",
        "ldr_pct",
        "cost_of_risk_pct",
        "roa_pct",
        "roe_pct",
        "net_margin_pct",
    ]
    print(df[cols].to_string(index=False))

if __name__ == "__main__":
    compute_kpis()