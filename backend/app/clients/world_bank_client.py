
from backend.app.clients.base_api_client import BaseAPIClient


class WorldBankClient(BaseAPIClient):

    def __init__(self, timeout: int = 30, per_page: int = 1000):
        super().__init__(timeout=timeout)

        if isinstance(per_page, bool) or not isinstance(per_page, int):
            raise TypeError("per_page must be an integer")

        if per_page <= 0:
            raise ValueError("per_page must be positive")

        self.per_page = per_page

    def fetch_records(
        self,
        country_code: str,
        indicator_code: str,
        start_year: int,
        end_year: int
    ) -> list:

        url = (
            f"https://api.worldbank.org/v2/country/"
            f"{country_code}/indicator/{indicator_code}"
        )

        page = 1
        total_pages = 1
        all_pages = []

        params = {
            "date": f"{start_year}:{end_year}",
            "format": "json",
            "per_page": self.per_page,
            "page": page
        }

        expected_total_records = None
        expected_total_pages = None

        while page <= total_pages:

            params["page"] = page

            response = self.get(url, params=params)
            records = response.json()

            if not isinstance(records, list) or len(records) != 2:
                raise ValueError("Unexpected World Bank API response")

            metadata = records[0]
            data = records[1]

            if not isinstance(metadata, dict):
                raise ValueError("Invalid World Bank pagination metadata")

            try:
                total_pages = int(metadata["pages"])
                total_records = int(metadata["total"])
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError("Invalid World Bank pagination metadata") from exc

            if total_pages < 0 or total_records < 0:
                raise ValueError("Negative pagination metadata received")

            if expected_total_records is None:
                expected_total_records = total_records
                expected_total_pages = total_pages

            elif (
                total_records != expected_total_records
                or total_pages != expected_total_pages
            ):
                raise ValueError(
                    "World Bank API pagination metadata changed between pages"
                )

            if total_records == 0:
                if data is None or data == []:
                    return []
                raise ValueError("Records received despite zero total")

            if not isinstance(data, list) or not data:
                raise ValueError("Invalid World Bank observations structure")

            # Preserve the page number alongside its records.
            all_pages.append((page, data))

            page += 1

        return all_pages
