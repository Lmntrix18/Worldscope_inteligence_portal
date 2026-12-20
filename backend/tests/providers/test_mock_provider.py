from backend.app.providers.WorldBankProvider import WorldBankProvider


class MockWorldBankClient:

    def fetch_records(self, country_code, indicator_code, start_year, end_year):

        return []
mock_client = MockWorldBankClient()

provider = WorldBankProvider(
    data_source_id=1,
    client=mock_client
)

result = provider.fetch_observations(
    country_code="IND",
    indicator_code="TEST",
    start_year=2024,
    end_year=2024
)

print(result)