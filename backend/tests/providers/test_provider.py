import unittest

from backend.app.providers.WorldBankProvider import WorldBankProvider


class TestWorldBankProvider(unittest.TestCase):

    def test_fetch_observations(self):

        provider = WorldBankProvider(data_source_id=1)

        try:
            result = provider.fetch_observations(
                "IND",
                "SP.POP.TOTL",
                2020,
                2023
            )

            self.assertIsNotNone(result)
            self.assertIsInstance(result.observations, list)
            self.assertIsInstance(result.rejected_records, list)

        finally:
            provider.close()


if __name__ == "__main__":
    unittest.main()