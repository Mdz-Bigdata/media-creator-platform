from adapters.integrations.base import IntegrationAdapter


class AiToEarnIntegrationAdapter(IntegrationAdapter):
    integration_name = "aitoearn"

    def sync(self) -> bool:
        return False
