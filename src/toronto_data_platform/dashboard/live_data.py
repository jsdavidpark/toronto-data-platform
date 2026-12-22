import pandas as pd

from toronto_data_platform.ingestion.gbfs import fetch_feed, get_feed_urls

# gitignore data file, hence rebuild data from API fetch
def build_station_table(status_raw, info_raw):
    
    # turn each list into a table (unnest)
    status = pd.DataFrame(status_raw["data"]["stations"])
    info = pd.DataFrame(info_raw["data"]["stations"])

    # keep necessary attributes
    status = status[["station_id","num_bikes_available","num_docks_available","is_renting"]]
    info = info[["station_id", "name", "lat", "lon", "capacity"]]

    # rename attributes
    status = status.rename(columns={
        "num_bikes_available": "Bikes Available",
        "num_docks_available": "Docks Available",
    })
    info = info.rename(columns={
        "name": "Station Name",
        "lat": "Latitude",
        "lon": "Longitude",
        "capacity": "Capacity",
    })

    # <=> SQL JOIN 
    stations = info.merge(status, on = "station_id")

    # keep stations that are open
    is_open = stations["is_renting"].astype(bool)
    stations = stations[is_open]

    # add time of the sanpshot, in Toronto time
    snapshot_at = pd.to_datetime(status_raw["last_updated"], unit="s", utc=True)
    stations["snapshot_at"] = snapshot_at.tz_convert("America/Toronto")

    return stations

def get_live_stations():
    urls = get_feed_urls()

    status_raw = fetch_feed(urls["station_status"])
    info_raw = fetch_feed(urls["station_information"])

    return build_station_table(status_raw, info_raw)
