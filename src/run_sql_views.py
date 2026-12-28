import os
import re
import pyodbc

SQL_FILE = "sql/01_create_views.sql"
SERVER = r".\SQLEXPRESS"
DATABASE = "MoroccanBankingDB"

def run_views():
    if not os.path.exists(SQL_FILE):
        print(f"Error: '{SQL_FILE}' ma kaynch! Saweb l-file l-wwel.")
        return

    with open(SQL_FILE, "r", encoding="utf-8") as f:
        sql_script = f.read()

    # تقسيم السكريبت عند كل كلمة GO حيث pyodbc ما كيفهمش GO مباشرة
    batches = re.split(r"^\s*GO\s*$", sql_script, flags=re.MULTILINE | re.IGNORECASE)

    conn_str = (
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        f"Trusted_Connection=yes;"
        f"TrustServerCertificate=yes;"
    )
    conn = pyodbc.connect(conn_str, autocommit=True)
    cursor = conn.cursor()

    for batch in batches:
        stmt = batch.strip()
        if not stmt:
            continue
        # نتجاوزو سطر USE MoroccanBankingDB حيث ديجا تكونيكطينا عليها
        if stmt.upper().startswith("USE "):
            continue
        cursor.execute(stmt)

    # نتأكدو باللي الـ Views تصاوبو وخدامين
    cursor.execute("SELECT name FROM sys.views WHERE name LIKE 'vw_bank_%' ORDER BY name;")
    views = [row[0] for row in cursor.fetchall()]
    conn.close()

    print("OK! Views created successfully:")
    for v in views:
        print(f"  - dbo.{v}")

if __name__ == "__main__":
    run_views()