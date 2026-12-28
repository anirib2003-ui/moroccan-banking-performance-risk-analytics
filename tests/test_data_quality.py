import sys
import pandas as pd

DATA_PATH = "data/processed/moroccan_banks_2025_kpis.csv"
EXPECTED_BANKS = 5

def run_checks():
    df = pd.read_csv(DATA_PATH)
    errors = []

    # 1. Nombre de banques & doublons
    if len(df) != EXPECTED_BANKS:
        errors.append(f"Attendu {EXPECTED_BANKS} banques, trouvé {len(df)}.")
    if df["bank_name"].duplicated().any():
        errors.append("Doublons détectés dans la colonne bank_name.")

    # 2. Valeurs strictement positives pour les agrégats clés
    for col in ["pnb", "rnpg", "total_assets", "customer_loans", "customer_deposits"]:
        if col in df.columns:
            vals = pd.to_numeric(df[col], errors="coerce")
            if vals.isna().any() or (vals <= 0).any():
                errors.append(f"Valeurs manquantes ou <= 0 détectées dans {col}.")

    # 3. Réconciliation des ratios (LDR & ROA & Marge Nette)
    if {"customer_loans", "customer_deposits", "ldr_pct"}.issubset(df.columns):
        calc_ldr = (df["customer_loans"] / df["customer_deposits"] * 100).round(2)
        diff = (calc_ldr - df["ldr_pct"].round(2)).abs().max()
        if diff > 0.05:
            errors.append(f"Écart LDR détecté : {diff:.2f} pts.")

    if {"rnpg", "total_assets", "roa_pct"}.issubset(df.columns):
        calc_roa = (df["rnpg"] / df["total_assets"] * 100).round(2)
        diff = (calc_roa - df["roa_pct"].round(2)).abs().max()
        if diff > 0.05:
            errors.append(f"Écart ROA détecté : {diff:.2f} pts.")

    if {"rnpg", "pnb", "net_margin_pct"}.issubset(df.columns):
        calc_margin = (df["rnpg"] / df["pnb"] * 100).round(2)
        diff = (calc_margin - df["net_margin_pct"].round(2)).abs().max()
        if diff > 0.05:
            errors.append(f"Écart Marge Nette détecté : {diff:.2f} pts.")

    # 4. Audit des valeurs manquantes attendues (informatif)
    print("=== Audit Data Quality : Moroccan Banking 2025 ===")
    print(f"Lignes vérifiées : {len(df)} | Doublons : {df['bank_name'].duplicated().sum()}")
    for col in ["roe_pct", "tier1_ratio_pct"]:
        if col in df.columns:
            missing_banks = df.loc[df[col].isna(), "bank_name"].tolist()
            if missing_banks:
                print(f"[INFO] Valeurs manquantes dans {col} : {', '.join(missing_banks)}")

    if errors:
        print("\n[ÉCHEC] Erreurs détectées :")
        for e in errors:
            print(f" - {e}")
        sys.exit(1)

    print("\n[OK] Tous les contrôles de qualité et de réconciliation ont réussi !")

if __name__ == "__main__":
    run_checks()

