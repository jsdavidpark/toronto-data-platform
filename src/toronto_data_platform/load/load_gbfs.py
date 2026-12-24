from pathlib import Path

import duckdb

WAREHOUSE_PATH = "data/warehouse.duckdb"

# unravel parquets and put them in SQL
LOAD_STATUS = """
    CREATE OR REPLACE TABLE stg_station_status AS
    SELECT
        station_id,
        snapshot_at,
        "Bikes Available" AS bikes_available, 
        "Docks Available" AS docks_available,
        is_renting,
    FROM read_parquet('history/snapshots/*.parquet')
"""

def main():
    # create the data folder if it's missing
    Path("data").mkdir(exist_ok=True)

    with duckdb.connect(WAREHOUSE_PATH) as connection:
        connection.execute(LOAD_STATUS)

        result = connection.execute("SELECT count(*) FROM stg_station_status")
        print("Loaded", result.fetchone()[0], "rows")

if __name__ == "__main__":
    main()
