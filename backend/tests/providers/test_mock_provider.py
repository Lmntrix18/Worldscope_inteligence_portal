import unittest

from backend.app.providers.world_bank_provider import WorldBankProvider


class MockWorldBankClient:

    def fetch_records(self, country_code, indicator_code, start_year, end_year):
        return []


class TestMockWorldBankProvider(unittest.TestCase):

    def test_empty_api_response(self):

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

        self.assertEqual(result.observations, [])
        self.assertEqual(result.rejected_records, [])