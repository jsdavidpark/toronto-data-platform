import time
import duckdb

from toronto_data_platform.ingestion.gbfs import build_path, save_raw
from toronto_data_platform.load.load_gbfs import main

# fake station_status for test
def make_status(timestamp):
    stations = []
    for station_id in ["1","2","3"]:
        stations.append({
            "station_id": station_id,
            "num_bikes_available": 5,
            "num_bikes_disabled": 0,
            "num_docks_available": 10,
            "num_docks_disabled": 0,
            "is_renting": True,
            "is_returning": True,
            "status": "IN_SERVICE",
            "last_reported": timestamp,
        })
    return {"last_updated": timestamp, "data": {"stations": stations}}

# fake station_information for test
def make_info(timestamp):
    station = {
        "station_id": "1",
        "name": "King St",
        "lat": 43.6,
        "lon": -79.3,
        "capacity": 15,
        "physical_configuration": "REGULAR",
        "groups": ["Downtown"],
    }
    return {"last_updated": timestamp, "data": {"stations": [station]}}

def count_status_rows():
    with duckdb.connect("data/warehouse.duckdb") as connection:
        return connection.execute("SELECT count(*) FROM stg_station_status").fetchone()[0]

def test_load_for_no_dupes_(tmp_path, monkeypatch):
    # work in a temporary folder 
    monkeypatch.chdir(tmp_path)

    # save 2 fake status files and 1 fake info file
    now = int(time.time())
    a_min_ago = now - 60

    save_raw(make_status(a_min_ago), build_path("station_status", a_min_ago))
    save_raw(make_status(now), build_path("station_status", now))

    save_raw(make_info(now), build_path("station_information", now))
    # first load: 2 files x 3 stations = 6 rows
    main() 
    assert count_status_rows() == 6    

    # second load: still should be 6 rows
    main()
    assert count_status_rows() == 6 
