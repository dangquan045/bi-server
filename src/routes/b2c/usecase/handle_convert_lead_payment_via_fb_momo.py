import logging
import requests
from src.observability.otel import capture_exception

from src.models.rds import rds_db
from src.models.postgres.b2c import VNPancake
from src.models.elsa_zoho import zoho_services
from src.utils.enviroment import WEBSITE_BASE_URL, X_BI_AUTH

logger = logging.getLogger(__name__)


async def handle_convert_lead_payment_via_fb_momo(data_dict: dict, lead_id, memberships):# Customer infomations
    try:
        customer: dict = data_dict.get("customer")
        emails = customer.get("emails")
        email = emails[0] if len(emails) > 0 else "crm.admin@elsanow.io"
        shipping_address = data_dict.get("shipping_address")
        name = shipping_address.get("full_name", customer.get("name"))
        phone = shipping_address.get("phone_number", "0980000000")

        # creator, apply for Facebook Agents
        creator = data_dict.get("creator", None)
        agent = creator.get("name", None) if creator else None
        lead_source = "Pancake" if agent else "Botcake"

        order_id = data_dict.get("botcake_info").get("order_id")
        request_id = data_dict.get("botcake_info").get("request_id")
        deal_id = zoho_services.convert_lead_to_deal_from_botcake(
            record_id=lead_id,
            payment_method='Momo',
            amount=data_dict.get("total_price"),
            deal_name=name,
            phone=phone,
            email=email
        )
        logger.info(f"convert_lead_to_deal_from_botcake::: {deal_id}")

        # CALL TO WEB
        url = WEBSITE_BASE_URL + "api/botcake-momo"
        payload = {
            'name': name,
            'phone': phone,
            'email': email,
            'crm_id': deal_id,
            'crm_type': 'DEAL',
            'order_id': order_id,
            'request_id': request_id,
            'discount_code': 'VNBOT',
            'price_reducing_code': '',
            'lead_source': lead_source,
            'membership': memberships,
            'amount': data_dict.get("total_price")
        }
        headers = {
            'X-BI-AUTH': X_BI_AUTH,
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36"
        }
        logger.info(f"convert_lead_to_deal_from_botcake::: {payload}")
        response = requests.post(url, headers=headers, data=payload)
        logger.info(f"botcake-momo::: {response}")

        if deal_id:
            VNPancake.create_or_update(
                session=rds_db.session,
                data_object={
                    "pancake_id": str(data_dict.get("id")),
                    "deal_id": deal_id,
                }
            )
        return deal_id

    except Exception as e:
        capture_exception(e)