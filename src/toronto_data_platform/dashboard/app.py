import duckdb
import pydeck as pdk
import streamlit as st

st.title("Toronto Bike Share: Live Stations")


try:
    with duckdb.connect("data/warehouse.duckdb", read_only = True) as connection:    
        latest = connection.sql("""
            SELECT
                info.station_name,
                info.latitude,
                info.longitude,
                info.capacity,
                status.bikes_available,
                status.docks_available,
                status.snapshot_at
            FROM stg_station_status AS status
            JOIN stg_station_information AS info USING (station_id)
            WHERE status.snapshot_at = (SELECT max(snapshot_at) FROM stg_station_status)
            AND status.is_renting
        """).df() # .df() turns the result into streamlit interpretable table
except duckdb.IOException:
    st.warning("The warehouse is updating. Refresh in a few seconds.")
    st.stop()

# list of empty and full counts for every station
empty_count = (latest["bikes_available"] == 0).sum()
full_count = (latest["docks_available"] == 0).sum()

# text output layout
col1, col2, col3 = st.columns(3)
col1.metric("Stations open", len(latest))
col2.metric("Empty (0 bikes)", empty_count)
col3.metric("Full (0 docks)", full_count)

# check freshness: stale data should be visible, not silent
st.caption(f"Data as of {latest['snapshot_at'].max():%Y-%m-%d %H:%M}")

# choosing colours for each case: (green=>bikes available; red=> no bikes; yellow=>full stations)
def station_colour(row):
    if row["bikes_available"] == 0: # empty
        return [220, 38, 38, 200]
    if row["docks_available"] == 0: # full
        return [245, 158, 11, 200] 
    return [22, 163, 74, 200]


latest["colour"] = latest.apply(station_colour, axis=1)

# map specification for colour and marker rescale
layer = pdk.Layer(
    "ScatterplotLayer",
    data=latest,
    get_position=["longitude", "latitude"],
    get_fill_color="colour",
    get_radius=25,
    radius_min_pixels=3,
    radius_max_pixels=10, 
    pickable=True # enable hover, for specific bike racks and see specs
)

view = pdk.ViewState(latitude=43.66, longitude=-79.39, zoom=11)

# store station name, bikes available, and docks_available
st.pydeck_chart(pdk.Deck(
    layers=[layer],
    initial_view_state=view,
    tooltip={"text": "{station_name}\nBikes: {bikes_available}\nDocks: {docks_available}"},
))

# most bikes at the top; colour is for the map only
st.dataframe(
    latest.drop(columns="colour").sort_values("bikes_available", ascending=False),
    hide_index=True,
)