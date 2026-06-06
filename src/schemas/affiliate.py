from .base import CRMBase

class AffiliateBaseLeads(CRMBase):
    aff_name: str = ""
    lead_id: str = ""
    lead_name: str = ""
    lead_phone: str = ""
    lead_email: str = ""
    lead_package: str = ""
    lead_amount: str = ""
    lead_payment_method: str = ""


class AffiliateBaseDeals(CRMBase):
    lead_id: str = ""
    deal_id: str = ""
    deal_package: str = ""
    deal_amount: str = ""
    deal_stage: str = ""

