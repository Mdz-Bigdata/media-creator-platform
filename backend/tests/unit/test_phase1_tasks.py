from core.celery_app import celery_app
from tasks.phase1_ingestion import build_job_progress_event


def test_phase1_ingestion_task_emits_standard_progress_shape():
    event = build_job_progress_event(
        "job_1",
        "proj_1",
        "running",
        25,
        "Downloading source",
    )
    assert event["type"] == "job.updated"


def test_phase1_celery_tasks_are_registered():
    expected_tasks = [
        "backend.tasks.phase1_ingestion.run_phase1_ingestion",
        "backend.tasks.phase1_transcript.run_phase1_transcript",
        "backend.tasks.phase1_analysis.run_phase1_analysis",
        "backend.tasks.phase1_creative.run_phase1_creative",
        "backend.tasks.phase1_export.run_phase1_export",
    ]

    for task_name in expected_tasks:
        assert task_name in celery_app.tasks
