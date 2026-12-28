"""Load generated CSVs into the singular PostgreSQL tables defined by the schema.
Usage:
    python -m pip install pandas sqlalchemy psycopg2-binary
    python load_to_db.py "postgresql+psycopg2://postgres:YOURPASSWORD@localhost:5432/smart_car"
"""
import sys
import pandas as pd
from sqlalchemy import create_engine, text

if len(sys.argv) < 2:
    sys.exit('Usage: python load_to_db.py "postgresql+psycopg2://user:pass@host:5432/smart_car"')

engine = create_engine(sys.argv[1])
TABLES = [
    ("customers", "customer", "customer_id", []),
    ("suppliers", "supplier", "supplier_id", []),
    ("employees", "employee", "employee_id", []),
    ("vehicles", "vehicle", "vehicle_id", []),
    ("sales", "sale", "sale_id", ["sale_date"]),
    ("payments", "payment", "payment_id", ["paid_at"]),
]

for csv_name, table_name, _, date_columns in TABLES:
    df = pd.read_csv(f"dataset/{csv_name}.csv", parse_dates=date_columns)
    df.to_sql(table_name, engine, if_exists="append", index=False)
    print(f"loaded {len(df)} rows from {csv_name}.csv into {table_name}")

with engine.begin() as connection:
    for _, table_name, id_column, _ in TABLES:
        connection.execute(text(
            f"SELECT setval(pg_get_serial_sequence('{table_name}', '{id_column}'), "
            f"COALESCE(MAX({id_column}), 1), MAX({id_column}) IS NOT NULL) "
            f"FROM {table_name}"
        ))

print("Done.")
