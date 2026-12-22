import duckdb
import pandas as pd

from toronto_data_platform.ingestion.collect_snapshot import save_snapshot
from toronto_data_platform.load.load_gbfs import main

def make_stations(time):
    # fake sanpshot with 3 stations written in pandas
    return pd.DataFrame({
        "station_id": ["1", "2", "3"],
        "snapshot_at": pd.Timestamp(time, tz="America/Toronto"),
        "Bikes Available": [5, 0, 8],
        "Docks Available": [10, 15, 7],
        "is_renting": [True, True, True]       
    })

def count_status_rows():
    with duckdb.connect("data/warehouse.duckdb") as connection:
        result = connection.execute("SELECT count(*) FROM stg_station_status")
        return result.fetchone()[0]

def test_load_twice_no_dupes(tmp_path, monkeypatch):
    # temporary path to not overwrite
    monkeypatch.chdir(tmp_path)

    save_snapshot(make_stations("2026-12-22 15:00"))
    save_snapshot(make_stations("2026-12-22 15:15"))

    # first load 2 snapshot x 3 stations = 6 rows
    main()
    assert count_status_rows() == 6

    # second load still 6 not 12
    main()
    assert count_status_rows() == 6




