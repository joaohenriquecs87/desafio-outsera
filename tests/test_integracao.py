from fastapi.testclient import TestClient
from src import main

def test_endpoint_return_structure():
    with TestClient(main.app) as client:
        resp = client.get("/interval-winners")
        assert resp.status_code == 200
        data = resp.json()
        assert "min" in data and "max" in data
        assert isinstance(data["min"], list)
        assert isinstance(data["max"], list)

        if data["min"]:
            item = data["min"][0]
            assert isinstance(item["interval"], int)
            assert isinstance(item["producer"], str)
            assert isinstance(item["previousWin"], int)
            assert isinstance(item["followingWin"], int)
        
        if data["max"]:
            item = data["max"][0]
            assert isinstance(item["interval"], int)
            assert isinstance(item["producer"], str)
            assert isinstance(item["previousWin"], int)
            assert isinstance(item["followingWin"], int)
                    