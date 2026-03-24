import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from core.database import get_db
from main import app
from models.base import Base


@pytest.fixture(autouse=True)
def isolated_test_database():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        yield
    finally:
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_phase1_projects_create_endpoint_returns_project_payload():
    with TestClient(app) as client:
        response = client.post("/api/v1/projects", json={"name": "Demo"})
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert body["data"]["name"] == "Demo"
        assert body["data"]["status"] == "pending"


def test_phase1_projects_list_endpoint_applies_pagination():
    with TestClient(app) as client:
        created_ids = []
        for index in range(3):
            response = client.post("/api/v1/projects", json={"name": f"Paged-{index}"})
            assert response.status_code == 200
            created_ids.append(response.json()["data"]["id"])

        response = client.get("/api/v1/projects?page=1&page_size=2")
        assert response.status_code == 200
        body = response.json()

        assert body["success"] is True
        assert body["data"]["page"] == 1
        assert body["data"]["page_size"] == 2
        assert body["data"]["total"] >= 3
        assert len(body["data"]["items"]) == 2

        returned_ids = {item["id"] for item in body["data"]["items"]}
        assert returned_ids.issubset(set(created_ids))

        response_page_2 = client.get("/api/v1/projects?page=2&page_size=2")
        assert response_page_2.status_code == 200
        body_page_2 = response_page_2.json()
        ids_page_2 = {item["id"] for item in body_page_2["data"]["items"]}

        assert ids_page_2
        assert returned_ids.isdisjoint(ids_page_2)


def test_phase1_routers_are_mounted_and_reachable():
    with TestClient(app) as client:
        phase1_paths = [
            "/api/v1/ingestion",
            "/api/v1/media",
            "/api/v1/transcript",
            "/api/v1/intelligence",
            "/api/v1/creative",
            "/api/v1/editing",
            "/api/v1/jobs",
            "/api/v1/ws",
        ]

        for path in phase1_paths:
            response = client.get(path)
            assert response.status_code == 200
            body = response.json()
            assert body["success"] is True
            assert body["data"]["status"] == "ready"
