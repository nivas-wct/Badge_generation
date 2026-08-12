import logging
from typing import Optional

import requests

from config.config import Config

logger = logging.getLogger(__name__)


class LogoDownloader:
    """
    Downloads company logos from Logo.dev using the company domain.
    """

    def __init__(self):
        self.api_key = Config.LOGO_DEV_API_KEY
        self.base_url = Config.LOGO_DEV_BASE_URL
        self.timeout = Config.HTTP_TIMEOUT

    def download_logo(
        self,
        domain: str,
    ) -> Optional[bytes]:

        try:

            url = (
                f"{self.base_url}/{domain}"
                f"?token={self.api_key}"
            )

            response = requests.get(
                url,
                timeout=self.timeout,
            )

            response.raise_for_status()

            return response.content

        except requests.RequestException as ex:

            logger.exception(
                "Unable to download logo for domain '%s': %s",
                domain,
                ex,
            )

            return None