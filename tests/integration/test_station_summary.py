import duckdb

from toronto_data_platform.load.station_summary import main

def test_summary_add_each_station(tmp_path, monkeypatch):
    # work in a temp folder, real warehosue isn't affected
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").mkdir()

    # fake input
    with duckdb.connect("data/warehouse.duckdb") as connection:
        connection.execute("""
            CREATE TABLE empty_periods AS 
            SELECT * FROM (VALUES
                ('1', INTERVAL 15 MINUTE),
                ('1', INTERVAL 30 MINUTE),
                ('2', INTERVAL 10 MINUTE)
            ) AS periods(station_id, time_empty)
        """)

    main()

    # read the summary back
    with duckdb.connect("data/warehouse.duckdb") as connection:
        result = connection.execute("SELECT * FROM station_summary ORDER BY station_id")
        rows = result.fetchall()

    # each row: stations, times empty, total minutes empty
    assert rows == [
        ("1", 2, 45),
        ("2", 1, 10),
    ]


