from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app
from database import Base, get_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    def override():
        with factory() as session:
            yield session
    app.dependency_overrides[get_db] = override
    yield
    app.dependency_overrides.clear()
    engine.dispose()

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
    assert client.get(path).json()["status"] == "resolved"

def test_invalid_ticket():
    assert client.post("/tickets", json={"title": "", "description": "Demo"}).status_code == 422

def test_missing_ticket():
    assert client.get("/tickets/" + str(uuid4())).status_code == 404

def test_invalid_status():
    ticket = client.post("/tickets", json={"title": "Demo", "description": "Demo"}).json()
    assert client.patch("/tickets/" + ticket["id"], json={"status": "invalid"}).status_code == 422
