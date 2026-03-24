from adapters.integrations.base import IntegrationAdapter


class VoiceCraftIntegrationAdapter(IntegrationAdapter):
    integration_name = "voicecraft"

    def sync(self) -> bool:
        return False
