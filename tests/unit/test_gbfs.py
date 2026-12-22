import pytest
from pathlib import Path
from toronto_data_platform.ingestion.gbfs import build_path

# test for each time and see the conversion from UTC to Toronto time is valid
@pytest.mark.parametrize("timestamp, expected_date", [
    (1797734933, "2026-12-19"), #21:48:00 UTC 
    (1797742799, "2026-12-19"), #23:59:59 UTC
    (1797742800, "2026-12-20"), #00:00:00 UTC
])

def test_build_uses_toronto_date(timestamp, expected_date):
    # convert to toronto time
    path = build_path("station_status", timestamp, base=Path("raw"))

    # check that path created maps to the exact Toronto date folder
    # AssertionError if not true for each timestamp
    assert path == Path(f"raw/station_status/date={expected_date}/{timestamp}.json")




