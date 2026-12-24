import duckdb
from pathlib import Path

WAREHOUSE_PATH = "data/warehouse.duckdb" 

# from DuckDB table, compute times empty and hours empty


BUILD_STATION_SUMMARY = """
    CREATE OR REPLACE TABLE station_summary AS 
    SELECT 
        station_id,

        -- how many periods where it was empty
        count(*) AS times_empty,

        round(sum(epoch(time_empty)) / 60) AS minutes_empty

    FROM empty_periods
    GROUP BY station_id
"""

def main():
    #create the history folder if missing
    Path("history").mkdir(exist_ok=True)

    with duckdb.connect(WAREHOUSE_PATH) as connection:
        connection.execute(BUILD_STATION_SUMMARY)

        connection.execute("COPY station_summary TO 'history/station_summary.parquet'")

        result = connection.sql("""
            SELECT *
            FROM station_summary 
            ORDER BY minutes_empty DESC, station_id
            LIMIT 5
        """)

        print(result)

if __name__== "__main__":
    main()