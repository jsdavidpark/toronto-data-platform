import pandas as pd

SUMMARY_URL = "https://raw.githubusercontent.com/jsdavidpark/toronto-data-platform/data/station_summary.parquet"

def get_station_history():
    return pd.read_parquet(SUMMARY_URL)

def add_station_names(history, stations):
    names = stations[["station_id", "Station Name"]]

    table = history.merge(names, on="station_id")

    table = table.rename(columns={
        "times_empty": "Times Empty",
        "minutes_empty": "Minutes Empty",
    })

    table = table.sort_values("Minutes Empty", ascending=False)

    return table[["Station Name", "Times Empty", "Minutes Empty"]]

