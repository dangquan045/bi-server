import json
import logging
import time
from datetime import datetime
from fastapi import APIRouter, Depends, status, Request
from fastapi.responses import JSONResponse
from src.observability.otel import capture_exception

from src.utils.aws.boto import post_dict_data_to_s3
from src.models.rds import rds_db
from src.models.postgres.b2c import VNPancake
from src.models.elsa_zoho import zoho_services
from .usecase.handle_facebook_warehouse import handle_facebook_warehouse
from .usecase.handle_shopee_warehouse import handle_shopee_warehouse
from .usecase.handle_zalo_warehouse import handle_zalo_warehouse
from .usecase.handle_lazada_warehouse import handle_lazada_warehouse
from .usecase.handle_tiki_warehouse import handle_tiki_warehouse
from .usecase.handle_whatsapp_warehouse import handle_whatsapp_warehouse
from .usecase.handle_line_warehouse import handle_line_warehouse
from .usecase.handle_convert_lead import handle_convert_lead
from .usecase.handle_convert_lead_payment_via_fb_momo import handle_convert_lead_payment_via_fb_momo
from .usecase.common import __convert_package_order_to_string, get_user_by_email
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/e",
    tags=["api"]
)

ECOM_STATUS = "READY_TO_SHIP"
POS_ORDER_STATUS_NEW = 0
POS_ORDER_STATUS_SUCCESS = 3
POS_ORDER_STATUS_CANCEL = 6
WHITELIST_WAREHOUSE = ["Facebook", "Shopee", "Lazada", "Zalo", "Tiki", "Whatsapp", "Line Thailand"]

@router.post("/vn_chatbot_poscake", status_code=status.HTTP_201_CREATED)
async def vn_chatbot_poscake(
        request: Request
):
    body = await request.body()

    data_dict: dict = json.loads(body.decode("utf-8"))
    lead_owner_id = 3360854000000161021
    assigning_care = data_dict.get("assigning_care")
    if assigning_care:
        user = get_user_by_email(assigning_care.get("email"))
        if user:
            lead_owner_id = user.get("id")

    pos_event_type: str = data_dict.get("event_type")
    record_id = data_dict.get("id")
    items = data_dict.get("items", None)
    if not items:
        logger.warning(f"No items found. {record_id}")
        return JSONResponse(content="No content", status_code=status.HTTP_204_NO_CONTENT)

    warehouse_info: dict = data_dict.get("warehouse_info", None)
    warehouse_name = warehouse_info.get("name", None) if warehouse_info else None
    is_canceled = True if data_dict.get("status") == POS_ORDER_STATUS_CANCEL else False
    now = datetime.now()
    current_time = now.strftime("%H-%M-%S")
    _status = data_dict.get("status", None)
    try:
        post_dict_data_to_s3(data_dict, f"pos_{warehouse_name}_{pos_event_type}_{record_id}_{current_time}")
    except Exception as e:
        logger.error(f"Could not connect to the S3, {str(e)}")

    if pos_event_type.lower() in ["create"]:
        # if not warehouse_info or warehouse_name not in tuple(WHITELIST_WAREHOUSE):
        #     logger.warning(f"{record_id} - warehouse is not in WHITELIST_WAREHOUSE, found {warehouse_info} skip..")
        #     return JSONResponse(status_code=status.HTTP_200_OK)

        if warehouse_name == "Facebook":
            return await handle_facebook_warehouse(data_dict, lead_owner_id)
        elif warehouse_name == "Zalo":
            return await handle_zalo_warehouse(data_dict, is_canceled, lead_owner_id)
        elif warehouse_name.lower() == "whatsapp":
            return await handle_whatsapp_warehouse(data_dict, lead_owner_id)
        elif "line" in warehouse_name.lower():
            return await handle_line_warehouse(data_dict, lead_owner_id)
        elif warehouse_name == "Tiki":
            if _status == POS_ORDER_STATUS_SUCCESS:
                lead_id = await handle_tiki_warehouse(data_dict, lead_owner_id)
                time.sleep(0.3)
                payment_method = 'tiki-payonline'
                if lead_id:
                    deal_id = await handle_convert_lead(data_dict, lead_id, payment_method, lead_owner_id)
                    logger.info(f"Converted lead_id: {lead_id} to deal: {deal_id}")
                return None
        else:
            logger.warning(f"No warehouse found: {warehouse_name}")
            return "No warehouse mapped!"

    if pos_event_type == "update":
        logger.info(f"event_type UPDATE :::<< {data_dict}")
        botcake_info = data_dict.get("botcake_info")
        transfer_money = data_dict.get("transfer_money")

        if warehouse_name == "Facebook" and botcake_info is not None and transfer_money != 0:
            pancake = VNPancake.get_object_by_pancake_id(db_session=rds_db.session, pancake_id=str(record_id))
            logger.info(f"update to pancake:::<< {pancake}")

            if not pancake:
                return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=f"Not found pancake_id")

            lead_id = pancake.get('lead_id')
            if is_canceled:
                return await handle_cancel_lead(lead_id)
            else:
                data = pancake.get('data')
                memberships = __convert_package_order_to_string(data)
                return await handle_convert_lead_payment_via_fb_momo(data_dict, lead_id, memberships)

        elif warehouse_name == "Lazada":
            if _status == POS_ORDER_STATUS_SUCCESS:
                lead_id = await handle_lazada_warehouse(data_dict, lead_owner_id)
                time.sleep(0.3)
                payment_method = 'lazada-payonline'
                if lead_id:
                    return await handle_convert_lead(data_dict, lead_id, payment_method, lead_owner_id)
        elif warehouse_name == "Shopee":
            if _status == POS_ORDER_STATUS_SUCCESS:
                lead_id = await handle_shopee_warehouse(data_dict, lead_owner_id)
                time.sleep(0.3)
                payment_method = 'shopee-payonline'
                if lead_id:
                    return await handle_convert_lead(data_dict, lead_id, payment_method, lead_owner_id)
        elif warehouse_name == "Tiki":
            if _status == POS_ORDER_STATUS_SUCCESS:
                lead_id = await handle_tiki_warehouse(data_dict, lead_owner_id)
                time.sleep(0.3)
                payment_method = 'tiki-payonline'
                if lead_id:
                    deal_id = await handle_convert_lead(data_dict, lead_id, payment_method, lead_owner_id)
                    logger.info(f"Converted lead_id: {lead_id} to deal: {deal_id}")
                return None

async def handle_cancel_lead(lead_id):
    try:
        zoho_services.update_crm_fields(record_id=lead_id,
                                        field_value={
                                            "Sale_Level_V2": "3",
                                            "Sub_Level_V2": "C_3.2"
                                        },
                                        _type='LEAD')
        logger.info(f"Updated lead_id {lead_id} to cancel")
        return JSONResponse(content="OK", status_code=status.HTTP_200_OK)
    except Exception as e:
        capture_exception(e)