from adapters.sources.base import SourceAdapter, SourceIngestResult


class BilibiliSourceAdapter(SourceAdapter):
    source_type = "bilibili"

    def ingest(self, source_uri: str) -> SourceIngestResult:
        normalized_uri = source_uri.strip()
        return SourceIngestResult(
            source_type=self.source_type,
            source_uri=normalized_uri,
            status="pending",
            metadata={"phase1_contract": "accepted"},
        )
