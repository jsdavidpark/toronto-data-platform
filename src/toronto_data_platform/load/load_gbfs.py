import duckdb
from datetime import date, timedelta
from pathlib import Path

# relational database path
WAREHOUSE_PATH = "data/warehouse.duckdb"

STATUS_DIR = "data/raw/gbfs/station_status"

# station_status table
# sequential SQL instructions to load a day's worth of relevant data to database
STATUS_SELECT = """
    SELECT
        to_timestamp(file.last_updated)     AS snapshot_at,
        station.station_id                  AS station_id,
        station.num_bikes_available         AS bikes_available,
        station.num_bikes_disabled          AS bikes_disabled,
        station.num_docks_available         AS docks_available,
        station.num_docks_disabled          AS docks_disabled,
        station.is_renting                  AS is_renting,
        station.is_returning                AS is_returning,
        station.status                      AS status,
        to_timestamp(station.last_reported) AS last_reported_at,
    FROM read_json_auto('{files}')  AS file,
        unnest(file.data.stations) AS rows(station)
"""

# station_information table
# sequential SQL instructions to create relevant database
LOAD_INFO = """
    CREATE OR REPLACE TABLE stg_station_information AS
    SELECT
        station.station_id                  AS station_id,
        trim(station.name)                  AS station_name,
        station.lat                         AS latitude,
        station.lon                         AS longitude,
        station.capacity                    AS capacity,
        station.physical_configuration      AS station_type,
        station.groups                      AS area_groups,
    FROM read_json_auto('data/raw/gbfs/station_information/**/*.json') AS file,
        unnest(file.data.stations) AS rows(station)
        
    QUALIFY row_number() OVER (
        PARTITION BY station.station_id
        ORDER BY file.last_updated DESC
    ) = 1
"""

def main():
    connection = duckdb.connect(WAREHOUSE_PATH)

    # so snapshot_at date matches the dates of raw json files
    connection.execute("SET TimeZone = 'America/Toronto'")

    # first run only, build from every file
    connection.execute("CREATE TABLE IF NOT EXISTS stg_station_status AS " + STATUS_SELECT.format(files=f"{STATUS_DIR}/**/*.json"))

    # for every run deletes the day's rows 
    for day in [date.today() - timedelta(days=1), date.today()]:
        folder = f"{STATUS_DIR}/date={day}"
        if not Path(folder).exists():
            continue

        # delete + insert 
        connection.execute("BEGIN")
        connection.execute("DELETE FROM stg_station_status WHERE snapshot_at::date = ?", [day])
        connection.execute("INSERT INTO stg_station_status " + STATUS_SELECT.format(files=f"{folder}/*.json"))
        connection.execute("COMMIT")

    connection.execute(LOAD_INFO)

    print(connection.sql("SELECT count(*) AS status_rows FROM stg_station_status"))
    print(connection.sql("SELECT count(*) AS stations FROM stg_station_information"))

    connection.close()

if __name__ == "__main__":
    main()


