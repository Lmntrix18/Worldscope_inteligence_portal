import unittest
from unittest.mock import Mock,patch

from backend.app.providers.world_bank_provider import WorldBankProvider



class TestClientOwnership(unittest.TestCase):

    def test_injected_client_is_not_closed(self):

        mock_client = Mock()

        provider = WorldBankProvider(
            data_source_id=1,
            client=mock_client
        )

        provider.close()

        mock_client.close.assert_not_called()

    def test_provider_owned_client_is_closed(self):

        mock_client = Mock()

        with patch(
            "backend.app.providers.world_bank_provider.WorldBankClient",
        return_value=mock_client
        ):
            provider = WorldBankProvider(data_source_id=1)

        provider.close()

        mock_client.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()