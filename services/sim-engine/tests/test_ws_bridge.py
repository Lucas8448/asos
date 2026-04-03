import pytest
from starlette.testclient import TestClient
from src.main import app
from src.api.ws import MAX_CONNECTIONS

def test_ws_connect_and_receive_snapshot():
    client = TestClient(app)
    with client.websocket_connect("/ws/sim") as ws:
        data = ws.receive_json()
        assert data["type"] == "snapshot"
        assert "tick" in data
        assert "assets" in data