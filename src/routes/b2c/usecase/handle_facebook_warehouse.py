import logging
from src.observability.otel import capture_exception
from src.models.rds import rds_db
from src.models.postgres.b2c import VNPancake
from src.models.elsa_zoho import zoho_services
from .common import __parse_items, __get_vnd_currency_rate, __get_prefix, __parse_data_pos_to_object, __gen_subform_data, get_psid_from_pos

logger = logging.getLogger(__name__)

async def handle_facebook_warehouse(data_dict: dict, lead_owner_id: int):
    logger.info(f'Handle FB >> CREATE >> {data_dict}')
    record_id = data_dict.get("id")
    prefix, country = __get_prefix(data_dict.get("order_currency"))
    # parse package
    items = data_dict.get("items", None)
    total_e3, package, package_name = __parse_items(items, country)

    # creator, apply for Facebook Agents
    creator = data_dict.get("creator", None)
    agent = creator.get("name", None) if creator else None

    # fanpage
    page = None if not data_dict.get("page") else data_dict.get("page").get("name", None)
    note = data_dict.get("note")

    # Customer infomations
    customer: dict = data_dict.get("customer")
    emails = customer.get("emails")
    email = emails[-1] if len(emails) > 0 else "crm.admin@elsanow.io"
    shipping_address = data_dict.get("shipping_address")
    name = shipping_address.get("full_name", customer.get("name"))
    phone = shipping_address.get("phone_number", "098000000")

    conversation_id = data_dict.get("conversation_id", None)
    utm_term = get_psid_from_pos(conversation_id)

    messenger_user_id = customer.get("fb_id")
    gender = customer.get("gender", None)
    # date_of_birth = customer.get("date_of_birth", None)

    # Insert lead into CRM
    ad_id = data_dict.get("ad_id", None)
    post_id = data_dict.get("post_id", None)
    campaign_id = ""
    campaign_name = ""
    adset_id = ""
    adset_name = ""
    utm_source = ""
    ads_name = ""

    if ad_id:
        campaign_name = "FA4_"
        utm_source = "Facebook_"
    if prefix == "VNBOT":
        # if ad_id is None:
        #     campaign_id, campaign_name, adset_id, adset_name, ads_id, ads_name = ("",) * 6
        #     utm_source = "Facebook_Inbox"
        if ad_id is None and post_id is None:
            utm_source = "Facebook_Inbox"
        if ad_id is None and post_id is not None:
            # UTM Source: Facebook_
            utm_source = "Facebook_"
            # UTM Medium is FA4_Comment-Chatbot
            campaign_name = "FA4_Comment-Chatbot"
            # UTM_Campaign is FA4_Comment-Chatbot
            adset_name = "FA4_Comment-Chatbot"
            # UTM_Content is FA4_Comment-Chatbot
            ads_name = "FA4_Comment-Chatbot"
    elif country == "Thailand":
        campaign_name = "FA8_"
        # if ad_id is None:
        #     campaign_id, campaign_name, adset_id, adset_name, ads_id, ads_name = ("",) * 6
        #     utm_source = "Facebook_Inbox"
        if ad_id is None and post_id is None:
            utm_source = "Facebook_Inbox"
        if ad_id is None and post_id is not None:
            # UTM Source: Facebook_
            utm_source = "Facebook_"
            # UTM Medium is FA4_Comment-Chatbot
            campaign_name = "FA8_Comment-Chatbot"
            # UTM_Campaign is FA4_Comment-Chatbot
            adset_name = "FA8_Comment-Chatbot"
            # UTM_Content is FA4_Comment-Chatbot
            ads_name = "FA8_Comment-Chatbot"
    elif country == "Indonesia":
        # if ad_id is None:
        #     campaign_id, campaign_name, adset_id, adset_name, ads_id, ads_name = ("",) * 6
        #     utm_source = "Facebook_Inbox"
        if ad_id is None and post_id is None:
            utm_source = "FA10_WA_Inbox"
        if ad_id is None and post_id is not None:
            # UTM Source: Facebook_
            utm_source = "Facebook_"
            # UTM Medium is FA10_Comment-Chatbot
            campaign_name = "FA10_Comment-Chatbot"
            # UTM_Campaign is FA10_Comment-Chatbot
            adset_name = "FA10_Comment-Chatbot"
            # UTM_Content is FA10_Comment-Chatbot
            ads_name = "FA10_Comment-Chatbot"
    elif country == "Taiwan":
        # if ad_id is None:
        #     campaign_id, campaign_name, adset_id, adset_name, ads_id, ads_name = ("",) * 6
        #     utm_source = "Facebook_Inbox"
        if ad_id is None and post_id is None:
            utm_source = "Facebook_Inbox"
        if ad_id is None and post_id is not None:
            # UTM Source: Facebook_
            utm_source = "Facebook_"
            # UTM Medium is FA4_Comment-Chatbot
            campaign_name = "FATW_Comment-Chatbot"
            # UTM_Campaign is FA4_Comment-Chatbot
            adset_name = "FATW_Comment-Chatbot"
            # UTM_Content is FA4_Comment-Chatbot
            ads_name = "FATW_Comment-Chatbot"
    elif country == "Hongkong":
        if ad_id is None and post_id is None:
            utm_source = "Facebook_Inbox"
        if ad_id is None and post_id is not None:
            utm_source = "Facebook_"
            campaign_name = "FAHK_Comment-Chatbot"
            adset_name = "FAHK_Comment-Chatbot"
            ads_name = "FAHK_Comment-Chatbot"
    elif country == "Japan":
        if ad_id is None and post_id is None:
            utm_source = "Facebook_Inbox"
        if ad_id is None and post_id is not None:
            utm_source = "Facebook_"
            campaign_name = "FAJP_Comment-Chatbot"
            adset_name = "FAJP_Comment-Chatbot"
            ads_name = "FAJP_Comment-Chatbot"

    lead_source = "Pancake" if agent else "Botcake"
    vnd_rate = await __get_vnd_currency_rate(data_dict.get("order_currency", "VND"))
    total_amount = vnd_rate * int(data_dict.get("total_price", 0))
    data_pos = __parse_data_pos_to_object(data_dict)
    subform_data = __gen_subform_data(items, vnd_rate)

    crm_insert_data = {
        "data": [
            {
                "Last_Name": name,
                "Phone": phone,
                "Email": email,
                "Package": package,
                "quantity_package": package,
                "Amount": round(total_amount),
                "total_e3": total_e3,
                "Package_Name": package_name,
                "messenger_user_id": messenger_user_id,
                "Gender": gender,
                "Fanpages": page,
                "Country": country,
                "UTM_Source": utm_source,
                "UTM_Term": utm_term,
                "campaign_id": campaign_id,
                "UTM_Medium_1": campaign_name,
                "adset_id": adset_id,
                "UTM_Campaign": adset_name,
                "ads_id": ad_id,
                "UTM_Content": ads_name,
                "POS_ID": str(record_id),
                "Owner": lead_owner_id,
                "Source_List": utm_source,
                "Lead_Source": lead_source,
                "Agents": agent,
                # Prefix
                "Discount_Code_Selling_Price": data_pos.get('prefix'),
                # 2nd Discount code
                "Discount_Code": data_pos.get('discount_code'),
                "Shop_ID": str(data_dict.get('shop_id', '')),
                "Note": note[:200] if note is not None else '',
                "Order_Information": subform_data,
            }
        ]
    }

    try:
        lead_id = zoho_services.create_lead_handler(crm_insert_data)
        logger.info(f"facebook_warehouse insert success lead_id is >> {lead_id}")
        clean_data = {"items": data_dict.get("items", [])}
        if lead_id:
            VNPancake.create_or_update(
                session=rds_db.session,
                data_object={
                    "pancake_id": str(record_id),
                    "lead_id": lead_id,
                    "data": clean_data
                }
            )
        return lead_id
    except Exception as e:
        capture_exception(e)
