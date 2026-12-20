from pathlib import Path
import json
from datetime import datetime
from zoneinfo import ZoneInfo
import requests

# menu where "station_information" and "station_status" resides
DISCOVERY_URL = "https://toronto.publicbikesystem.net/customer/gbfs/v2/gbfs.json"
FEEDS = ["station_information", "station_status"]
RAW_DIR = Path("data/raw/gbfs")
TORONTO = ZoneInfo("America/Toronto")

def get_feed_urls():
    # download the menu and return {feed_name: url} for English feed
    response = requests.get(DISCOVERY_URL, timeout=10)
    response.raise_for_status()
    feeds = response.json()["data"]["en"]["feeds"]
    return {f["name"]: f["url"] for f in feeds}

# download each feed and return it as a Python dict.
def fetch_feed(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    
    return response.json()

# base defaults to RAW_DIR  if not given
def build_path(feed, last_updated, base=RAW_DIR):
    day = datetime.fromtimestamp(last_updated, TORONTO).date()
    return base / feed / f"date={day}" / f"{last_updated}.json"

# save JSON, but never overwrite an existing file.
def save_raw(payload, path):
    if path.exists():
        # already saved
        return False
    # create missing folders
    path.parent.mkdir(parents=True, exist_ok=True) 
    
    path.write_text(json.dumps(payload))
    return True

def main(feeds=FEEDS):
    result = ""

    urls = get_feed_urls()
    # for each of our two feeds 
    for feed in feeds:
        payload = fetch_feed(urls[feed])
        path = build_path(feed, payload["last_updated"])
        
        # save it; record what happened
        result = "written" if save_raw(payload, path) else "skipped"
        print(feed, result, path)

if __name__ == "__main__":
    main()