"""Task package exports.

This module keeps imports defensive so lightweight unit tests can import
submodules without loading the full legacy task dependency graph.
"""

from .phase1_analysis import run_phase1_analysis
from .phase1_creative import run_phase1_creative
from .phase1_export import run_phase1_export
from .phase1_ingestion import (
    build_job_progress_event,
    run_phase1_ingestion,
)
from .phase1_transcript import run_phase1_transcript

__all__ = [
    "build_job_progress_event",
    "run_phase1_ingestion",
    "run_phase1_transcript",
    "run_phase1_analysis",
    "run_phase1_creative",
    "run_phase1_export",
]

# Keep package exports explicit for lightweight imports in Phase 1 tests.
