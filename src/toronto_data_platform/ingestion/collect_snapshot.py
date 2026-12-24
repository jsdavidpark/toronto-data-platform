from pathlib import Path

from toronto_data_platform.dashboard.live_data import get_live_stations

SNAPSHOT_DIR = Path("history/snapshots")

def save_snapshot(stations, folder=SNAPSHOT_DIR):
    # important attributes 
    snapshot = stations[[
        "station_id",
        "snapshot_at",
        "Bikes Available",
        "Docks Available",
        "is_renting",
    ]]

    # name the file after the snapshot time, each snapshot gets its own file
    snapshot_at = snapshot["snapshot_at"].iloc[0]
    path  = folder / f"{snapshot_at:%Y-%m-%d_%H%M%S}.parquet"

    # create the folder if missing, then save the file
    folder.mkdir(parents=True, exist_ok=True)
    snapshot.to_parquet(path, index=False)

    return path

def main():
    # get every open station, then save them as one file
    stations = get_live_stations()
    path = save_snapshot(stations)
    print("Saved", len(stations), "stations_to", path)

if __name__ == "__main__":
    main()