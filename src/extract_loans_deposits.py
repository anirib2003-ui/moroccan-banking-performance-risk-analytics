import os
import re
import pandas as pd
from pypdf import PdfReader

PDF_FOLDER = "data/raw_pdfs"
OUTPUT_CSV = "data/raw/audit_loans_deposits_conso.csv"

TARGET_FILES = [
    "AWB_RFA_2025.pdf",
    "CIH_Bank_2025.pdf",
    "CDM_2025.pdf",
]

# كلمات مفتاحية كتقلب على القروض والودائع المجمعة (IFRS / Consolidé)
KEYWORDS = {
    "Credits_Conso": r"prêts\s+et\s+créances\s+sur\s+la\s+clientèle|crédits?\s+(?:consolidés?|à\s+la\s+clientèle)",
    "Depots_Conso": r"dettes?\s+envers\s+la\s+clientèle|dépôts?\s+(?:consolidés?|de\s+la\s+clientèle)",
    "Tier1_CDM": r"actifs\s+pondérés|rwa",
    "Cost_to_Income_CIH": r"coefficient\s+d['’]exploitation",
}

def extract_missing_metrics():
    if not os.path.exists(PDF_FOLDER):
        print(f"Error: Folder '{PDF_FOLDER}' ma kaynch!")
        return

    os.makedirs(os.path.dirname(OUTPUT_CSV), exist_ok=True)
    rows = []

    for filename in TARGET_FILES:
        filepath = os.path.join(PDF_FOLDER, filename)
        if not os.path.exists(filepath):
            print(f"Warning: '{filename}' ma lqinahch f {PDF_FOLDER}")
            continue

        print(f"Scanning: {filename}...")
        reader = PdfReader(filepath)

        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            clean_text = re.sub(r"\s+", " ", text)

            # نركزو على الصفحات لي فيها أرقام أو جداول (consolidé / 2025 / 31/12/2025)
            has_conso_hint = bool(re.search(r"consolid|ifrs|bilan\s+consolid", clean_text, re.IGNORECASE))

            for metric, pattern in KEYWORDS.items():
                if metric == "Tier1_CDM" and filename != "CDM_2025.pdf":
                    continue
                if metric == "Cost_to_Income_CIH" and filename != "CIH_Bank_2025.pdf":
                    continue

                matches = list(re.finditer(pattern, clean_text, flags=re.IGNORECASE))
                for m in matches[:2]:
                    start = max(0, m.start() - 50)
                    end = min(len(clean_text), m.end() + 140)
                    snippet = clean_text[start:end].strip()

                    rows.append({
                        "file_name": filename,
                        "page": page_num,
                        "metric": metric,
                        "has_conso_hint": has_conso_hint,
                        "snippet": snippet
                    })

    if not rows:
        print("No matches found.")
        return

    df = pd.DataFrame(rows)
    df = df.sort_values(by=["file_name", "has_conso_hint", "metric", "page"], ascending=[True, False, True, True])
    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
    print(f"Done! {len(df)} matches saved -> {OUTPUT_CSV}")

if __name__ == "__main__":
    extract_missing_metrics()