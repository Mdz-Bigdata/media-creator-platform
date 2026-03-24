from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.v1 import phase1_editing as phase1_editing_api
from core.database import get_db
from main import app
from models.base import Base
from models.insight import Insight
from models.media_asset import MediaAsset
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
def seeded_project_and_media(db_session):
    project = Project(id="proj_phase1_workflow", name="Phase 1 Workflow Project")
    db_session.add(project)

    media_asset = MediaAsset(
        id="media_phase1_workflow",
        project_id=project.id,
        metadata_json={"source": "test"},
    )
    db_session.add(media_asset)

    insight = Insight(
        id="insight_phase1_workflow",
        project_id=project.id,
        summary="Core insight for copywriting",
        metadata_json={"type": "summary"},
    )
    db_session.add(insight)

    db_session.commit()

    return SimpleNamespace(
        project_id=project.id,
        media_asset_id=media_asset.id,
        insight_id=insight.id,
    )


def test_copywriting_endpoint_returns_post_execution_job_status(client, seeded_project_and_media):
    response = client.post(
        f"/api/v1/projects/{seeded_project_and_media.project_id}/creative/copywriting",
        json={"insight_id": seeded_project_and_media.insight_id},
    )
    assert response.status_code == 200

    payload = response.json()["data"]
    assert payload["job_id"]
    assert payload["status"] == "success"
    assert payload["status_url"] == f"/api/v1/jobs/{payload['job_id']}"


def test_copywriting_job_persists_artifact_after_worker_path(client, seeded_project_and_media):
    response = client.post(
        f"/api/v1/projects/{seeded_project_and_media.project_id}/creative/copywriting",
        json={"insight_id": seeded_project_and_media.insight_id},
    )
    job_id = response.json()["data"]["job_id"]

    job_response = client.get(f"/api/v1/jobs/{job_id}")
    assert job_response.status_code == 200
    job_payload = job_response.json()["data"]
    assert job_payload["status"] == "success"
    assert job_payload["output"]["artifact_id"]


def test_jobs_lookup_returns_404_for_missing_job(client):
    response = client.get("/api/v1/jobs/missing-job-id")
    assert response.status_code == 404
    assert response.json()["detail"] == "Job not found"


def test_editing_session_returns_post_execution_job_status(client, seeded_project_and_media):
    response = client.post(f"/api/v1/editing/projects/{seeded_project_and_media.project_id}/session")
    assert response.status_code == 200

    payload = response.json()["data"]
    assert payload["job_id"]
    assert payload["status"] == "success"
    assert payload["status_url"] == f"/api/v1/jobs/{payload['job_id']}"


def test_editing_export_route_reachable_and_returns_envelope(client, seeded_project_and_media):
    session_response = client.post(f"/api/v1/editing/projects/{seeded_project_and_media.project_id}/session")
    session_job_id = session_response.json()["data"]["job_id"]

    session_job_before_export = client.get(f"/api/v1/jobs/{session_job_id}")
    assert session_job_before_export.status_code == 200
    edit_session_id = session_job_before_export.json()["data"]["output"]["edit_session_id"]

    export_response = client.post(
        f"/api/v1/editing/projects/{seeded_project_and_media.project_id}/export/{session_job_id}"
    )
    assert export_response.status_code == 200

    body = export_response.json()
    assert body["success"] is True
    assert body["error"] is None
    assert body["data"]["job_id"] != session_job_id
    assert body["data"]["project_id"] == seeded_project_and_media.project_id
    assert "status" in body["data"]

    session_job_after_export = client.get(f"/api/v1/jobs/{session_job_id}")
    assert session_job_after_export.status_code == 200
    session_job_payload = session_job_after_export.json()["data"]
    assert session_job_payload["output"]["edit_session_id"] == edit_session_id
    assert "export_uri" not in session_job_payload["output"]

    export_job_id = body["data"]["job_id"]
    export_job_response = client.get(f"/api/v1/jobs/{export_job_id}")
    assert export_job_response.status_code == 200
    export_job_payload = export_job_response.json()["data"]
    assert export_job_payload["input"]["task"] == "export"
    assert export_job_payload["input"]["source_job_id"] == session_job_id
    assert export_job_payload["output"]["export_uri"]


def test_editing_export_missing_job_returns_failed_envelope(client, seeded_project_and_media):
    missing_job_id = "missing-export-job"

    export_response = client.post(
        f"/api/v1/editing/projects/{seeded_project_and_media.project_id}/export/{missing_job_id}"
    )
    assert export_response.status_code == 404

    body = export_response.json()
    assert body["success"] is False
    assert body["data"]["job_id"] == missing_job_id
    assert body["data"]["project_id"] == seeded_project_and_media.project_id
    assert body["data"]["status"] == "failed"
    assert body["data"]["error"]["code"] == "EXPORT_JOB_NOT_FOUND"
    assert body["error"]["code"] == "EXPORT_FAILED"


def test_editing_export_rejects_non_edit_session_source_job(client, seeded_project_and_media):
    copywriting_response = client.post(
        f"/api/v1/projects/{seeded_project_and_media.project_id}/creative/copywriting",
        json={"insight_id": seeded_project_and_media.insight_id},
    )
    source_job_id = copywriting_response.json()["data"]["job_id"]

    export_response = client.post(
        f"/api/v1/editing/projects/{seeded_project_and_media.project_id}/export/{source_job_id}"
    )
    assert export_response.status_code == 400

    body = export_response.json()
    assert body["success"] is False
    assert body["data"]["job_id"] == source_job_id
    assert body["data"]["project_id"] == seeded_project_and_media.project_id
    assert body["data"]["status"] == "failed"
    assert body["data"]["error"]["code"] == "EXPORT_INVALID_SOURCE"
    assert body["error"]["code"] == "EXPORT_FAILED"


def test_editing_export_worker_failure_returns_non_2xx_with_error_envelope(
    client, seeded_project_and_media, monkeypatch
):
    session_response = client.post(f"/api/v1/editing/projects/{seeded_project_and_media.project_id}/session")
    session_job_id = session_response.json()["data"]["job_id"]

    def fake_run_phase1_export(_db, *, job_id: str, project_id: str):
        return {
            "job_id": job_id,
            "project_id": project_id,
            "status": "failed",
            "error": {
                "code": "EXPORT_FAILED",
                "message": "Simulated worker failure",
            },
        }

    monkeypatch.setattr(phase1_editing_api, "_run_phase1_export", fake_run_phase1_export)

    export_response = client.post(
        f"/api/v1/editing/projects/{seeded_project_and_media.project_id}/export/{session_job_id}"
    )
    assert export_response.status_code == 500

    body = export_response.json()
    assert body["success"] is False
    assert body["error"]["code"] == "EXPORT_FAILED"
    assert body["data"]["status"] == "failed"
    assert body["data"]["error"]["code"] == "EXPORT_FAILED"


def test_transcript_and_intelligence_placeholders_are_reachable(client):
    transcript_response = client.get("/api/v1/transcript")
    assert transcript_response.status_code == 200
    assert transcript_response.json()["data"]["status"] == "ready"

    intelligence_response = client.get("/api/v1/intelligence")
    assert intelligence_response.status_code == 200
    assert intelligence_response.json()["data"]["status"] == "ready"
