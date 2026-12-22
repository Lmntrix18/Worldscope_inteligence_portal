
import unittest

from backend.app.providers.world_bank_provider import WorldBankProvider
from backend.app.clients.world_bank_client import WorldBankClient


class TestWorldBankAllCountries(unittest.TestCase):

    
    def test_fetch_all_countries(self):

        client = WorldBankClient(timeout=60, per_page=100)
        provider = WorldBankProvider(
            data_source_id=1,
            client=client
        )

        try:
            result = provider.fetch_observations(
                country_code="all",
                indicator_code="SP.POP.TOTL",
                start_year=2024,
                end_year=2024
            )

            countries = {
                observation.country_code
                for observation in result.observations
            }

            # At least one valid observation must be returned.
            self.assertGreater(len(result.observations), 0)

            # Every observation must have a country code.
            self.assertTrue(
                all(observation.country_code for observation in result.observations)
            )

            # No aggregate codes should appear.
            self.assertNotIn("AFE", countries)
            self.assertNotIn("AFW", countries)
            self.assertNotIn("ARB", countries)

            # Every country should have at most one observation
            # for this indicator and year.
            self.assertEqual(
                len(result.observations),
                len(countries)
            )

            print("Valid observations:", len(result.observations))
            print("Rejected records:", len(result.rejected_records))
            print("Unique economies:", len(countries))

        finally:
            provider.close()
            client.close()


if __name__ == "__main__":
    unittest.main()
