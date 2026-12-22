import pydeck as pdk
import requests
import streamlit as st

from toronto_data_platform.dashboard.live_data import get_live_stations

# keep the result for 60 seconds after the call, so visitors share one fetch
@st.cache_data(ttl=60)
def load_stations():
    return get_live_stations()

# choosing colours for each case: (green=>bikes available; red=> no bikes; yellow=>full stations)
def station_colour(row):
    # red: no bike
    if row["Bikes Available"] == 0: # empty
        return [220, 38, 38, 200]
    # yellow: no docks
    if row["Docks Available"] == 0: # full
        return [245, 158, 11, 200] 
    # green: bikes available and free docks
    return [22, 163, 74, 200]

st.title("Toronto Bike Share: Live Stations")

try: 
    latest = load_stations()
except requests.RequestException: 
    # API fail
    st.warning("Bike Share data is unavailable right now. Try again in a minute.")
    st.stop()

empty_count = (latest["Bikes Available"] == 0).sum()
full_count = (latest["Docks Available"] == 0).sum()

# show the three numbers side by side
col1, col2, col3 = st.columns(3)
col1.metric("Stations open", len(latest))
col2.metric("Empty (0 bikes)", empty_count)
col3.metric("Full (0 docks)", full_count)

# check freshness: stale data should be visible, not silent
st.caption(f"Data as of {latest['snapshot_at'].max():%Y-%m-%d %H:%M} (Eastern Time)")

map_data = latest[["Station Name", "Latitude", "Longitude", "Bikes Available", "Docks Available"]].copy()
map_data["colour"] = map_data.apply(station_colour, axis=1)

# map specification for colour and marker rescale
layer = pdk.Layer(
    "ScatterplotLayer",
    data=map_data,
    get_position=["Longitude", "Latitude"],
    get_fill_color="colour",
    get_radius=25,
    radius_min_pixels=3,
    radius_max_pixels=10, 
    pickable=True # enable hover, for specific bike racks and see specs
)

view = pdk.ViewState(latitude=43.66, longitude=-79.39, zoom=11)

# store station name, bikes available, and Docks Available
st.pydeck_chart(pdk.Deck(
    layers=[layer],
    initial_view_state=view,
    tooltip={"text": "{Station Name}\nBikes: {Bikes Available}\nDocks: {Docks Available}"},
))

table = latest[["Station Name", "Bikes Available", "Docks Available", "Capacity"]]
table = table.sort_values("Bikes Available", ascending=False)

st.dataframe(table, hide_index=True)


