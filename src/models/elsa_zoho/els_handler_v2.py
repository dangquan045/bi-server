import logging

ELS = {
    'GENERAL_ELS': [
        'Organic',
        'FB_FA',
        'FB_FA1',
        'FB_FA2',
        'FB_FA3',
        'FB_FA4',
        'FB_FA5',
        'FB_FA6',
        'FB_Inbox',
        'FB_LEADFORM',
        'FB_Chatbot_Paid',
        'FB_Chatbot_Organic',
        'FB_DynamicAds',
        'FB_Other',
        'GG_YT',
        'GG_SEM',
        'AppSpecial',
        'SaleTeam',
        'CCAds',
        'Affiliate',
        'Promotions',
        'BD',
        'UpSales',
        'Subscribes',
        'EmailMKT',
        'QUANTITY',
        'BrandMKT',
        'KOL/Influencers',
        'Shopee',
        'Partnership',
        'ZaloOA'
        ],
    'CAMPAIGN_TESTING': [
        'CampaignK12',
    ]
}

LS_LEAD_FORM = ["LEAD_FORM", "Camp-MediaPilot"]
LS_LEAD_FORM_K12 = ["LEAD_FORM_K12"]
LS_AFF = ["aff", "bd", "at"]
LS_PROMOTION = ["pro", "lp22-a_", "growth"]
CHATBOT = ["CB_MSG", "CB_RMK", "CB_DIRECT", "ManyChat"]
EHUB = ["LP-Ehub"]
APP_SPECIAL = ["APPSPECIALVN", "AppSpecial", "HolidaySpecialVN", "WelcomeSpecial", "HolidaySpecial", "EmailSpecial"]
ADS_UTM_SOURCE = ["GoogleSEM_", "Facebook_", "Coccoc_"]
B2B_SOURCE = ["Affiliate", "BD"]
UTM_SOURCE_PARSERS = ["coccoc", "cpc", "facebook_inbox", "chatbot", "homepage", "organic", "undefined", "emailmkt", ""]
BRAND_LEAD_SOURCE = ["LP-1Month", "LP-TIKTOK", "LP-TIKTOKT7"]
LEAD_SOURCE_ORGANIC = ["lp1", "homepage", "organic", "undefined", "blog", ""]
LP_ORGANIC = ["QUANTITY", "LP1-SEO", "LP-TAPTAP", "LP-VinID", "LP24-TIKTOK", "LP-OXFORD-NEW-USER"]

LEAD_SOURCE_TIKTOK = ["LP24-TIKTOK"]

UTM_SOURCE_GSEM = ["GoogleSEM_"]
UTM_SOURCE_GYT = ["YT_", "GoogleYT_"]
UTM_SOURCE_FBINBOX = ["Facebook_Inbox"]
UTM_SOURCE_FBADS = ["Facebook_", "Facebook1_", "Facebook"]
UTM_SOURCE_CHATBOT = ["Chatbot"]
UTM_SOURCE_CCADS = ["coccoc", "cpc"]
UTM_SOURCE_EMAIL_MKT = ["EmailMKT"]
UTM_SOURCE_BRANDMKT = ["BMSocical"]

LEAD_SOURCE_CAMPAIGN_K12 = ["LEAD_FORM_K12", "LP-K12"]


def handle_lead_els_v2(
        record_id: str,
        current_lead_els: str,
        lead_lead_source: str = "",
        lead_utm_source: str = "",
        lead_utm_medium: str = ""):
    els_value_v2 = "Undefined"
    if not lead_lead_source.startswith('Hubspot_'):
        els_value_v2 = utm_source_parser(lead_utm_source, lead_lead_source, lead_utm_medium)
    elif lead_lead_source.startswith('Hubspot_'):
        els_value_v2 = "BD_Referral"
    logging.info(f"Handle record {record_id} | {els_value_v2} <<=== {current_lead_els}")

    return els_value_v2


def utm_medium_parser(lead_utm_medium: str) -> str:
    campaign_prefix = lead_utm_medium[:3]
    if campaign_prefix.startswith("GA_"):
        return "GG_SEM"
    elif campaign_prefix.startswith("YT_"):
        return "GG_YT"
    elif campaign_prefix.startswith("FA_"):
        return "FB_FA"
    elif lead_utm_medium.__contains__("campaign.name"):
        return "FB_DynamicAds"
    elif lead_utm_medium.lower().__contains__("cpc") or lead_utm_medium.lower().__contains__("coccoc"):
        return "CCAds"
    elif lead_utm_medium == "Undefined" or lead_utm_medium == "":
        return "Undefined"
    else:
        return "FB_" + campaign_prefix


def __lead_source_facebook(lead_lead_source: str, lead_utm_medium: str):
    if lead_lead_source in tuple(LS_LEAD_FORM):
        return "FB_LEADFORM"
    elif lead_lead_source in LEAD_SOURCE_CAMPAIGN_K12:
        return "CampaignK12"
    elif lead_lead_source in tuple(["ManyChat", "Botcake"]):
        return "FB_FA4"
    elif lead_lead_source == "CB_DIRECT":
        return "FB_Chatbot_Organic"
    else:
        if lead_utm_medium.__contains__("campaign.name"):
            return "FB_Other"
        elif lead_utm_medium.startswith("FA"):
            return "FB_" + lead_utm_medium[:3]
        else:
            return "FB_Other"


def __lead_source_parser(lead_lead_source: str, _utm_source: str):
    if lead_lead_source in APP_SPECIAL:
        return "AppSpecial"
    elif lead_lead_source in tuple(LEAD_SOURCE_CAMPAIGN_K12):
        return "CampaignK12"
    elif lead_lead_source.lower().startswith(tuple(LS_AFF)):
        return "Affiliate"
    elif lead_lead_source == "SaleTeam":
        return "SaleTeam"
    elif lead_lead_source.lower().startswith("ups"):
        return "UpSales"
    elif lead_lead_source.lower() == "subscribes":
        return "Subscribes"
    elif lead_lead_source.lower().startswith(tuple(LS_PROMOTION)):
        return "Promotions"
    elif lead_lead_source in BRAND_LEAD_SOURCE:
        return "Brand-MKT"
    elif lead_lead_source.lower().startswith("lpkol"):
        return "KOL/Influencers"
    elif lead_lead_source.lower() in LEAD_SOURCE_ORGANIC:
        return "Organic"
    elif lead_lead_source in LP_ORGANIC:
        return "Organic"
    elif _utm_source == "":
        return "Organic"
    else:
        return "Undefined"


def utm_source_parser(lead_utm_source: str, lead_lead_source: str = '', lead_utm_medium: str = '') -> str:
    if lead_utm_source.lower().startswith(tuple(UTM_SOURCE_CCADS)):
        return "CCAds"
    elif lead_utm_source.lower().startswith("shopee"):
        return "Shopee"
    elif lead_utm_source.lower().startswith("zalooa"):
        return "ZaloOA"
    elif lead_utm_source.startswith(tuple(UTM_SOURCE_BRANDMKT)):
        return "BrandMKT"
    elif lead_utm_source.startswith(tuple(UTM_SOURCE_EMAIL_MKT)):
        return "EmailMKT"
    elif lead_utm_source.startswith(tuple(UTM_SOURCE_FBINBOX)):
        return "FB_Inbox"
    elif lead_utm_source.startswith(tuple(UTM_SOURCE_GSEM)):
        return "GG_SEM"
    elif lead_utm_source.startswith(tuple(UTM_SOURCE_GYT)):
        return "GG_YT"
    elif lead_utm_source.startswith(tuple(UTM_SOURCE_CHATBOT)):
        return "FB_Chatbot_Organic"
    elif lead_utm_source.startswith(tuple(UTM_SOURCE_FBADS)):
        return __lead_source_facebook(lead_lead_source, lead_utm_medium)
    elif lead_utm_source.lower() in ["homepage", "organic", "blog"] or lead_lead_source.lower().__contains__("seo"):
        return "Organic"
    elif lead_utm_source.lower().startswith("seo") or lead_utm_source == 'SEO':
        return "Organic"
    elif lead_lead_source == "" and lead_lead_source == "SaleTeam":
        return "SaleTeam"
    elif lead_utm_source.lower().startswith("crm"):
        return "Promotions"
    elif lead_utm_source.lower() == "tiktok_lf":
        return "TikTok_LEADFORM"
    elif lead_utm_source.lower().startswith("tiktok"):
        return "Tiktok"
    elif lead_utm_source.lower().startswith("partnership"):
        return "Partnership"
    else:
        return __lead_source_parser(lead_lead_source, lead_utm_source)


if __name__ == '__main__':
    logging.info(handle_lead_els_v2(
        '12312123123213',
        'UNNN',
        "Shopee",
        "Shopee",
        "Undefined"
    ))