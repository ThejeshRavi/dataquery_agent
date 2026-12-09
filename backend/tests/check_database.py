
from pathlib import Path

import duckdb


BASE_DIR = Path(__file__).resolve().parents[2]

DATABASE_PATH = BASE_DIR / "data" / "databases" / "datasets.duckdb"


with duckdb.connect(str(DATABASE_PATH), read_only=True) as conn:

    print("\n--- AVAILABLE TABLES ---")

    print(conn.execute("SHOW TABLES").fetchdf())

    print("\n--- DATASET REGISTRY ---")

    print(conn.execute("""
        SELECT * FROM dataset_registry
    """).fetchdf())

    dataset = conn.execute("""
        SELECT table_name
        FROM dataset_registry
        WHERE filename = ?
        ORDER BY created_at DESC
        LIMIT 1
    """, ["sales.csv"]).fetchone()

    if dataset is None:
        raise RuntimeError("Please upload sales.csv first.")

    table_name = dataset[0]

    print("\n--- TABLE SCHEMA ---")

    print(conn.execute(f"""
        DESCRIBE "{table_name}"
    """).fetchdf())

    print("\n--- DATASET PREVIEW ---")

    print(conn.execute(f"""
        SELECT * FROM "{table_name}"
        LIMIT 5
    """).fetchdf())

    print("\n--- TOTAL REVENUE ---")

    print(conn.execute(f"""
        SELECT SUM(revenue) AS total_revenue
        FROM "{table_name}"
    """).fetchdf())

    print("\n--- REVENUE BY REGION ---")

    print(conn.execute(f"""
        SELECT
            region,
            SUM(revenue) AS total_revenue
        FROM "{table_name}"
        GROUP BY region
        ORDER BY total_revenue DESC
    """).fetchdf())

    print("\nDatabase verification completed.")
