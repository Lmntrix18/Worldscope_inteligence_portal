import unittest

from backend.app.providers.world_bank_provider import WorldBankProvider
import unittest
from unittest.mock import MagicMock


class TestWorldBankProvider(unittest.TestCase):

    def test_fetch_observations(self):

        mock_client = MagicMock()

        mock_client.fetch_records.return_value = [
            (1, [
                {
                    "countryiso3code": "IND",
                    "date": "2023",
                    "value": "2500.5"
                }
            ])
        ]

        provider = WorldBankProvider(
            data_source_id=1,
            client=mock_client
        )

        result = provider.fetch_observations(
            "IND",
            "SP.POP.TOTL",
            2020,
            2023
        )

        self.assertEqual(len(result.observations), 1)
        self.assertEqual(len(result.rejected_records), 0)

        observation = result.observations[0]

        self.assertEqual(observation.country_code, "IND")
        self.assertEqual(observation.indicator_code, "SP.POP.TOTL")
        self.assertEqual(observation.year, 2023)
        self.assertEqual(observation.value, 2500.5)

if __name__ == "__main__":
    unittest.main()