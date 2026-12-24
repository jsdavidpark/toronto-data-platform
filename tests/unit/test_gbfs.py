import pytest
import requests

from toronto_data_platform.ingestion.gbfs import fetch_feed

def test_fetch_feed_api_error(monkeypatch):
    fake_response = requests.Response()
    fake_response.status_code = 500 
    
    monkeypatch.setattr(requests, "get", lambda url, timeout: fake_response)

    # fetch_feed must raise error 
    with pytest.raises(requests.HTTPError):
        fetch_feed("https://fake-url")