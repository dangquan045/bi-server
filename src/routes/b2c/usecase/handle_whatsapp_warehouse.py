import logging
from src.observability.otel import capture_exception

from src.models.rds import rds_db
from src.models.postgres.b2c import VNPancake
from src.models.elsa_zoho import zoho_services, zoho_helpers
from .common import __parse_items, __get_vnd_currency_rate, __get_prefix, __gen_subform_data, get_psid_from_pos

logger = logging.getLogger(__name__)

async def handle_whatsapp_warehouse(data_dict: dict, lead_owner_id: int):
    logger.info(f'Handle Whatsapp >> CREATE >> {data_dict}')
    record_id = data_dict.get("id")
    prefix, country = __get_prefix(data_dict.get("order_currency"))
    # parse package
    items = data_dict.get("items", None)
    total_e3, package, package_name = __parse_items(items, country)

    # fanpage
    page = None if not data_dict.get("page") else data_dict.get("page").get("name", None)
    note = data_dict.get("note")

    # Customer infomations
    customer: dict = data_dict.get("customer")
    emails = customer.get("emails")
    email = emails[-1] if len(emails) > 0 else "crm.admin@elsanow.io"
    creator = data_dict.get("creator", None)
    agent = creator.get("name", None) if creator else None
    shipping_address = data_dict.get("shipping_address")
    name = shipping_address.get("full_name", customer.get("name"))
    phone = shipping_address.get("phone_number", "0980000000")

    messenger_user_id = customer.get("fb_id")
    gender = customer.get("gender", None)
    # date_of_birth = customer.get("date_of_birth", None)

    conversation_id = data_dict.get("conversation_id", None)
    utm_term = get_psid_from_pos(conversation_id)

    # Insert lead into CRM
    ad_id = data_dict.get("ad_id", None)
    campaign_id = ""
    campaign_name = ""
    adset_id = ""
    adset_name = ""
    utm_source = "Facebook_"
    ads_id = ""
    ads_name = ""

    if ad_id and ad_id.isnumeric():
        campaign_id, campaign_name, adset_id, adset_name, ads_id, ads_name = zoho_helpers.get_fb_ad_info(ad_id)
    else:
        campaign_name = "FA10_WA_Inbox"

    vnd_rate = await __get_vnd_currency_rate(data_dict.get("order_currency", "VND"))
    total_amount = vnd_rate * int(data_dict.get("total_price", 0))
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
                "UTM_Source": utm_source,
                "UTM_Term": f"wa_{utm_term}",
                "campaign_id": campaign_id,
                "UTM_Medium_1": campaign_name,
                "adset_id": adset_id,
                "Country": country,
                "UTM_Campaign": adset_name,
                "ads_id": ads_id,
                "UTM_Content": ads_name,
                "Owner": lead_owner_id,
                "POS_ID": str(record_id),
                "Shop_ID": str(data_dict.get('shop_id', '')),
                "Source_List": utm_source,
                "Lead_Source": "Pancake",
                "Agents": agent,
                "Note": note[:200],
                "Discount_Code_Selling_Price": prefix,
                "Order_Information": subform_data,
            }
        ]
    }

    try:
        lead_id = zoho_services.create_lead_handler(crm_insert_data)

        if lead_id:
            logger.info(f"Whatsapp warehouse insert success lead_id is >> {lead_id}")
            clean_data = {"items": data_dict.get("items", [])}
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

