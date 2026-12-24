import pandas as pd

SUMMARY_URL = "https://raw.githubusercontent.com/jsdavidpark/toronto-data-platform/data/station_summary.parquet"

# read the station summary that the scheduled job saved
def get_station_history():
    return pd.read_parquet(SUMMARY_URL)

# add station names to the history, longest empty first
def add_station_names(history, stations):
    names = stations[["station_id", "Station Name"]]

    # match each history row to its station name
    table = history.merge(names, on="station_id")

    # use readable column names
    table = table.rename(columns={
        "times_empty": "Times Empty",
        "minutes_empty": "Minutes Empty",
    })

    # put the station with most empty minutes first
    table = table.sort_values("Minutes Empty", ascending=False)
    return table[["Station Name", "Times Empty", "Minutes Empty"]]

