from pathlib import Path
from typing import Optional

from config.config import Config


class LogoStorageService:
    """
    Handles storing and retrieving logos
    from the local filesystem.
    """

    def __init__(self):
        self.storage_directory = Path(Config.LOGO_STORAGE_PATH)
        self.storage_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

    def _get_logo_file(
        self,
        domain: str,
    ) -> Path:

        filename = (
            domain.strip()
            .lower()
            .replace(" ", "_")
            .replace("&", "and")
            .replace("/", "_")
            .replace("\\", "_")
            .replace(":", "_")
            .replace("?", "_")
        )

        return self.storage_directory / f"{filename}.png"

    def exists(
        self,
        domain: str,
    ) -> bool:

        return self._get_logo_file(domain).exists()

    def get_logo_path(
        self,
        domain: str,
    ) -> Optional[str]:

        logo = self._get_logo_file(domain)

        if logo.exists():
            return str(logo)

        return None

    def save_logo(
        self,
        domain: str,
        image_bytes: bytes,
    ) -> str:

        logo = self._get_logo_file(domain)

        with open(logo, "wb") as file:
            file.write(image_bytes)

        return str(logo)

    def delete_logo(
        self,
        domain: str,
    ):

        logo = self._get_logo_file(domain)

        if logo.exists():
            logo.unlink()