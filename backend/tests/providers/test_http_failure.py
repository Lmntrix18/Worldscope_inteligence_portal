
import unittest
import requests
from unittest.mock import Mock, patch

from backend.app.providers.world_bank_provider import WorldBankProvider


class TestHTTPFailure(unittest.TestCase):

    def test_http_500_propagates(self):

        provider = WorldBankProvider(data_source_id=1)

        # Simulate an HTTP 500 response.
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = requests.HTTPError(
            "500 Server Error"
        )

        # Replace the actual HTTP call with our mock.
        with patch.object(
            provider.client.session,
            "get",
            return_value=mock_response
        ):

            with self.assertRaises(requests.HTTPError):
                provider.fetch_observations(
                    country_code="IND",
                    indicator_code="SP.POP.TOTL",
                    start_year=2024,
                    end_year=2024
                )

    
    
    def test_timeout_propagates(self):

        provider = WorldBankProvider(data_source_id=1)

        with patch.object(provider.client.session,"get",side_effect=requests.Timeout("Request timed out")):

            with self.assertRaises(requests.Timeout):
                provider.fetch_observations(
                    country_code="IND",
                    indicator_code="SP.POP.TOTL",
                    start_year=2024,
                    end_year=2024)

        provider.client.close()


if __name__ == "__main__":
    unittest.main()
