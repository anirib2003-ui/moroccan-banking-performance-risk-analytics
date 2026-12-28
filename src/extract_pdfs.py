import os
import re
import pandas as pd
from pypdf import PdfReader

PDF_FOLDER = "data/raw_pdfs"
OUTPUT_CSV = "data/raw/audit_keywords_found.csv"

# الكلمات المفتاحية لي غادي نقلبو عليها فالتقارير
KEYWORDS = {
    "PNB": r"produit\s+net\s+bancaire|\bpnb\b",
    "RBE": r"résultat\s+brut\s+d['’]exploitation|\brbe\b",
    "RNPG": r"résultat\s+net\s+part\s+du\s+groupe|\brnpg\b",
    "Total_Bilan": r"total\s+bilan|total\s+de\s+l['’]actif",
    "Cout_du_Risque": r"coût\s+du\s+risque",
    "Credits": r"crédits?\s+à\s+la\s+clientèle",
    "Depots": r"dépôts?\s+de\s+la\s+clientèle",
    "Coefficient_Exploitation": r"coefficient\s+d['’]exploitation",
    "Tier_1": r"tier\s*1",
    "Solvabilite": r"ratio\s+de\s+solvabilité",
}

def extract_audit_snippets():
    if not os.path.exists(PDF_FOLDER):
        print(f"Error: Folder '{PDF_FOLDER}' ma kaynch!")
        return

    os.makedirs(os.path.dirname(OUTPUT_CSV), exist_ok=True)
    rows = []

    for filename in sorted(os.listdir(PDF_FOLDER)):
        if not filename.lower().endswith(".pdf"):
            continue

        filepath = os.path.join(PDF_FOLDER, filename)
        print(f"Scanning: {filename}...")
        reader = PdfReader(filepath)

        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            # نظف الفراغات والسطور باش يبان المقطع مزيان فـ CSV
            clean_text = re.sub(r"\s+", " ", text)

            for metric, pattern in KEYWORDS.items():
                matches = list(re.finditer(pattern, clean_text, flags=re.IGNORECASE))
                # خذ حتى لـ 2 نتائج فكل صفحة باش ما يكبرش الملف بزاف
                for m in matches[:2]:
                    start = max(0, m.start() - 60)
                    end = min(len(clean_text), m.end() + 120)
                    snippet = clean_text[start:end].strip()

                    rows.append({
                        "file_name": filename,
                        "page": page_num,
                        "metric": metric,
                        "snippet": snippet
                    })

    if not rows:
        print("No matches found.")
        return

    df = pd.DataFrame(rows)
    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
    print(f"Done! {len(df)} matches saved -> {OUTPUT_CSV}")

if __name__ == "__main__":
    extract_audit_snippets()