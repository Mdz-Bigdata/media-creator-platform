from adapters.sources.base import SourceAdapter, SourceIngestResult


class DouyinSourceAdapter(SourceAdapter):
    source_type = "douyin"

    def ingest(self, source_uri: str) -> SourceIngestResult:
        normalized_uri = source_uri.strip()
        return SourceIngestResult(
            source_type=self.source_type,
            source_uri=normalized_uri,
            status="not_enabled",
            error_code="SOURCE_NOT_ENABLED",
            error_message="Douyin import is not enabled in Phase 1.",
            metadata={"phase1_contract": "not_enabled"},
        )
