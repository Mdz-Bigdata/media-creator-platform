from adapters.providers.transcription.base import (
    TranscriptionProviderAdapter,
    TranscriptionResult,
)


class LocalASRTranscriptionAdapter(TranscriptionProviderAdapter):
    provider_name = "local_asr"

    def transcribe(self, media_uri: str) -> TranscriptionResult:
        return TranscriptionResult(text="", metadata={"media_uri": media_uri})
