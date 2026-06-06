from typing import Dict, Optional, Any, Union, List, Optional, Type
from datetime import date, datetime
from pydantic import Field, BaseModel, EmailStr, validator, Extra, Json
import ujson

from .base import CRMBase
from .utils import pascalize, as_form


class ZohoCRMBaseLead(CRMBase):
    lead_id: str = Field(..., description='LeadID')


class ZohoCRMBaseDeal(CRMBase):
    deal_id: str = Field(..., description='DealID')


class ZohoPostBackFacebookLead(ZohoCRMBaseLead):
    phone: str = ""
    lead_source: str = ""
    crm_status: str = ""
    sale_level: str = ""
    fbcid: str = ""
    fbpid: str = ""
    email: str = ""
    fb_lead_id: str = ""
    package: str = ""
    amount: str = ""
    payment_method: str = ""
    city: str = ""
    user_agent: str = ""
    user_ip: str = ""


class ZohoPostBackFacebookDeal(ZohoCRMBaseDeal):
    phone: str = "",
    lead_source: str = "",
    deal_stage: str = "",
    sale_level: str = "",
    fbcid: str = "",
    fbpid: str = "",
    email: str = "",
    fb_lead_id: str = "",
    package_sold: str = "",
    amount: str = "",
    payment_method: str = "",
    city: str = "",
    user_agent: str = "",
    user_ip: str = "",


class ZohoCheckDupAndJunkLead(CRMBase):
    current_lead_id: str = ""
    current_lead_name: str = ""
    current_created_time: str = ""
    current_lead_phone: str = ""
    current_lead_email: str = ""


@as_form
class ZohoValidateleadAfterCreating(ZohoCRMBaseLead):
    lead_name: str = Field(..., description='LeadName')
    amount: str = Field(..., description='Amount')
    pacakge: str = Field(..., description='Package')
    lead_phone: str = Field(..., description='LeadPhone')
    created_time: str = Field(..., description='CreatedTime')
    

@as_form
class ZohoValidateLeadUpdateReason(ZohoCRMBaseLead):
    crm_reason_v2: str = Field(..., description='CRM_Reason_V2')
    created_time_e2: str = Field(..., description='Created_Time_E2')
    
    @validator("created_time_e2")
    def set_created_time_e2(cls, created_time_e2):
        return None if created_time_e2 == '' else created_time_e2


class ZohoCloneDealFromDealLost(ZohoCRMBaseDeal):
    pass


class ZohoFailedDealNotification(ZohoCRMBaseDeal):
    deal_phone: str = Field(..., description='DealPhone')


class ZohoConvertCODLeadToDeal(ZohoCRMBaseLead):
    lead_name: str = Field(..., description='LeadName')
    amount: str = Field(..., description='Amount')
    pacakge: str = Field(..., description='Package')
    lead_phone: str = Field(..., description='LeadPhone')

class PMBlogPageData(BaseModel):
    page_host_name: str
    page_path: str
    page_category: str
    page_segment: str


class PMBlog(BaseModel):
    full_name: str = Field(..., description="Full name")
    email: EmailStr = Field(..., description="Email")
    data: Dict[str, Union[str, Dict[str, Union[float, str]]]]
    tracking: Dict[str, Union[str, Dict[str, Union[float, str]]]]
    
class PMBlogToActivationCode7DayTrial(BaseModel):
    pmblog_id: str = Field(..., description="PMBlogs Id")
    email: str = Field(..., description="Email")
    activation_code: str = Field(..., description="Activation Code")
    lead_source: str = Field(..., description="Lead Source")
    fullname: str = Field(..., description="Full Name")

class ZohoRemindToRenewalEmail(ZohoCRMBaseDeal):
    deal_name: str = Field(..., description='DealName')
    deal_email: Union[EmailStr, str] = Field(..., description='DealEmail')
    deal_package_sold: str = Field(..., description='DealPackageSold')
    deal_amount: str = Field(..., description='DealAmount')
    deal_closing_date: str = Field(..., description='DealClosingDate')

    class Config:
        orm_mode = True


class _SyncBase(BaseModel):
    class Config:
        alias_generator = pascalize
        allow_population_by_field_name = True


class SyncHubspotToZoho(_SyncBase):
    contact_id: str = Field(..., alias="ContactID")
    lead_name: str = Field(..., alias="LeadName")
    phone_number: str = Field(..., alias="PhoneNumber")
    email: str = Field(..., alias="Email")
    lead_source: str = Field(default=None, alias="LeadSource")
    sub_lead_source: str = Field(default=None, alias="SubLeadSource")
    utm_source: str = Field(default=None, alias="UTMSource")
    utm_medium: str = Field(default=None, alias="UTMMedium")
    utm_campaign: str = Field(default=None, alias="UTMCampaign")
    utm_content: str = Field(default=None, alias="UTMContent")
    note: str = Field(default=None, alias="Note")


class ZohoConvertPackageSoldToPackage(ZohoCRMBaseDeal):
    deal_package_sold: str = Field(..., description='DealPackageSold')
    deal_package: str = Field(..., description='DealPackage')


class ZohoConvertPackageToPackageName(ZohoCRMBaseLead):
    lead_package: str = Field(..., description='LeadPackage')
    lead_package_name: str = Field(..., description='LeadPackageName')


class CampaignK12(BaseModel):
    email: EmailStr = Field(..., description="Email")
    children_old: int = Field(..., description="ChildrenOld")
    lead_source: str = Field(default="LP-K12")
    utm_source: str = ""
    utm_medium: str = ""
    utm_campaign: str = ""
    utm_content: str = ""


class VNAffiliateProgram(BaseModel):
    affiliate_id: int
    full_name: str
    email: EmailStr
    phone: str
    landing_page_link: str
    tax_code: int
    id_code: int
    date_issued: date
    place_issued: str
    bank_account_no: str
    bank_account_name: str
    bank_account_branch: str
    note_for_commission_term: str

    class Config:
        orm_mode = True


class ZohoConvertQuantityLead(ZohoCRMBaseLead):
    amount: Union[str, int, float] = Field(..., description="Amount")
    lead_name: str = Field(..., description="LeadName")
    lead_owner: str = Field(..., description="LeadOwner")
    payment_method: str = Field(..., description="PaymentMethod")


class ZohoCDCLeads(ZohoCRMBaseLead):
    lead_name: str = Field(..., description='LeadName')
    phone: str = Field(..., description='PhoneNumber')
    sub_phone: str = Field(..., description='SubPhoneNumber')
    email: str = Field(..., description='Email')
    owner_name: str = Field(..., description='OwnerName')
    owner_id: str = Field(..., description='OwnerID')
    crm_reason_v2: str = Field(..., description='CRMReasonV2')
    lead_status: str = Field(..., description='LeadStatus')
    created_time: str = Field(..., description='CreatedTime')
    created_by: str = Field(..., description='CreatedBy')
    amount: Union[str, int, float] = Field(..., description='Amount')
    package: str = Field(..., description='Package')
    package_name: str = Field(..., description='PackageName')
    payment_method: str = Field(..., description='PaymentMethod')
    discount_code: str = Field(..., description='DiscountCode')
    discount_code_selling_price: str = Field(..., description='DiscountCodeSellingPrice')
    delivery_partners: str = Field(..., description='DeliveryPartners')
    city: str = Field(..., description='City')
    district: str = Field(..., description='District')
    ward: str = Field(..., description='Ward')
    street: str = Field(..., description='Street')
    total_e3: str = Field(..., description='TotalE3')
    sales_level: str = Field(..., description='SalesLevel')
    sub_level: str = Field(..., description='SubLevel')
    entity_lead_source: str = Field(..., description='EntityLeadSource')
    lead_source: str = Field(..., description='LeadSource')
    utm_source: str = Field(..., description='UTMSource')
    utm_medium: str = Field(..., description='UTMMedium')
    utm_campaign: str = Field(..., description='UTMCampaign')
    utm_content: str = Field(..., description='UTMContent')
    utm_term: str = Field(..., description='UTMTerm')
    campaign_id: str = Field(..., description='CampaignID')
    adset_id: str = Field(..., description='AdsetID')
    ads_id: str = Field(..., description='AdsID')
    g_keyword: str = Field(..., description='GKeyword')
    g_matchtype: str = Field(..., description='GMatchType')
    placement: str = Field(..., description='Placement')
    user_agent: str = Field(..., description='UserAgent')
    fbclid: str = Field(..., description='FBCLID')
    gclid: str = Field(..., description='GCLID')
    created_time_e2: str = Field(..., description='CreatedTimeE2')
    fields_data: str = ""

    @validator("amount")
    def set_amounte(cls, amount):
        return 895000 if amount == 'null' else amount

    @validator("package")
    def set_package(cls, package):
        return 'one_year_credit' if package == 'null' else package

    @validator("package_name")
    def set_package_name(cls, package_name):
        return 'KHÓA HỌC NÓI TIẾNG ANH ELSA 1 NĂM' if package_name == 'null' else package_name

    @validator("total_e3")
    def set_total_e3(cls, total_e3):
        return 1 if total_e3 == 'null' else total_e3
    
    @validator("created_time_e2")
    def set_created_time_e2(cls, created_time_e2):
        return None if created_time_e2 == 'null' else created_time_e2


@as_form
class ZohoCDCDeals(ZohoCRMBaseDeal):
    lead_id: str = Field(..., description='LeadID')
    deal_name: str = Field(..., description='DealName')
    phone: str = Field(..., description='Phone')
    sub_phone: str = Field(..., description='SubPhone')
    email: str = Field(..., description='Email')
    owner_name: str = Field(..., description='OwnerName')
    owner_id: str = Field(..., description='OwnerID')
    created_time_e3: str = Field(..., description='CreatedTimeE3')
    created_by: str = Field(..., description='CreatedTimeBy')
    closed_time_e6: str = Field(..., description='ClosedTimeE6')
    created_time_c3: str = Field(..., description='CreatedTimeC3')
    closing_date: str = Field(..., description='ClosingDate')
    stage: str = Field(..., description='DealStage')
    amount: str = Field(..., description='Amount')
    package: str = Field(..., description='Package')
    package_name: str = Field(..., description='PackageSold')
    payment_method: str = Field(..., description='PaymentMethod')
    discount_code: str = Field(..., description='DiscountCode')
    discount_code_selling_price: str = Field(..., description='DiscountCodeSellingPrice')
    delivery_partners: str = Field(..., description='DeliveryPartners')
    voucher_code: str = Field(..., description="VoucherCode")
    city: str = Field(..., description='City')
    district: str = Field(..., description='District')
    ward: str = Field(..., description='Ward')
    street: str = Field(..., description='Street')
    total_e3: str = Field(..., description='TotalE3')
    sales_level: str = Field(..., description='SalesLevel')
    sub_level: str = Field(..., description='SubLevel')
    
    lead_source: str = Field(..., description="Lead_Source")
    utm_campaign: str = Field(..., description="UTM_Campaign")
    utm_source: str = Field(..., description="UTM_Source")
    utm_content: str = Field(..., description="UTM_Content")
    utm_term: str = Field(..., description="UTM_Term")
    campaign_id: str = Field(..., description="campaign_id")
    adset_id: str = Field(..., description="adset_id")
    ads_id: str = Field(..., description="ads_id")
    entity_lead_source: str = Field(..., description="Entity_Lead_Source")
    deal_status: str = Field(..., description="Deal_Status")
    plugin: str = Field(..., description="plugin")
    crm_reason_v2: str = Field(..., description="CRM_Reason_V2")
    utm_medium: str = Field(..., description="UTM_Medium")
    lead_score_model: str = Field(..., description="Lead_Score_Model")
    delivery_status: str = Field(..., description="Delivery_Status")
    payment_received: str = Field(..., description="Payment_Received")
    created_time_e2: str = Field(..., description='Created_Time_E2')
    created_time: str = Field(..., description='E2_Created_Time')
    fields_data: str = ""

    @validator("created_time_e3")
    def set_created_time_e3(cls, created_time_e3):
        return None if created_time_e3 == 'null' else created_time_e3
    
    @validator("closed_time_e6")
    def set_closed_time_e6(cls, closed_time_e6):
        return None if closed_time_e6 == 'null' else closed_time_e6
    
    @validator("created_time_c3")
    def set_created_time_c3(cls, created_time_c3):
        return None if created_time_c3 == 'null' else created_time_c3
    
    @validator("closing_date")
    def set_closing_date(cls, closing_date):
        return None if closing_date == 'null' else closing_date

    @validator("amount")
    def set_amounte(cls, amount):
        return 895000 if amount == 'null' else amount

    @validator("package")
    def set_package(cls, package):
        return 'one_year_credit' if package == 'null' else package

    @validator("package_name")
    def set_package_name(cls, package_name):
        return 'KHÓA HỌC NÓI TIẾNG ANH ELSA 1 NĂM' if package_name == 'null' else package_name

    @validator("total_e3")
    def set_total_e3(cls, total_e3):
        return 1 if total_e3 == 'null' else total_e3
    
    @validator("created_time_e2")
    def set_created_time_e2(cls, created_time_e2):
        return None if created_time_e2 == 'null' else created_time_e2
    
    @validator("created_time")
    def set_created_time(cls, created_time):
        return None if created_time == 'null' else created_time


@as_form
class ZohoValidateGoogleAds(ZohoCRMBaseLead):
    gclid: str = Field(..., description='GCLID')
    lead_created_time: datetime = Field(..., description='LeadCreatedTime')


@as_form
class ZohoUpdateDealGooleAds(ZohoCRMBaseDeal):
    gclid: str = Field(..., description='GCLID')
    deal_stage: str = Field(..., description="DealStage")
    deal_package: str = Field(..., description='DealPackage')
    deal_amount: str = Field(..., description='DealAmount')
    payment_method: str = Field(..., description='PaymentMethod')
    closing_date: str = Field(..., description='ClosingDate')

    @validator("deal_package")
    def set_package(cls, deal_package):
        return 'one_year_credit' if deal_package == 'null' else deal_package
    
    @validator("deal_amount")
    def set_amounte(cls, deal_amount):
        return 895000 if deal_amount == 'null' else deal_amount
    
    @validator("closing_date")
    def set_closing_date(cls, closing_date):
        return None if closing_date == 'null' else closing_date

@as_form
class GamificationLunarNewYear(BaseModel):
    email: EmailStr = Field(..., description='Email')
    score: float = Field(..., description='Score')
    landing_page: str = Field(..., description='LPLink')

class ZohoAffiliateCDCDeal(ZohoCRMBaseDeal):
    # Deal info
    affiliate_id: str = Field(..., description='AffiliateID')
    lead_id: str = Field(..., description='LeadID')
    deal_amount: int = Field(..., description='DealAmount')
    deal_package: str = Field(..., description='DealPackage')
    deal_total_e3: int = Field(..., description='DealTotalE3')
    deal_owner: str = Field(..., description='DealOwner')
    deal_stage: str = Field(..., description='DealStage')
    deal_closing_date: str = ""
    deal_created_time_c3: str = ""
    lead_payout_date: str = ""
    lead_payout_status: str = Field(..., description='lead_payout_status')
    discount_code_selling_price: str = Field(..., description='DiscountCodeSellingPrice')
    country: str = Field(..., description='Country')

    @validator("affiliate_id")
    def set_affiliate(cls, affiliate_id):
        return None if affiliate_id == 'null' else affiliate_id
    
    @validator("deal_amount")
    def set_amount(cls, deal_amount):
        return 895000 if deal_amount == 'null' else deal_amount

    @validator("deal_package")
    def set_package(cls, deal_package):
        return 'one_year_credit' if deal_package == 'null' else deal_package

    @validator("deal_total_e3")
    def set_total_e3(cls, deal_total_e3):
        return 1 if deal_total_e3 == 'null' else deal_total_e3
@as_form
class ZohoAffiliateAccount(CRMBase):
    affiliate_id: int
    contract_type: str
    contract_date: str
    affiliate_discount_code: str
    affiliate_team_id: str
    country: str
    
    @validator("affiliate_id")
    def set_affiliate(cls, affiliate_id):
        return None if affiliate_id == 'null' else affiliate_id

@as_form
class ZohoLeadUpdateCreateTime(ZohoCRMBaseLead):
    created_time: str
    modified_time: str
    created_time_c3: str
    created_time_e2: str
@as_form
class ZohoDealUpdateCreateTime(ZohoCRMBaseDeal):
    modified_time: str
    created_time_e3: str

@as_form
class ZohoLeadTriggerChangeLeadSource(ZohoCRMBaseLead):
    affiliate_id: str = Field(..., description='Affiliate ID')
    lead_source: str = Field(..., description="Lead_Source")
    full_name: str = Field(..., description='Last Name')
    phone_number: str = Field(..., description='Phone')
    email: str = Field(..., description='Email')
    package: str = Field(..., description='Package')
    amount: str = Field(..., description='Amount')
    utm_source: str = Field(..., description="UTM_Source")
    utm_medium: str = Field(..., description="UTM_Medium")
    utm_campaign: str = Field(..., description="UTM_Campaign")
    utm_content: str = Field(..., description="UTM_Content")
    utm_term: str = Field(..., description="UTM_Term")
    discount_code: str = Field(..., description='2nd DiscountCode')
    discount_code_selling_price: str = Field(..., description='Prefix')
    lead_payout_date: str = Field(..., description="Lead Payout Date")
    lead_payout_status: str = Field(..., description="Lead Payout Status")
    country: str = Field(..., description='Country')

@as_form
class ZohoDealTriggerChangeLeadSource(ZohoCRMBaseDeal):
    affiliate_id: str = Field(..., description='Affiliate ID')
    lead_source: str = Field(..., description='Lead Source')
    deal_id: str = Field(..., description='Deal ID')
    full_name: str = Field(..., description='Last Name')
    phone_number: str = Field(..., description='Phone')
    email: str = Field(..., description='Email')
    package: str = Field(..., description='Package')
    deal_amount: str = Field(..., description='Amount')
    country: str = Field(..., description='Country')


class ZohoE2QualifiedEnhancedConversionLead(ZohoCRMBaseLead):
    email: str = ""
    phone: str = ""
    amount: str = ""
    country: str = ""


@as_form
class ZohoLeadConfirmOrder(ZohoCRMBaseLead):
    lead_name: str = Field(..., description='Lead name')
    flow_id: str = Field(..., description='Flow id')
    email: str = Field(..., description='Email')
    phone: str = Field(..., description='Phone')
    package_name: str = Field(..., description='Package Name')
    amount: str = Field(..., description='Amount')
    discount_code: str = Field(..., description='2nd discount code')
    psid: str = Field(..., description='user message id')
    country: str = Field(..., description='Country')


class ZohoSendEventQualifiedLeadToPOSLead(ZohoCRMBaseLead):
    crm_reason_v2: str = ""
    pos_id: str = ""
    shop_id: str = ""

class ZohoSendEventQualifiedLeadToPOSDeal(ZohoCRMBaseDeal):
    sale_level_v2: str = ""
    pos_id: str = ""
    shop_id: str = ""

class ZohoLeadTriggerChangeSubform(CRMBase):
    lead_id: str = ""
    deal_id: str = ""
    package: str = ""
    order_information: str = ""
