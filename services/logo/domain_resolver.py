import requests

from config.config import Config


class DomainResolver:
    """
    Resolves a company name to its official domain
    using the Logo.dev Company Search API.
    """

    def __init__(self):
        self.base_url = Config.LOGO_DEV_SEARCH_URL
        self.api_key = Config.LOGO_DEV_SECRET_KEY
        self.timeout = Config.HTTP_TIMEOUT

    def resolve(self, company_name: str) -> str | None:

        if not company_name:
            return None

        headers = {
            "Authorization": f"Bearer {self.api_key}"
        }

        params = {
            "q": company_name
        }

        try:
            response = requests.get(
                self.base_url,
                headers=headers,
                params=params,
                timeout=self.timeout,
            )

            response.raise_for_status()

            data = response.json()

            if not data:
                return None

            return data[0].get("domain")

        except requests.RequestException:
            return None