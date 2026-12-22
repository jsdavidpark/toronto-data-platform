from datetime import timedelta

import duckdb

from toronto_data_platform.load.empty_periods import main

def test_finds_two_empty_periods(tmp_path, monkeypatch):
    # create temporary data folder
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").mkdir()
    
    with duckdb.connect("data/warehouse.duckdb") as connection:
        connection.execute("""
            CREATE TABLE stg_station_information AS
            SELECT '1' AS station_id, 'King St' AS station_name
        """)

        connection.execute("""
            CREATE TABLE stg_station_status (
                station_id VARCHAR,
                snapshot_at TIMESTAMP,
                bikes_available INTEGER,
                is_renting BOOLEAN
            )
        """)

        connection.execute("""
            INSERT INTO stg_station_status VALUES
                -- '1' -> station_id, 'date' -> snapshot_at, '3' -> bikes_available, 'bool' -> 'is_renting'
                ('1', '2026-12-19 10:00', 3, true),
                ('1', '2026-12-19 10:01', 0, true),
                ('1', '2026-12-19 10:05', 0, true),
                ('1', '2026-12-19 10:06', 2, true),
                ('1', '2026-12-19 10:07', 0, true)
        """)

        main()

        with duckdb.connect("data/warehouse.duckdb") as connection:
            result = connection.execute("SELECT time_empty FROM empty_periods ORDER BY empty_since")
            rows = result.fetchall()

            assert len(rows) == 2

            # hard coded, first lasts 4 real minutes
            assert rows[0][0] == timedelta(minutes=4)

            assert rows[1][0] == timedelta(minutes=0)

