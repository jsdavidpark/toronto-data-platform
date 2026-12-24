import duckdb

WAREHOUSE_PATH = "data/warehouse.duckdb"

BUILD_EMPTY_PERIODS = """
    CREATE OR REPLACE TABLE empty_periods AS
    
    -- first, create table and add is_empty attribute
    WITH marked AS (
        SELECT
            station_id,
            snapshot_at,
            (bikes_available = 0 AND is_renting) AS is_empty
        FROM stg_station_status
    ),

    -- look at the previous snapshot for the same station
    with_previous AS (
        SELECT
            *,
            lag(is_empty, 1, false) OVER (
                PARTITION BY station_id
                ORDER BY snapshot_at
            ) AS was_empty_before
        FROM marked
    ),

    -- a period starts when it's empty now but wasn't the minute before
    period_starts AS (
        SELECT
            *,
            is_empty AND NOT was_empty_before AS is_period_start
        FROM with_previous
    ),

    -- give each empty period an ID number: 1, 2, 3...
    numbered AS (
        SELECT
            *,
            count_if(is_period_start) OVER (
                PARTITION BY station_id
                ORDER BY snapshot_at
            ) AS period_number
        FROM period_starts
    ),

    -- one row per period, with its start time and length
    SELECT
        station_id,
        min(snapshot_at) AS empty_since,
        max(snapshot_at) AS empty_until,
        max(snapshot_at) - min(snapshot_at) AS time_empty
    FROM numbered
    WHERE is_empty
    GROUP BY station_id, period_number
"""

def main():
    with duckdb.connect(WAREHOUSE_PATH) as connection:
        connection.execute(BUILD_EMPTY_PERIODS)

        # count the empty periods
        result = connection.execute("SELECT count(*) FROM empty_periods")
        print("Found", result.fetchone()[0], "empty_periods")

if __name__ == "__main__":
    main()