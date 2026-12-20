import duckdb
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

empty_count = (latest["bikes_available"] == 0).sum()
full_count = (latest["docks_available"] == 0).sum()

col1, col2, col3 = st.columns(3)
col1.metric("Stations open", len(latest))
col2.metric("Empty (0 bikes)", empty_count)
col3.metric("Full (0 docks)", full_count)

st.map(latest, latitude="latitude", longitude="longitude")

st.dataframe(latest.sort_values("bikes_available", ascending=False), hide_index=True,)