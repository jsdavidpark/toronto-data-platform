import time

from datetime import datetime

from toronto_data_platform.ingestion.gbfs import main as extract
from toronto_data_platform.load.load_gbfs import main as load
from toronto_data_platform.load.empty_periods import main as build_empty_periods

# import status every 60 seconds
STATUS_EVERY_SECONDS = 60

# import information every hour (doesn't change much)
INFO_EVERY_SECONDS = 60 * 60 

last_info_saved = 0

while True:
    now = time.time()
    print(f"--- {datetime.now():%H:%M:%S} ---")

    feeds = ["station_status"]

    seconds_since_info = now - last_info_saved
    if seconds_since_info  >= INFO_EVERY_SECONDS:
        feeds.append("station_information")
        last_info_saved = now

    try:
        extract(feeds)
    except Exception as error:
        print("Extract failed:", error)

    try:
        load()
        build_empty_periods()
    except Exception as error:
        print("Load failed (next run will catch up):", error)
 
    time.sleep(max(0,STATUS_EVERY_SECONDS - (time.time() - now)))



