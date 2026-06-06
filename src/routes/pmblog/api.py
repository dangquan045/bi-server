import logging
from copy import deepcopy
import json

import pendulum
from fastapi import APIRouter, status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from src.utils.helper import id_generator
from src.schemas import b2c as b2c_schemas
from src.models.elsa_zoho import zoho_services
from src.external import notification_server

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

pmblog_router = APIRouter(
    prefix="/e", tags=['APIs'],
    dependencies=[
        # Depends(RateLimiter(times=50, seconds=5))
    ],
)

TEMPLATE_PHATAMTIENGANH_ID = "d-c4751e7230c244e7bbb644e301b8cf6f"
TEMPLATE_GIAOTIEPTIENGANH_ID = "d-1edc7b5df55f44fa8cbec8979ba2a342"

@pmblog_router.post("/zoho_pmblog", status_code=status.HTTP_201_CREATED)
async def pm_blog(body: b2c_schemas.PMBlog):
    try:
        data_dict = body.dict()

        data_dict["id"] = id_generator("PMBLOG")
        data_dict['lead_source'] = data_dict['tracking']['lead_source'] or None

        db_obj = deepcopy(data_dict)
        db_obj.pop("tracking")
        logger.info(f"Request from PMBlogs data >> {db_obj}")

        message = dict(data=data_dict)
        await create_pmblog_record(message)

        return JSONResponse(content=jsonable_encoder(data_dict))
    except Exception as e:
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content=str(e))

async def handle_giaotieptienganh(data_dict: dict):
    document_link = data_dict.get('data').get('document_link')
    document_name = data_dict.get('data').get('document')
    email = data_dict.get('email')

    data = {
        'subject': f"Tải {document_name} từ Giaotieptienganh.vn",
        'email': email,
        'ten_tai_lieu': document_name,
        'link_tai_lieu': document_link
    }
    await notification_server.send_mail_by_sendgrid(
        template_id=TEMPLATE_GIAOTIEPTIENGANH_ID,
        emails=[email],
        data=data,
        sender_name='giaotieptienganh.work@gmail.com',
        cc_emails=['crm.admin@elsanow.io'])

    return JSONResponse(content=jsonable_encoder(data_dict))

async def handle_phatamtienganh(data_dict: dict):
    document_link = data_dict.get('data').get('document_link')
    document_name = data_dict.get('data').get('document')
    email = data_dict.get('email')

    data = {
        'subject': f"Tải {document_name} từ Phatamtienganh.vn",
        'email': email,
        'ten_tai_lieu': document_name,
        'link_tai_lieu': document_link
    }
    await notification_server.send_mail_by_sendgrid(
        template_id=TEMPLATE_PHATAMTIENGANH_ID,
        emails=[email],
        data=data,
        sender_name='phatamtienganh.vn@gmail.com',
        cc_emails=['crm.admin@elsanow.io'])

    return JSONResponse(content=jsonable_encoder(data_dict))


async def create_pmblog_record(data: dict):
    nested_data = data["data"]

    page_hostname: str = nested_data["data"]["page_host_name"]
    page_hostname = page_hostname[:-1] if page_hostname.startswith("/") else page_hostname
    page_path: str = nested_data["data"]["page_path"]
    page_path = page_path.replace("/", "")
    page_category = nested_data["data"]["page_category"]
    segment = nested_data["data"]["page_segment"]
    level_genral = nested_data["data"].get("level_genral", None)
    levels = nested_data["data"].get("levels", None)
    scores = nested_data["data"].get("scores", None)
    sentences_result = nested_data["data"].get("sentences_result", None)
    document = nested_data["data"].get("document", None)
    document_link = nested_data["data"].get("document_link", None)
    relevant_document = nested_data["data"].get("relevant_document", None)
    relevant_document_link = nested_data["data"].get("relevant_document_link", None)
    email = nested_data.get("email", "crm.admin@elsanow.io")
    name = nested_data.get("full_name")
    phone = nested_data["data"].get("phone", None)
    note = nested_data["data"].get("note", None)
    full_name = name if name else email.split("@")[0]

    tracking: dict = nested_data.get("tracking")
    TRACKING_PARAMS = {
        "Lead_Source": tracking.get("lead_source", ""),
        "Source_List": tracking.get("lead_source", ""),
        "UTM_Medium_1": tracking.get("utm_medium", ""),
        "UTM_Source": tracking.get("utm_source", ""),
        "UTM_Campaign": tracking.get("utm_campaign", ""),
        "UTM_Content": tracking.get("utm_content", ""),
        "UTM_Term": tracking.get("utm_term", ""),
        "campaign_id": tracking.get("campaign_id", ""),
        "adset_id": tracking.get("adset_id", ""),
        "ads_id": tracking.get("ads_id", ""),
        "GCLID_Field": tracking.get("gclid_field", ""),
        "FBCLID_Field": tracking.get("_fbc", ""),
        "fbp": tracking.get("_fbp", ""),
        "ga": tracking.get("_ga", ""),
        "gid": tracking.get("_gid", ""),
        "browser_id": tracking.get("browser_id", ""),
        "visits": tracking.get("visits", ""),
        "user_ip": tracking.get("user_ip", ""),
        "discount_code": tracking.get("discount_code", ""),
        "placement": tracking.get("placement", "")
    }

    crm_insert_data = {
        "data": [
            {
                "Created_Date": pendulum.now(tz='Asia/Ho_Chi_Minh').to_date_string(),
                "Name": full_name,
                "Email": email,
                "Phone": phone,
                "Note": note,
                "Internal_ID": nested_data["id"],
                "Page_Hostname": page_hostname,
                "Page_Path": page_path,
                "Page_Category": page_category,
                "Segment": segment,
                "level_genral": level_genral,
                "level": levels,
                "scores": scores,
                "sentences_result": sentences_result,
                "document": document,
                "document_link": document_link,
                "relevant_document": relevant_document,
                "relevant_document_link": relevant_document_link,
                "activation_code": '',
                **TRACKING_PARAMS
            }
        ]
    }
    try:
        zoho_services.create_custom_record_handler("PMBlogs", crm_insert_data)
        return JSONResponse(content={"message": "PMBlogs record created successfully"})
    except Exception as e:
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content=str(e))