
import requests


class BaseAPIClient:

    def __init__(self, timeout: int = 30):

        # Validate timeout type. bool is a subclass of int, so reject it explicitly.
        if isinstance(timeout, bool) or not isinstance(timeout, int):
            raise TypeError("timeout must be an integer")

        # Timeout must be positive.
        if timeout <= 0:
            raise ValueError("timeout must be positive")

        self.timeout = timeout

        # Reusable HTTP session for connection pooling.
        self.session = requests.Session()

    def get(self, url: str, params: dict | None = None) -> requests.Response:

        response = self.session.get(
            url,
            params=params,
            timeout=self.timeout
        )

        # Raise an exception for unsuccessful HTTP status codes.
        response.raise_for_status()

        return response

    def close(self):
        """Release resources held by the HTTP session."""
        self.session.close()

    def __enter__(self):
        """Allow usage with the 'with' statement."""
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        """Close the session when leaving the context."""
        self.close()
