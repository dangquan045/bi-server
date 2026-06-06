import logging

from fastapi import status
from fastapi.responses import JSONResponse
from src.observability.otel import capture_exception

from src.models.rds import rds_db
from src.models.postgres.b2c import VNPancake
from src.models.elsa_zoho import zoho_services, zoho_helpers
from .common import __parse_items, __get_vnd_currency_rate, __gen_subform_data, __get_prefix

logger = logging.getLogger(__name__)

async def handle_tiki_warehouse(data_dict: dict, lead_owner_id: int):
    logger.info(f'Handle Tiki >> CREATE >> {data_dict}')
    record_id = data_dict.get("id")
    prefix, country = __get_prefix(data_dict.get("order_currency"))
    items = data_dict.get("items", None)
    total_e3, package, package_name = __parse_items(items, country)

    # fanpage
    page = None if not data_dict.get("page") else data_dict.get("page").get("name", None)

    # Customer infomations
    customer: dict = data_dict.get("customer")
    email = "crm.admin@elsanow.io"
    creator = data_dict.get("creator", None)
    agent = creator.get("name", None) if creator else None
    gender = customer.get("gender", None)
    shipping_address: dict = data_dict.get("shipping_address")
    name = shipping_address.get("full_name", customer.get("name"))
    phone = "0980000000"
    full_address = shipping_address.get("full_address")
    vnd_rate = await __get_vnd_currency_rate(data_dict.get("order_currency", "VND"))
    total_discount = vnd_rate * data_dict.get("total_discount", 0)
    subform_data = __gen_subform_data(items, vnd_rate, total_discount)
    total_amount = sum(data.get("Total_Amount", 0) for data in subform_data)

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
                "Fanpages": page,
                "Country": country,
                "Owner": lead_owner_id,
                "Street": full_address,
                "Agents": agent,
                "UTM_Source": "Tiki",
                "Discount_Code_Selling_Price": prefix,
                "Lead_Source": "Ecom_Tiki",
                "Entity_Lead_Source": "Tiki",
                "POS_ID": str(record_id),
                "Shop_ID": str(data_dict.get('shop_id', '')),
                "Order_Information": subform_data,
            }
        ]
    }

    try:
        # Create and associate lead to Tiki Account
        lead_id = zoho_services.create_lead_handler(crm_insert_data)
        logger.info(f"Created lead_id {lead_id} from warehouse Tiki")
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

