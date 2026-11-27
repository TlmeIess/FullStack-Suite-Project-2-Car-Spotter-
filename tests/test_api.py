from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend import models
from backend.main import app
from backend.database import Base, get_db


@pytest.fixture
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


@pytest.fixture
def sighting_data():
    return {
        "make": "Porsche",
        "model": "911 GT3 RS",
        "year": 2024,
        "color": "Blue",
        "location": "Chattanooga, TN",
        "date_spotted": date(2026, 11, 22).isoformat(),
        "notes": "Parked downtown",
    }


def test_create_sighting(client, sighting_data):
    response = client.post("/sightings", json=sighting_data)

    assert response.status_code == 201
    assert response.json() == {"id": 1, **sighting_data}


def test_read_all_sightings(client, sighting_data):
    client.post("/sightings", json=sighting_data)

    response = client.get("/sightings")

    assert response.status_code == 200
    assert response.json() == [{"id": 1, **sighting_data}]


def test_read_one_sighting(client, sighting_data):
    created = client.post("/sightings", json=sighting_data).json()

    response = client.get(f"/sightings/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_update_sighting(client, sighting_data):
    created = client.post("/sightings", json=sighting_data).json()
    updated_data = {**sighting_data, "color": "Silver"}

    response = client.put(f"/sightings/{created['id']}", json=updated_data)

    assert response.status_code == 200
    assert response.json() == {"id": created["id"], **updated_data}


def test_delete_sighting(client, sighting_data):
    created = client.post("/sightings", json=sighting_data).json()

    response = client.delete(f"/sightings/{created['id']}")

    assert response.status_code == 204
    assert client.get(f"/sightings/{created['id']}").status_code == 404


def test_create_sighting_rejects_blank_make(client, sighting_data):
    sighting_data["make"] = "  "

    response = client.post("/sightings", json=sighting_data)

    assert response.status_code == 422
