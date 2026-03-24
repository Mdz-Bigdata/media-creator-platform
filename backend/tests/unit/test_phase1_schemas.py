from schemas.common import ErrorEnvelope, ListEnvelope
from schemas.job import AsyncJobResponse


def test_async_job_response_matches_phase1_contract():
    payload = AsyncJobResponse(
        job_id="job_1",
        status="queued",
        status_url="/api/v1/jobs/job_1",
        project_id="proj_1",
    )
    assert payload.job_id == "job_1"


def test_error_envelope_matches_phase1_contract():
    payload = ErrorEnvelope(
        code="SOURCE_NOT_ENABLED",
        message="Douyin import is not enabled in Phase 1.",
        retryable=False,
        details={},
    )
    assert payload.code == "SOURCE_NOT_ENABLED"


def test_list_envelope_matches_phase1_contract():
    payload = ListEnvelope(
        items=[],
        page=1,
        page_size=20,
        total=0,
        sort="updated_at:desc",
    )
    assert payload.total == 0
