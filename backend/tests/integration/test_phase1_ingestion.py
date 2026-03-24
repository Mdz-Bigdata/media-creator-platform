import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from core.database import get_db
from main import app
from models.base import Base
from models.project import Project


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


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def db_session():
    override = app.dependency_overrides[get_db]
    generator = override()
    session = next(generator)
    try:
        yield session
    finally:
        try:
            next(generator)
        except StopIteration:
            pass


@pytest.fixture
def project(db_session):
    project = Project(id="proj_1", name="Integration Test Project")
    db_session.add(project)
    db_session.commit()
    return project


def test_douyin_import_returns_job_and_known_not_enabled_failure(client, project):
    response = client.post(
        "/api/v1/ingestion/import-url",
        json={
            "project_id": "proj_1",
            "platform": "douyin",
            "url": "https://www.douyin.com/video/123",
        },
    )
    assert response.status_code == 200
    body = response.json()["data"]
    assert body["job_id"]


def test_job_endpoint_exposes_source_not_enabled_error_for_douyin(client, project):
    response = client.post(
        "/api/v1/ingestion/import-url",
        json={
            "project_id": "proj_1",
            "platform": "douyin",
            "url": "https://www.douyin.com/video/123",
        },
    )
    job_id = response.json()["data"]["job_id"]
    job_response = client.get(f"/api/v1/jobs/{job_id}")
    assert job_response.json()["data"]["error"]["code"] == "SOURCE_NOT_ENABLED"


def test_import_url_returns_404_for_missing_project(client):
    response = client.post(
        "/api/v1/ingestion/import-url",
        json={
            "project_id": "missing_project",
            "platform": "douyin",
            "url": "https://www.douyin.com/video/123",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found: missing_project"


def test_import_url_returns_400_for_unsupported_platform(client, project):
    response = client.post(
        "/api/v1/ingestion/import-url",
        json={
            "project_id": "proj_1",
            "platform": "unsupported",
            "url": "https://example.com/video/123",
        },
    )

    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "Unsupported platform for import-url. Allowed platforms: youtube, bilibili, douyin"
    )


def test_import_url_rejects_local_platform(client, project):
    response = client.post(
        "/api/v1/ingestion/import-url",
        json={
            "project_id": "proj_1",
            "platform": "local",
            "url": "/etc/passwd",
        },
    )

    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "Unsupported platform for import-url. Allowed platforms: youtube, bilibili, douyin"
    )
