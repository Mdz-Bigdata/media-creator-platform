from adapters.integrations.base import IntegrationAdapter


class AICutIntegrationAdapter(IntegrationAdapter):
    integration_name = "aicut"

    def sync(self) -> bool:
        return False
