import duckdb

# get recommendations for each attribute data type
for feed in ["station_information", "station_status"]:
    # printing recommendations at the terminal
    print(f"\n=== {feed} ===")
    
    query = f"""
        DESCRIBE
        SELECT unnest(data.stations, recursive := true)
        FROM 'data/sample/{feed}.json'
    """
    print(duckdb.sql(query))