import unittest

from backend.app.providers.world_bank_provider import WorldBankProvider
from backend.app.clients.world_bank_client import WorldBankClient
from backend.app.services.ingestion_coordinator import IngestionCoordinator
from backend.app.database.ingestors.postgres_ingestor import PostgresIngestor
from backend.app.database.pool_factory import PoolFactory



class TestWorldBankIngestion(unittest.TestCase):

    def test_fetch_and_ingest_all_countries(self):
        client=WorldBankClient(timeout=60,per_page=100)
        provider=WorldBankProvider(1,client=client)

        pool=None
                    
        try:
                

            result=provider.fetch_observations(country_code='all',indicator_code='SP.POP.TOTL',start_year=2024,end_year=2024)

            print("Fetched observations:", len(result.observations))
            pool=PoolFactory.create_pool(1,5)
            pool.open()
            ingestor = PostgresIngestor(pool)
            coordinator = IngestionCoordinator(ingestor)
            coordinator.process(result)

        finally:
            if pool is not None:
                pool.close()
            client.close

