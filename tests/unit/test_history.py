import pandas as pd

from toronto_data_platform.dashboard.history import add_station_names

def test_history_gives_longest():
    # station 2 empty longer than station 1
    history = pd.DataFrame({
        "station_id": ["1", "2"],
        "times_empty": [1, 3],
        "minutes_empty": [15, 60],
    })

    # fake live stations
    stations = pd.DataFrame({
        "station_id": ["1", "2"],
        "Station Name": ["King St", "Queen St"],
    })
    table = add_station_names(history, stations)

    # Queen St empty longest, first in list
    assert table["Station Name"].tolist() == ["Queen St", "King St"]

    assert table["Minutes Empty"].tolist() == [60, 15]

