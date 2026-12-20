import duckdb

BUILD_EMPTY_PERIODS = """
    CREATE OR REPLACE TABLE empty_periods AS
    
    -- first, mark each row as empty or not
    WITH marked AS (
        SELECT
            station_id,
            snapshot_at,
            (bikes_available = 0 AND is_renting) AS is_empty
        FROM stg_station_status
    ),

    -- look at the previous minute for the same station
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
    periods AS (
        SELECT
            station_id,
            period_number,
            min(snapshot_at) AS empty_since,
            max(snapshot_at) AS empty_until,
            max(snapshot_at) - min(snapshot_at) AS time_empty
        FROM numbered
        WHERE is_empty
        GROUP BY station_id, period_number
    )

    -- the table keeps everything, readers decide what to show
    SELECT
        info.station_name,
        periods.station_id,
        periods.empty_since,
        periods.empty_until,
        periods.time_empty
    FROM periods
    JOIN stg_station_information AS info USING (station_id)
"""

def main():
    connection = duckdb.connect("data/warehouse.duckdb")
    print(connection.sql(BUILD_EMPTY_PERIODS))
    connection.close()

if __name__ == "__main__":
    main()