from pathlib import Path

import pytest

from adapters.integrations.aicut import AICutIntegrationAdapter
from adapters.integrations.aitoearn import AiToEarnIntegrationAdapter
from adapters.integrations.base import IntegrationAdapter
from adapters.integrations.cutia import CutiaIntegrationAdapter
from adapters.integrations.voicecraft import VoiceCraftIntegrationAdapter
from adapters.providers.text_generation.default_llm import DefaultLLMTextGenerationAdapter
from adapters.providers.transcription.local_asr import LocalASRTranscriptionAdapter
from adapters.sources.bilibili import BilibiliSourceAdapter
from adapters.sources.douyin import DouyinSourceAdapter
from adapters.sources.local import LocalSourceAdapter


def test_douyin_adapter_returns_contract_only_not_enabled_result():
    result = DouyinSourceAdapter().ingest("https://www.douyin.com/video/123")

    assert result.source_type == "douyin"
    assert result.source_uri == "https://www.douyin.com/video/123"
    assert result.status == "not_enabled"
    assert result.error_code == "SOURCE_NOT_ENABLED"
    assert result.error_message == "Douyin import is not enabled in Phase 1."


def test_bilibili_adapter_returns_pending_source_ingest_contract():
    source_uri = "https://www.bilibili.com/video/BV1xx411c7mD"

    result = BilibiliSourceAdapter().ingest(source_uri)

    assert result.source_type == "bilibili"
    assert result.source_uri == source_uri
    assert result.status == "pending"
    assert result.error_code is None
    assert result.error_message is None


def test_local_source_adapter_accepts_existing_file_with_normalized_uri(tmp_path):
    local_file = tmp_path / "video.mp4"
    local_file.write_text("stub")

    traversal_style_uri = str(tmp_path / "nested" / ".." / "video.mp4")
    result = LocalSourceAdapter().ingest(traversal_style_uri)

    assert result.source_type == "local"
    assert result.source_uri == str(local_file.resolve())
    assert result.status == "pending"
    assert result.error_code is None


def test_local_source_adapter_rejects_nonexistent_path():
    missing_uri = "/tmp/this-file-should-not-exist-media-creator-platform.mp4"

    result = LocalSourceAdapter().ingest(missing_uri)

    assert result.source_type == "local"
    assert result.source_uri == str(Path(missing_uri).resolve(strict=False))
    assert result.status == "failed"
    assert result.error_code == "SOURCE_NOT_FOUND"
    assert result.error_message == "Local source path does not exist."


def test_local_source_adapter_rejects_directory_path(tmp_path):
    result = LocalSourceAdapter().ingest(str(tmp_path))

    assert result.source_type == "local"
    assert result.source_uri == str(tmp_path.resolve())
    assert result.status == "failed"
    assert result.error_code == "SOURCE_INVALID_PATH"
    assert result.error_message == "Local source path must be a file."


def test_local_asr_transcription_adapter_returns_transcription_contract():
    media_uri = "file:///tmp/video.mp4"

    result = LocalASRTranscriptionAdapter().transcribe(media_uri)

    assert result.text == ""
    assert result.language is None
    assert result.metadata == {"media_uri": media_uri}


def test_default_llm_text_generation_adapter_returns_generation_contract():
    prompt = "Generate a hook"

    result = DefaultLLMTextGenerationAdapter().generate(prompt)

    assert result.text == ""
    assert result.metadata == {"prompt": prompt}


@pytest.mark.parametrize(
    "adapter_cls,expected_name",
    [
        (AICutIntegrationAdapter, "aicut"),
        (AiToEarnIntegrationAdapter, "aitoearn"),
        (VoiceCraftIntegrationAdapter, "voicecraft"),
        (CutiaIntegrationAdapter, "cutia"),
    ],
)
def test_integration_adapters_implement_shared_base_contract(adapter_cls, expected_name):
    adapter = adapter_cls()

    assert isinstance(adapter, IntegrationAdapter)
    assert adapter.integration_name == expected_name
    assert adapter.sync() is False
