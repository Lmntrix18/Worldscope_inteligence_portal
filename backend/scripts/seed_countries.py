from backend.app.clients.world_bank_client import WorldBankClient
from backend.app.database.pool_factory import PoolFactory



INSERT_COUNTRIES = """
    INSERT INTO countries
    (country_code, country_name, continent_id)
    VALUES (%s, %s, %s)
    ON CONFLICT (country_code)
    DO UPDATE SET
        country_name = EXCLUDED.country_name
"""


def seed_countries():

    client = WorldBankClient()
    pool = PoolFactory.create_pool()

    try:
        countries = client.fetch_countries()

        print(f"Fetched {len(countries)} countries")

        pool.open()

        with pool.connection() as conn:
            with conn.transaction():
                with conn.cursor() as cur:

                    for country in countries:
                        cur.execute(
                            INSERT_COUNTRIES,
                            (
                                country["country_code"],
                                country["country_name"],
                                15
                            )
                        )

        print("Country seeding completed successfully")

    finally:
        pool.close()
        client.close()


if __name__ == "__main__":
    seed_countries()