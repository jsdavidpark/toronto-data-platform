from toronto_data_platform.dashboard.live_data import build_station_table

def test_build_station_table():
    # stations_status.json instance
    status_raw = {
        "last_updated": 1797734933,
        "data": {
            "stations": [
                {"station_id": "1", "num_bikes_available": 5, 
                "num_docks_available": 10, "is_renting": True},
                {"stations_id": "2", "num_bikes_available": 0, 
                "num_docks_available": 15, "is_renting": False},
            ]
        },
    }

    info_raw  = {
        "data": {
            "stations": [
                {"station_id": "1", "name": "King St", 
                "lat": 43.6, "lon": -79.3, "capacity": 15},
                {"station_id": "2", "name": "Queen St", 
                "lat": 43.7, "lon": -79.4, "capacity": 15}
            ]
        },
    }

    stations = build_station_table(status_raw, info_raw)

    # only open stations are kept
    assert len(stations) == 1

    station = stations.iloc[0]
    assert station["Station Name"] == "King St"
    assert station["Bikes Available"] == 5

    assert str(station["snapshot_at"]) == "2026-12-19 21:48:53-05:00"