import logging
from src.observability.otel import capture_exception

from src.models.rds import rds_db
from src.models.postgres.b2c import VNPancake
from src.models.elsa_zoho import zoho_services
from .common import __parse_items, __get_vnd_currency_rate, __gen_subform_data, __get_prefix

logger = logging.getLogger(__name__)

async def handle_zalo_warehouse(data_dict: dict, is_canceled: bool = False, lead_owner_id: int = 3360854000000161021):
    logger.info(f'Handle Zalo >> CREATE >> {data_dict}')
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
    phone = shipping_address.get("phone_number", "0980000000")

    messenger_user_id = customer.get("fb_id")
    gender = customer.get("gender", None)

    lead_source = "Pancake" if agent else "Botcake"
    C3_sale_level = {
        "Sale_Level_V2": "3",
        "Sub_Level_V2": "C_3.2"
    }
    vnd_rate = await __get_vnd_currency_rate(data_dict.get("order_currency", "VND"))
    total_amount = vnd_rate * data_dict.get("total_price", 0)
    subform_data = __gen_subform_data(items, vnd_rate)

    CANCEL_SALE_LEVEL = C3_sale_level if is_canceled else {}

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
                "UTM_Source": "ZaloOA",
                "Source_List": "ZaloOA",
                "Lead_Source": lead_source,
                "Country": country,
                "Agents": agent,
                "Discount_Code_Selling_Price": prefix,
                "Note": note[:200],
                "Owner": lead_owner_id,
                "POS_ID": str(record_id),
                "Shop_ID": str(data_dict.get('shop_id', '')),
                "Order_Information": subform_data,
                **CANCEL_SALE_LEVEL
            }
        ]
    }

    try:
        lead_id = zoho_services.create_lead_handler(crm_insert_data)
        logger.info(f"zalo insert success lead_id >> {lead_id}")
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

