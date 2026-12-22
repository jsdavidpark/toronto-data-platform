import duckdb

WAREHOUSE_PATH = "data/warehouse.duckdb" 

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
    with duckdb.connect(WAREHOUSE_PATH) as connection:
        connection.execute(BUILD_STATION_SUMMARY)

        result = connection.sql("""
            SELECT *
            FROM station_summary 
            ORDER BY minutes_empty DESC, station_id
            LIMIT 5
        """)

        print(result)

if __name__== "__main__":
    main()