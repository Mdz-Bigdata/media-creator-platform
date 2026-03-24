from pathlib import Path

from adapters.sources.base import SourceAdapter, SourceIngestResult


class LocalSourceAdapter(SourceAdapter):
    source_type = "local"

    def ingest(self, source_uri: str) -> SourceIngestResult:
        normalized_path = Path(source_uri).expanduser().resolve(strict=False)
        normalized_uri = str(normalized_path)

        if not normalized_path.exists():
            return SourceIngestResult(
                source_type=self.source_type,
                source_uri=normalized_uri,
                status="failed",
                error_code="SOURCE_NOT_FOUND",
                error_message="Local source path does not exist.",
            )

        if not normalized_path.is_file():
            return SourceIngestResult(
                source_type=self.source_type,
                source_uri=normalized_uri,
                status="failed",
                error_code="SOURCE_INVALID_PATH",
                error_message="Local source path must be a file.",
            )

        return SourceIngestResult(
            source_type=self.source_type,
            source_uri=normalized_uri,
            status="pending",
            metadata={"phase1_contract": "accepted"},
        )
