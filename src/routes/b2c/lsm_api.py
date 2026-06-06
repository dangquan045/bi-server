import json
import logging
from urllib.parse import urljoin

import pendulum
from fastapi import APIRouter, status, Request
from fastapi.responses import JSONResponse

from src.async_client import AsyncClient
from src.utils.enviroment import LSM_URL, API_KEY, API_KEY_NAME, WEBHOOK_ZOHO_TOKEN
from src.models.rds import rds_db
from src.models.postgres.b2c import LeadScoringTable
from src.models.elsa_zoho import zoho_constants
from src.models.elsa_zoho.els_handler_v2 import handle_lead_els_v2
from src.models.elsa_zoho.lead_agent_handler import (
    get_phone_type,
    get_browser_type,
    get_os_version
)
from src.models.elsa_zoho.lead_phone_handler import (
    convert_phone_number,
    telco_company
)
from src.models.elsa_zoho.zoho_services import update_crm_fields
from src.schemas.lsm import LeadScoringModels, DealScoringModels
from src.utils.helper import convert_body_to_dict
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
router = APIRouter(prefix="/b2c")

LSM_VERSION = "v1.1"
_LSM_URL = urljoin(LSM_URL, LSM_VERSION) + "/predict"

@router.post("/lsm", status_code=status.HTTP_200_OK)
async def lsm_lead_handler(
        body_form: Request,
):
    try:
        crm_data = await convert_body_to_dict(LeadScoringModels, body_form)
        token_hook = crm_data.get("token_hook")
        lead_id = crm_data.get("lead_id")
        deal_id = crm_data.get("deal_id", None)
        module = crm_data.get("module")
        record_id = lead_id if module == "LEAD" else deal_id
        lead_phone = crm_data.get("lead_phone")
        lead_email = crm_data.get("lead_email")
        lead_package = crm_data.get("lead_package", "one_year_credit")
        lead_amount = crm_data.get("lead_amount", 895000)
        if lead_amount == "":
            lead_amount = 895000
            lead_package = "one_year_credit"

        lead_els = crm_data.get("lead_els", "")
        lead_lead_source = crm_data.get("lead_lead_source", "")
        lead_utm_source = crm_data.get("lead_utm_source", "")
        lead_utm_medium = crm_data.get("lead_utm_medium", "")
        lead_utm_campaign = crm_data.get("lead_utm_campaign", "")
        lead_utm_content = crm_data.get("lead_utm_content", "")
        lead_utm_term = crm_data.get("lead_utm_term", "")
        lead_campaign_id = crm_data.get("lead_campaign_id", "")
        lead_adset_id = crm_data.get("lead_adset_id", "")
        lead_ads_id = crm_data.get("lead_ads_id", "")
        lead_user_agent = crm_data.get("lead_user_agent", "")

        if token_hook != WEBHOOK_ZOHO_TOKEN:
            return JSONResponse(content="invalid token hash",
                                status_code=status.HTTP_401_UNAUTHORIZED)

        _els_attribute: dict = {
            "lead_els": lead_els,
            "lead_lead_source": lead_lead_source,
            "lead_utm_source": lead_utm_source,
            "lead_utm_medium": lead_utm_medium,
            "lead_utm_campaign": lead_utm_campaign,
            "lead_utm_content": lead_utm_content,
            "lead_utm_term": lead_utm_term,
            "lead_campaign_id": lead_campaign_id,
            "lead_adset_id": lead_adset_id,
            "lead_ads_id": lead_ads_id,
            "lead_user_agent": lead_user_agent,

        }

        _lead_els = handle_lead_els_v2(
            record_id=record_id,
            current_lead_els=lead_els,
            lead_lead_source=lead_lead_source,
            lead_utm_source=lead_utm_source,
            lead_utm_medium=lead_utm_medium,
        )
        if _lead_els == "Undefined":
            logger.warning(f"ELS UNDEFINED | {record_id}.{module} | has attributes {_els_attribute}")

        logger.info(f"{module}.{record_id} ELSV2 | NEW ELS:: {_lead_els}  | OLD ELS:: {lead_els} "
                    f"| has attribute {_els_attribute}")

        # Preparing data
        date, phone_type, telco, starting_09X, starting_08X, starting_07X, starting_05X, starting_03X, \
        is_gmail, is_yahoo_email, is_educational_email, package, entity_lead_source, os_version, browser_type = \
            clean_data(
                lead_phone=lead_phone,
                lead_email=lead_email,
                lead_package=lead_package,
                lead_els=_lead_els,
                lead_user_agent=lead_user_agent,
            )

        result: dict = await lsm_client(
            record_id=record_id,
            date=date,
            phone_type=phone_type,
            telco=telco,
            starting_09X=starting_09X,
            starting_08X=starting_08X,
            is_gmail=is_gmail,
            is_yahoo_email=is_yahoo_email,
            is_educational_email=is_educational_email,
            package=package,
            entity_lead_source=entity_lead_source,
            os_version=os_version,
            browser_type=browser_type,
            lead_amount=float(lead_amount),
            module=module,
        )

        if starting_09X:
            starting_phone = "starting_09X"
        elif starting_08X:
            starting_phone = "starting_08X"
        elif starting_07X:
            starting_phone = "starting_07X"
        elif starting_05X:
            starting_phone = "starting_05X"
        elif starting_03X:
            starting_phone = "starting_03X"
        else:
            starting_phone = "N/A"

        if is_gmail:
            email_type = "Gmail"
        elif is_yahoo_email:
            email_type = "Yahoo"
        elif is_educational_email:
            email_type = "Education"
        elif "elsanow.io" == lead_email.split("@")[-1]:
            email_type = "ELSA"
        else:
            email_type = "N/A"

        if result.get("status_code") == 200:
            body = result.get("body")
            lead_score = body.get("lead_score")
            model_version = body.get("model_version")
            logger.info(f"/POST 200 Execute {lead_id} successful, "
                        f"lead_score: {lead_score}, "
                        f"model_version: {model_version}")

            result_items = {
                "telco": telco,
                "starting_phone": starting_phone,
                "email_type": email_type,
                "os_version": os_version,
                "browser_type": browser_type,
                "model_version": model_version
            }

            crm_field_values = {
                "Lead_Score_Model": lead_score,
                "Entity_Lead_Source": _lead_els,
                "Execute_Date": pendulum.now(tz='Asia/Ho_Chi_Minh').to_date_string(),
                "Phone_Type": phone_type,
                **result_items,
            }
            response = update_crm_fields(
                record_id=record_id,
                field_value=crm_field_values,
                _type=module
            )
            if response.status_code == 200:
                logger.info(f"/POST 200 Updated {module}.{record_id} | attribute: {crm_field_values}")
                return JSONResponse(status_code=status.HTTP_202_ACCEPTED, content="Success")
            else:
                return JSONResponse(
                    status_code=status.HTTP_204_NO_CONTENT,
                    content=f"{module}.{record_id} cannot modify because this record has been converted")
        else:
            logger.error(f"/POST Execute {module}. {record_id} failed, ERROR: {result}")

    except Exception as ex:
        logger.error(f"Server Error {ex}")
        return JSONResponse(content=str(ex),
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


@router.post("/lsm_deal", status_code=status.HTTP_200_OK)
async def update_deal_lsm(
        body_form: Request,
):
    try:
        crm_data = await convert_body_to_dict(DealScoringModels, body_form)
        token_hook = crm_data.get("token_hook")
        lead_id = crm_data.get("lead_id")
        deal_id = crm_data.get("deal_id")
        deal_package = crm_data.get("deal_package")
        deal_amount = crm_data.get("deal_amount")  # deal amount
        deal_payment_method = crm_data.get("deal_payment_method")
        deal_stage = crm_data.get("deal_stage")

        if token_hook != WEBHOOK_ZOHO_TOKEN:
            return JSONResponse(content="invalid token hash",
                                status_code=status.HTTP_401_UNAUTHORIZED)

        update_obj = {
            "lead_id": lead_id,
            "deal_id": deal_id,
            "deal_package": deal_package,
            "deal_amount": deal_amount,
            "deal_payment_method": deal_payment_method,
            "deal_stage": deal_stage
        }
        LeadScoringTable.create_or_update(rds_db.session, update_obj)

    except Exception as ex:
        logger.error(f"LSM:: Server Error {str(ex)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content="Server Error")


async def lsm_client(
        record_id: str,
        date: str,
        phone_type: str,
        telco: str,
        starting_09X: str,
        starting_08X: str,
        is_gmail: bool,
        is_yahoo_email: bool,
        is_educational_email: bool,
        package: str,
        lead_amount: float,
        entity_lead_source: str,
        os_version: str,
        browser_type: str,
        module: str,
):
    body = {
        "lead_id": record_id,
        "date": date,
        "phone_type": phone_type,
        "telco": telco,
        "starting_09X": starting_09X,
        "starting_08X": starting_08X,
        "is_gmail": is_gmail,
        "is_yahoo_email": is_yahoo_email,
        "is_educational_email": is_educational_email,
        "package": package,
        "entity_lead_source": entity_lead_source,
        "os_version": os_version,
        "browser_type": browser_type,
        "amount": lead_amount,
    }

    api_client = AsyncClient(headers=None, aiohttp_client=None)
    api_client.get_aiohttp_client()
    api_client.add_custom_header(key=API_KEY_NAME, value=API_KEY)
    logger.info(f"{module}. {record_id} | ===>> LSM BE: {body}")
    get_lsm = await api_client.post(
        url=_LSM_URL,
        body=json.dumps(body)
    )
    await api_client.close_aiohttp_client()
    logger.info(f"{module}. {record_id} | <<=== LSM BE: {get_lsm}")
    return get_lsm


def clean_data(
        lead_phone: str,
        lead_email: str,
        lead_package: str,
        lead_els: str,
        lead_user_agent: str,
):
    # Date
    date = pendulum.now(tz='Asia/Ho_Chi_Minh').to_date_string()

    # phone_type
    _lead_user_agent = "N/A" if not lead_user_agent else lead_user_agent
    phone_type = get_phone_type(_lead_user_agent)

    # TELCO
    checked_phone = convert_phone_number(lead_phone)
    telco = telco_company(checked_phone)

    # starting_09X | starting_08X
    starting_09X = True if checked_phone.startswith("09") else False
    starting_08X = True if checked_phone.startswith("08") else False
    starting_07X = True if checked_phone.startswith("07") else False
    starting_05X = True if checked_phone.startswith("05") else False
    starting_03X = True if checked_phone.startswith("03") else False

    # is_gmail | is_yahoo_email | is_educational_email
    domain = lead_email.lower().split("@")[-1]
    is_gmail = True if domain.__contains__("gmail") else False
    is_yahoo_email = True if domain.__contains__("yahoo") else False
    is_educational_email = True if domain.__contains__("edu") else False

    # set default to one year credit
    package = lead_package if lead_package in zoho_constants.V1_PACKAGE else "one_year_credit"

    # Entity_Lead_Source
    # TODO: Optimize ELS

    # os_version
    _os_version = get_os_version(device_type=phone_type, user_agent=_lead_user_agent)
    os_version = "N/A" if _os_version not in zoho_constants.V1_1_OS_VERSION else _os_version

    # browser_type
    browser_type = get_browser_type(phone_type=phone_type, user_agent=_lead_user_agent)

    return date, phone_type, telco, starting_09X, starting_08X, starting_07X, starting_05X, starting_03X, \
           is_gmail, is_yahoo_email, is_educational_email, package, lead_els, os_version, browser_type
