from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from main import app, tickets

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset():
    tickets.clear()
    yield
    tickets.clear()

def test_health():
    assert client.get("/health").json() == {"status": "ok"}

def test_ticket_lifecycle():
    response = client.post("/tickets", json={"title": "Login error", "description": "Demo account cannot log in"})
    assert response.status_code == 201
    ticket = response.json()
    path = "/tickets/" + ticket["id"]
    assert client.get(path).json() == ticket
    assert client.get("/tickets").json() == [ticket]
    assert client.patch(path, json={"status": "resolved"}).json()["status"] == "resolved"

def test_invalid_ticket():
    assert client.post("/tickets", json={"title": "", "description": "Demo"}).status_code == 422

def test_missing_ticket():
    assert client.get("/tickets/" + str(uuid4())).status_code == 404

def test_invalid_status():
    ticket = client.post("/tickets", json={"title": "Demo", "description": "Demo"}).json()
    assert client.patch("/tickets/" + ticket["id"], json={"status": "invalid"}).status_code == 422
