import logging
from src.observability.otel import capture_exception

from src.models.rds import rds_db
from src.models.postgres.b2c import VNPancake
from src.models.elsa_zoho import zoho_services, zoho_helpers
from .common import __parse_items, __get_vnd_currency_rate, __gen_subform_data, __get_prefix

logger = logging.getLogger(__name__)

async def handle_line_warehouse(data_dict: dict, lead_owner_id: int):
    logger.info(f'Handle Line >> CREATE >> {data_dict}')
    record_id = data_dict.get("id")
    prefix, country = __get_prefix(data_dict.get("order_currency"))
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
    gender = customer.get("gender", None)
    shipping_address: dict = data_dict.get("shipping_address")
    name = shipping_address.get("full_name", customer.get("name"))
    valid_phone = zoho_helpers.check_phone(shipping_address.get("phone_number"))
    phone = valid_phone if valid_phone else "0980000000"
    full_address = shipping_address.get("full_address")
    vnd_rate = await __get_vnd_currency_rate(data_dict.get("order_currency", "VND"))
    total_amount = vnd_rate * data_dict.get("total_price", 0)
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
                "messenger_user_id": str(record_id),
                "Gender": gender,
                "Agents": agent,
                "Fanpages": page,
                "Owner": lead_owner_id,
                "Country": country,
                "Street": full_address,
                "UTM_Source": "Line_Inbox",
                "Lead_Source": "Pancake",
                "Discount_Code_Selling_Price": prefix,
                "Entity_Lead_Source": "Line",
                "POS_ID": str(record_id),
                "Shop_ID": str(data_dict.get('shop_id', '')),
                "Note": note[:200] if note is not None else '',
                "Order_Information": subform_data,
            }
        ]
    }
    try:
        lead_id = zoho_services.create_lead_handler(crm_insert_data)

        if lead_id:
            logger.info(f"Line warehouse insert success lead_id is >> {lead_id}")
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
