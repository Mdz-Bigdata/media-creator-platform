import pytest
from sqlalchemy import inspect

from core import database
from models.base import Base
from models.creative_artifact import CreativeArtifact
from models.edit_session import EditSession
from models.insight import Insight
from models.job import Job, JobStatus
from models.media_asset import MediaAsset
from models.project import Project
from models.source_asset import IngestionStatus, SourceAsset
from models.transcript_asset import TranscriptAsset


@pytest.mark.parametrize(
    "enum_cls,expected_values",
    [
        (
            JobStatus,
            {
                "pending",
                "queued",
                "running",
                "success",
                "failed",
                "cancelled",
            },
        ),
        (
            IngestionStatus,
            {"pending", "running", "success", "failed", "not_enabled"},
        ),
    ],
)
def test_phase1_enums_expose_expected_contract_values(enum_cls, expected_values):
    assert {status.value for status in enum_cls} == expected_values


@pytest.mark.parametrize(
    "model_cls,required_columns",
    [
        (SourceAsset, {"project_id", "ingestion_status", "metadata_json"}),
        (MediaAsset, {"project_id", "source_asset_id", "metadata_json"}),
        (
            TranscriptAsset,
            {"project_id", "source_asset_id", "transcript_text", "metadata_json"},
        ),
        (Insight, {"project_id", "summary", "metadata_json"}),
        (
            CreativeArtifact,
            {"project_id", "artifact_type", "content_json", "metadata_json"},
        ),
        (EditSession, {"project_id", "status", "timeline_json", "metadata_json"}),
        (
            Job,
            {
                "project_id",
                "status",
                "progress",
                "input_json",
                "output_json",
                "error_code",
                "error_message",
                "error_details_json",
            },
        ),
    ],
)
def test_phase1_models_expose_required_columns(model_cls, required_columns):
    model_columns = inspect(model_cls).columns
    assert required_columns.issubset(set(model_columns.keys()))
    assert model_columns["project_id"].nullable is False


@pytest.mark.parametrize("model_cls", [MediaAsset, TranscriptAsset])
def test_phase1_optional_source_asset_fk_columns(model_cls):
    assert inspect(model_cls).columns["source_asset_id"].nullable is True


def test_phase1_relationship_contracts_align_on_back_populates():
    source_relationships = inspect(SourceAsset).relationships
    assert source_relationships["project"].back_populates == "source_assets"
    assert source_relationships["media_assets"].back_populates == "source_asset"
    assert source_relationships["transcript_assets"].back_populates == "source_asset"

    assert inspect(MediaAsset).relationships["project"].back_populates == "media_assets"
    assert (
        inspect(MediaAsset).relationships["source_asset"].back_populates
        == "media_assets"
    )

    assert (
        inspect(TranscriptAsset).relationships["project"].back_populates
        == "transcript_assets"
    )
    assert (
        inspect(TranscriptAsset).relationships["source_asset"].back_populates
        == "transcript_assets"
    )

    assert inspect(Insight).relationships["project"].back_populates == "insights"
    assert (
        inspect(CreativeArtifact).relationships["project"].back_populates
        == "creative_artifacts"
    )
    assert (
        inspect(EditSession).relationships["project"].back_populates
        == "edit_sessions"
    )
    assert inspect(Job).relationships["project"].back_populates == "jobs"

    project_relationships = inspect(Project).relationships
    assert project_relationships["source_assets"].back_populates == "project"
    assert project_relationships["media_assets"].back_populates == "project"
    assert project_relationships["transcript_assets"].back_populates == "project"
    assert project_relationships["insights"].back_populates == "project"
    assert project_relationships["creative_artifacts"].back_populates == "project"
    assert project_relationships["edit_sessions"].back_populates == "project"
    assert project_relationships["jobs"].back_populates == "project"


def test_phase1_models_are_registered_for_database_initialization():
    assert database.SourceAsset is SourceAsset
    assert database.MediaAsset is MediaAsset
    assert database.TranscriptAsset is TranscriptAsset
    assert database.Insight is Insight
    assert database.CreativeArtifact is CreativeArtifact
    assert database.EditSession is EditSession
    assert database.Job is Job

    for table_name in {
        "source_assets",
        "media_assets",
        "transcript_assets",
        "insights",
        "creative_artifacts",
        "edit_sessions",
        "jobs",
    }:
        assert table_name in Base.metadata.tables
