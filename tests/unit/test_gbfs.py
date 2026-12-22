import pytest
import json
import requests
from pathlib import Path
from toronto_data_platform.ingestion.gbfs import build_path, save_raw, fetch_feed


# test for each time and see the conversion from UTC to Toronto time is valid
@pytest.mark.parametrize("timestamp, expected_date", [
    (1797734933, "2026-12-19"), #21:48:00 UTC 
    (1797742799, "2026-12-19"), #23:59:59 UTC
    (1797742800, "2026-12-20"), #00:00:00 UTC
])

# build_path test
def test_build_uses_toronto_date(timestamp, expected_date):
    # convert to toronto time
    path = build_path("station_status", timestamp, base=Path("raw"))

    # check that path created maps to the exact Toronto date folder
    # AssertionError if not true for each timestamp
    assert path == Path(f"raw/station_status/date={expected_date}/{timestamp}.json")

# save_raw test
def test_save_raw_overwrite(tmp_path):
    path = tmp_path / "station_status" / "123.json"
    
    # "data": {
    #   "stations": [
    #       {"station_id": "7000", "num_bikes_available": 5,}
    #   ]
    assert save_raw({"bikes": 5}, path) is True

    # check that overwrite doesn't happen on the same path
    assert save_raw({"bikes": 99}, path) is False

    assert json.loads(path.read_text()) == {"bikes": 5}
                    
# fetch_feed test
def test_fetch_feed_api_error(monkeypatch):
    # create fake error response
    fake_error_flag = requests.Response()
    fake_error_flag.status_code = 500

    # check that our API reqeust 
    monkeypatch.setattr(requests, "get", lambda url, timeout: fake_error_flag)

    with pytest.raises(requests.HTTPError):
        fetch_feed("https://fake-url")
    
