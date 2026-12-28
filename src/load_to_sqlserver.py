import pandas as pd
import pyodbc

CSV_PATH = "data/processed/moroccan_banks_2025_kpis.csv"
SERVER = r".\SQLEXPRESS"
DATABASE = "MoroccanBankingDB"
TABLE = "fact_bank_kpis_2025"

def get_connection(db_name="master"):
    conn_str = (
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={SERVER};"
        f"DATABASE={db_name};"
        f"Trusted_Connection=yes;"
        f"TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str, autocommit=True)

def load_data():
    df = pd.read_csv(CSV_PATH)

    # 1. إنشاء Database إلا ما كانتش كاينة
    conn_master = get_connection("master")
    cur_master = conn_master.cursor()
    cur_master.execute(f"""
        IF DB_ID('{DATABASE}') IS NULL
        BEGIN
            CREATE DATABASE [{DATABASE}];
        END
    """)
    conn_master.close()
    print(f"OK! Database '{DATABASE}' is ready.")

    # 2. الاتصال بالـ Database الجديدة وإنشاء Table
    conn = get_connection(DATABASE)
    cursor = conn.cursor()

    cursor.execute(f"IF OBJECT_ID('dbo.{TABLE}', 'U') IS NOT NULL DROP TABLE dbo.{TABLE};")
    cursor.execute(f"""
        CREATE TABLE dbo.{TABLE} (
            bank_name NVARCHAR(100) NOT NULL,
            year INT NOT NULL,
            scope NVARCHAR(50),
            currency NVARCHAR(10),
            unit NVARCHAR(20),
            pnb FLOAT,
            rbe FLOAT,
            cost_to_income_pct FLOAT,
            cost_of_risk FLOAT,
            rnpg FLOAT,
            total_assets FLOAT,
            customer_loans FLOAT,
            customer_deposits FLOAT,
            tier1_ratio_pct FLOAT,
            solvency_ratio_pct FLOAT,
            equity FLOAT,
            ldr_pct FLOAT,
            cost_of_risk_pct FLOAT,
            cost_of_risk_bps FLOAT,
            roa_pct FLOAT,
            roe_pct FLOAT,
            net_margin_pct FLOAT
        );
    """)

    # 3. إدخال السطور مع تحويل NaN إلى None بشكل صريح
    cols = list(df.columns)
    placeholders = ", ".join(["?"] * len(cols))
    col_names = ", ".join(cols)
    insert_sql = f"INSERT INTO dbo.{TABLE} ({col_names}) VALUES ({placeholders})"

    for _, row in df.iterrows():
        values = [None if pd.isna(v) else v.item() if hasattr(v, "item") else v for v in row]
        cursor.execute(insert_sql, values)

    conn.commit()
    cursor.execute(f"SELECT COUNT(*) FROM dbo.{TABLE}")
    count = cursor.fetchone()[0]
    conn.close()

    print(f"OK! {count} rows loaded into {DATABASE}.dbo.{TABLE}")

if __name__ == "__main__":
    load_data()