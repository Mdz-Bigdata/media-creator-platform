from adapters.integrations.base import IntegrationAdapter


class CutiaIntegrationAdapter(IntegrationAdapter):
    integration_name = "cutia"

    def sync(self) -> bool:
        return False
