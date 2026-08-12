from models.badge_details import BadgeDetails
from services.logo.domain_resolver import DomainResolver
from services.logo.logo_downloader import LogoDownloader
from services.logo.logo_storage_service import LogoStorageService


class LogoRetrievalService:

    def __init__(self):
        self.resolver = DomainResolver()
        self.downloader = LogoDownloader()
        self.storage = LogoStorageService()

    def retrieve_logo(
        self,
        badge: BadgeDetails,
    ) -> BadgeDetails:

        if badge.logo_name:
            badge.logo_path = self._retrieve(
                badge.logo_name
            )

        if badge.partner_logo:
            badge.partner_logo_path = self._retrieve(
                badge.partner_logo
            )

        return badge

    def _retrieve(
        self,
        company_name: str,
    ) -> str | None:

        # Resolve company name to official domain
        domain = self.resolver.resolve(company_name)

        if not domain:
            return None

        # Check if logo already exists in local cache
        if self.storage.exists(domain):
            return self.storage.get_logo_path(domain)

        # Download logo using the resolved domain
        image = self.downloader.download_logo(domain)

        if image is None:
            return None

        # Save logo locally and return its path
        return self.storage.save_logo(
            domain,
            image,
        )