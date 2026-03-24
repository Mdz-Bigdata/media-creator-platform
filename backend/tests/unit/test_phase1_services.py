from services.phase1.job_service import JobService
from services.phase1.realtime_service import RealtimeService


def test_job_service_builds_standard_failed_job_payload():
    payload = JobService().build_failed_payload(
        "job_1",
        "SOURCE_NOT_ENABLED",
        "Douyin import is not enabled in Phase 1.",
    )
    assert payload["error"]["code"] == "SOURCE_NOT_ENABLED"


def test_realtime_service_builds_job_updated_event():
    payload = RealtimeService().build_job_updated_event(
        "proj_1",
        "job_1",
        "running",
        25,
        "Downloading source",
    )
    assert payload["type"] == "job.updated"
