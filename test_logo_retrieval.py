from models.badge_details import BadgeDetails
from services.logo.logo_retrieval_service import LogoRetrievalService

badge = BadgeDetails()

badge.logo_name = "Infosys"
badge.partner_logo = "Arrow"

service = LogoRetrievalService()

badge = service.retrieve_logo(badge)

print("Logo Domain:", badge.logo_domain)
print("Partner Logo Domain:", badge.partner_logo_domain)

print("Logo Path:", badge.logo_path)
print("Partner Logo Path:", badge.partner_logo_path)