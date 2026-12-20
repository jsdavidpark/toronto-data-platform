import time

from datetime import datetime

from toronto_data_platform.ingestion.gbfs import main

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
        main(feeds)
    except Exception as error:
        print("This run failed:", error)

    time.sleep(STATUS_EVERY_SECONDS)



