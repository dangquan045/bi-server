import logging
import datetime
from src.observability.otel import capture_exception
from src.models.rds import rds_db
from src.models.postgres.b2c import VNPancake
from src.models.elsa_zoho import zoho_services, zoho_helpers
from .common import get_address_details

logger = logging.getLogger(__name__)

async def handle_convert_lead(data_dict: dict, lead_id, payment_method, lead_owner_id):
    try:
        customer: dict = data_dict.get("customer")
        shipping_address = data_dict.get("shipping_address")
        name = shipping_address.get("full_name", customer.get("name"))
        valid_phone = zoho_helpers.check_phone(shipping_address.get("phone_number"))
        phone = valid_phone if valid_phone else "0980000000"
        emails = customer.get("emails")
        email = emails[-1] if len(emails) > 0 else "crm.admin@elsanow.io"
        last_update = data_dict.get("status_history", [])[-1]
        if last_update:
            TODAY_STRING = last_update.get("updated_at")[:10]
        else:
            TODAY = datetime.date.today()
            TODAY_STRING = TODAY.strftime("%Y-%m-%d")

        deal_id = zoho_services.convert_lead_to_deal(
            record_id=lead_id,
            payment_method=payment_method,
            amount=data_dict.get("total_price"),
            deal_name=name,
            phone=phone,
            email=email,
            lead_owner_id=lead_owner_id,  # assign to CRM Super Admin
        )

        # Get information deal address
        DEAL_INFORMATION = await get_address_details(shipping_address)
        
        if deal_id:
            zoho_services.update_crm_fields(record_id=deal_id,
                                            field_value={
                                                "Stage": "Closed Won",
                                                "Closing_Date": TODAY_STRING,
                                                **DEAL_INFORMATION
                                            },
                                            _type="DEAL")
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
