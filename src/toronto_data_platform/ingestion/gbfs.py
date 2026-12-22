import requests

# menu where "station_information" and "station_status" resides
DISCOVERY_URL = "https://toronto.publicbikesystem.net/customer/gbfs/v2/gbfs.json"

def get_feed_urls():
    menu = fetch_feed(DISCOVERY_URL)

    # english output
    feeds = menu["data"]["en"]["feeds"]

    # return wanted feed by name and url 
    return {feed["name"]: feed["url"] for feed in feeds}

def fetch_feed(url):
    # download one feed
    response = requests.get(url, timeout=10)

    # sto pwith error if download fails
    response.raise_for_status()

    return response.json()