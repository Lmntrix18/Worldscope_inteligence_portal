from backend.app.providers.base import DataProvider
from backend.app.models.observation import Observation
from backend.app.models.provider_result import ProviderResult
from backend.app.models.rejected_record import RejectedRecord
from backend.app.clients.world_bank_client import WorldBankClient


class WorldBankProvider(DataProvider):

    def __init__(self, data_source_id: int, client=None):

        if isinstance(data_source_id, bool) or not isinstance(data_source_id, int):
            raise TypeError("data_source_id must be an integer")

        if data_source_id <= 0:
            raise ValueError("data_source_id must be positive")

        self.data_source_id = data_source_id
        self._owns_client = client is None
        self.client = client if client is not None else WorldBankClient()

    def close(self):
        # Close only clients created internally by this provider.
        if self._owns_client:
            self.client.close()

    def fetch_observations(
        self,
        country_code: str,
        indicator_code: str,
        start_year: int,
        end_year: int
    ) -> ProviderResult:

        if not isinstance(country_code, str) or not country_code.strip():
            raise ValueError("country_code must be a non-empty string")

        if not isinstance(indicator_code, str) or not indicator_code.strip():
            raise ValueError("indicator_code must be a non-empty string")

        for year_name, year in [
            ("start_year", start_year),
            ("end_year", end_year)
        ]:

            if isinstance(year, bool) or not isinstance(year, int):
                raise TypeError(f"{year_name} must be an integer")

            if year <= 0 or year >= 2200:
                raise ValueError(f"{year_name} is outside the supported range")

        if start_year > end_year:
            raise ValueError("start_year cannot be greater than end_year")

        observations = []
        rejected_records = []

        # Client handles HTTP requests and pagination.
        pages = self.client.fetch_records(
            country_code,
            indicator_code,
            start_year,
            end_year
        )

        valid_country_codes = None

        if country_code == "all":
            countries = self.client.fetch_countries()

            valid_country_codes = {
                country["country_code"] for country in countries
            }

        # Provider handles domain mapping and record rejection.
        for page, data in pages:

            for record in data:

                try:
                    if not isinstance(record, dict):
                        raise ValueError(
                            "World Bank record must be a dictionary"
                        )

                    try:
                        year = int(record["date"])
                    except KeyError as exc:
                        raise ValueError(
                            "World Bank record is missing the date field"
                        ) from exc
                    except (TypeError, ValueError) as exc:
                        raise ValueError(
                            "World Bank record has an invalid year value"
                        ) from exc

                    try:
                        value = (
                            float(record["value"])
                            if record["value"] is not None
                            else None
                        )
                    except KeyError as exc:
                        raise ValueError(
                            "World Bank record is missing the value field"
                        ) from exc
                    except (TypeError, ValueError) as exc:
                        raise ValueError(
                            "World Bank record has an invalid value field"
                        ) from exc

                    record_country_code = record.get("countryiso3code")

                    # Missing country codes must be rejected, not skipped.
                    if not record_country_code:
                        raise ValueError(
                            "World Bank record is missing countryiso3code"
                        )

                    # Skip records that are not in the valid country list.
                    if valid_country_codes is not None:
                        if record_country_code not in valid_country_codes:
                            continue

                    observation = Observation(
                        record_country_code,
                        indicator_code,
                        year,
                        value,
                        self.data_source_id
                    )

                    observations.append(observation)

                except (KeyError, TypeError, ValueError) as exc:

                    rejected_records.append(
                        RejectedRecord(
                            raw_record=record,
                            page_number=page,
                            country_code=(
                                record.get("countryiso3code") or country_code
                                if isinstance(record, dict)
                                else country_code
                            ),
                            indicator_code=indicator_code,
                            data_source_id=self.data_source_id,
                            error_type=type(exc).__name__,
                            error_message=str(exc)
                        )
                    )

        return ProviderResult(
            observations=observations,
            rejected_records=rejected_records
        )


if __name__ == "__main__":

    provider = WorldBankProvider(data_source_id=1)

    try:
        result = provider.fetch_observations(
            country_code="IND",
            indicator_code="SP.POP.TOTL",
            start_year=2023,
            end_year=2025
        )

        print("Observations:", result.observations)
        print("Rejected:", result.rejected_records)

    finally:
        provider.close()
