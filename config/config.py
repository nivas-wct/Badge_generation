import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    """
    Application configuration.
    """

    # ==========================================================
    # Logo.dev Configuration
    # ==========================================================

    # Public API Key (Used for downloading logos)
    LOGO_DEV_API_KEY = os.getenv("LOGO_DEV_API_KEY")

    # Secret API Key (Used for company search)
    LOGO_DEV_SECRET_KEY = os.getenv("LOGO_DEV_SECRET_KEY")

    # Logo Image API Base URL
    LOGO_DEV_BASE_URL = os.getenv(
        "LOGO_DEV_BASE_URL",
        "https://img.logo.dev"
    )

    # Company Search API Base URL
    LOGO_DEV_SEARCH_URL = os.getenv(
        "LOGO_DEV_SEARCH_URL",
        "https://api.logo.dev/search"
    )

    # ==========================================================
    # Logo Storage
    # ==========================================================

    LOGO_STORAGE_PATH = os.getenv(
        "LOGO_STORAGE_PATH",
        "cache/logos"
    )

    # ==========================================================
    # HTTP
    # ==========================================================

    HTTP_TIMEOUT = int(
        os.getenv("HTTP_TIMEOUT", "10")
    )

    # ==========================================================
    # Azure Blob Storage (Future)
    # ==========================================================

    AZURE_STORAGE_CONNECTION_STRING = os.getenv(
        "AZURE_STORAGE_CONNECTION_STRING"
    )

    AZURE_STORAGE_CONTAINER = os.getenv(
        "AZURE_STORAGE_CONTAINER",
        "badge-logos"
    )