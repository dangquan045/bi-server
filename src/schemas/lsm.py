from .base import CRMBase
from typing import Optional
from pydantic import Field


class LeadScoringModels(CRMBase):
    lead_id: str = Field(..., description="lead_id")
    deal_id: str = Field(..., description="deal_id")
    module: str = Field(..., description="module")
    lead_phone: str = Field(..., description="lead_phone")
    lead_email: str = Field(..., description="lead_email")
    lead_package: str = ""
    lead_amount: str = ""
    lead_els: str = ""
    lead_lead_source: str = ""
    lead_utm_source: str = ""
    lead_utm_medium: str = ""
    lead_utm_campaign: str = ""
    lead_utm_content: str = ""
    lead_utm_term: str = ""
    lead_campaign_id: str = ""
    lead_adset_id: str = ""
    lead_ads_id: str = ""
    lead_user_agent: str = ""


class DealScoringModels(CRMBase):
    lead_id: str = Field(..., description="lead_id")
    deal_id: str = Field(..., description="deal_id")
    module: str = ""
    deal_package: str = ""
    deal_amount: str = ""
    deal_payment_method: str = ""
    deal_stage: str = ""


