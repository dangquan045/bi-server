from typing import Any, Union
import logging
import datetime
import json

from fastapi import APIRouter, status, Request, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from src.utils.helper import convert_body_to_dict, hidden_email
from urllib import parse
from src.utils.enviroment import WEBHOOK_ZOHO_TOKEN
from src.models.rds import rds_db
from src.models.postgres import affiliate as b2c_table
from src.schemas import b2c as b2c_schemas
from src.models.elsa_zoho import zoho_services

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

affiliate_router = APIRouter(
    prefix="/e", tags=['APIs'],
    dependencies=[
        # Depends(RateLimiter(times=50, seconds=5))
    ],
)

COUNTRIES = ["vn", "th", "id", "tw"]

@affiliate_router.get("/receipts", response_model=Any)
async def get_user_receipts():
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="This endpoint is not implemented yet.")


# Affiliate create/update account
@affiliate_router.post("/vn_affiliate_program", status_code=status.HTTP_201_CREATED)
async def vn_affiliate_program(
    request: Request,
):
    def search_to_json(str):
        try:
            return dict(parse.parse_qsl(parse.urlsplit(str).query))
        except:
            return {}

    body = await request.body()
    data_dict: dict = json.loads(body.decode("utf-8"))
    logger.info(f"vn_affiliate_program:: {data_dict}")

    affiliate_id = data_dict.get("affiliate_id")
    country = data_dict.get("country", "vn")

    try:
        assert country in COUNTRIES, f"Invalid country code: {country}"
    except AssertionError as e:
        return JSONResponse(content=str(e), status_code=status.HTTP_401_UNAUTHORIZED)

    if type(affiliate_id) != int:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=f"Should the key affiliate_id is number"
        )
    account_table = get_account_table(country)

    crm_account_id = account_table.get_crm_id_from_affiliate_id(
        db_session=rds_db.session, affiliate_id=affiliate_id
    )

    _date_issued = data_dict.get("date_issued", None)
    date_issued = None
    if isinstance(_date_issued, str):
        date_issued = datetime.datetime.strptime(_date_issued, "%Y-%m-%d")
    date_issued = date_issued.strftime("%Y-%m-%d") if date_issued else None

    search = data_dict.get("search", "")
    tracking_form_data = data_dict.get("tracking_data", "")
    if not crm_account_id:
        email = data_dict.get("email")
        assert email is not None, "Email must not be None"

        data_dict.pop("search")
        search_dict = search_to_json(search)

        data_dict.pop("tracking_data")
        utm_source = tracking_form_data.get("utm_source") or search_dict.get("utm_source") or ""

        channel = "Facebook" if utm_source.strip() == "Facebook_" else ("Organic" if utm_source == "" else "")
        sub_channel = "Facebook_FA3" if utm_source.strip() == "Facebook_" else ""

        TRACKING_DATA = {
            "lead_source": "INDIVIDUAL_AFF",
            "utm_source": utm_source,
            "utm_content": tracking_form_data.get("utm_content") or search_dict.get("utm_content") or "",
            "utm_medium": tracking_form_data.get("utm_medium") or search_dict.get("utm_medium") or "",
            "utm_term": "INDIVIDUAL_AFF",
            "utm_campaign": tracking_form_data.get("utm_campaign") or search_dict.get("utm_campaign") or "",
            "placement": search_dict.get("placement", ""),
            "channel": channel,
            "sub_channel": sub_channel,
        }

        crm_data = {
            "data": [
                {
                    "Account_Name": data_dict.get("full_name"),
                    "Account": data_dict.get("account"),
                    "Email": email,
                    "Phone": data_dict.get("phone"),
                    "Account_Type": "Affiliate",
                    "Tax_Code": data_dict.get("tax_code"),
                    "Id_Code": data_dict.get("id_code"),
                    "Date_Issued": date_issued,
                    "Place_Issued": data_dict.get("place_issued"),
                    "Bank_Name": data_dict.get("bank_name"),
                    "Bank_Account_No": data_dict.get("bank_account_no"),
                    "Bank_Account_Name": data_dict.get("bank_account_name"),
                    "Bank_Account_Branch": data_dict.get("bank_account_branch"),
                    "Bank_Account_Type": data_dict.get("bank_account_type") or "",
                    "Bank_Branch_Code": data_dict.get("bank_branch_code") or "",
                    "Bank_Swift_Code": data_dict.get("bank_swift_code") or "",
                    "You_Know_ELSA": data_dict.get("you_know_elsa"),
                    "You_Used_ELSA": data_dict.get("you_used_elsa"),
                    "Contract_Type": data_dict.get("contract_type"),
                    "affiliate_id": str(affiliate_id),
                    "Job_title": data_dict.get("job_title"),
                    "affiliate_team_id": data_dict.get("affiliate_team_id"),
                    "country": country,
                    "Shipping_Street": data_dict.get("shipping_street"),
                    **TRACKING_DATA
                }
            ]
        }

        try:
            response = zoho_services.create_custom_record_handler(module="Accounts", crm_insert_data=crm_data)
            response_json = json.loads(response.text)
            logger.info(f"CREATING ACCOUNTS ITEMS :: << {response_json}")

            crm_id = response_json["data"][0]["details"]["id"]
            data_dict["crm_account_id"] = crm_id

            for k in TRACKING_DATA:
                data_dict[k] = TRACKING_DATA[k]

            _phone = str(data_dict.get("phone"))[:-3] + 'xxx' if len(str(data_dict.get("phone"))) > 3 else str(data_dict.get("phone"))
            _email = hidden_email(email)
            data_dict["phone"] = _phone
            data_dict["email"] = _email

            logger.info(f"vn_affiliate_program_crm_resp:: << insert crm_account_id {crm_id} into table..")
            account_table.create_or_update_affiliate(
                db_session=rds_db.session, db_obj=data_dict
            )
            return JSONResponse(status_code=status.HTTP_201_CREATED, content=jsonable_encoder(data_dict))
        except Exception as e:
            logger.error(e)
            return JSONResponse(content=str(e))
    else:
        if search:
            data_dict.pop("search")
        if tracking_form_data:
            data_dict.pop("tracking_data")
        logger.info(f"Update account_id {crm_account_id} << {data_dict}")
        zoho_services.update_crm_fields(
            record_id=crm_account_id,
            field_value={
                "Tax_Code": data_dict.get("tax_code"),
                "ID_Code": data_dict.get("id_code"),
                "ID_Image_1": data_dict.get("id_image_1"),
                "ID_Image_2": data_dict.get("id_image_2"),
                "Date_Issued": date_issued,
                "Place_Issued": data_dict.get("place_issued"),
                "Bank_Name": data_dict.get("bank_name"),
                "Bank_Account_No": data_dict.get("bank_account_no"),
                "Bank_Account_Name": data_dict.get("bank_account_name"),
                "Bank_Account_Branch": data_dict.get("bank_account_branch"),
                "Bank_Account_Type": data_dict.get("bank_account_type") or "",
                "Bank_Branch_Code": data_dict.get("bank_branch_code") or "",
                "Bank_Swift_Code": data_dict.get("bank_swift_code") or "",
                "Note_For_Commission_Term": data_dict.get("note_for_commission_term"),
                "Phone": data_dict.get("phone"),
                "Shipping_Street": data_dict.get("shipping_street")
            },
            _type="ACCOUNT"
        )
        _phone = str(data_dict.get("phone"))[:-3] + 'xxx' if len(str(data_dict.get("phone"))) > 3 else str(data_dict.get("phone"))
        data_dict["phone"] = _phone
        account_table.create_or_update_affiliate(
            db_session=rds_db.session, db_obj=data_dict
        )
        data_dict['crm_account_id'] = crm_account_id
        return JSONResponse(status_code=status.HTTP_202_ACCEPTED, content=jsonable_encoder(data_dict))

@affiliate_router.get("/vn_affiliate_program/{affiliate_id}", status_code=status.HTTP_200_OK)
async def vn_affiliate_get_data(affiliate_id: int, country: Union[str, None] = "vn"):
    try:
        assert country in COUNTRIES, f"Invalid country code: {country}"
    except AssertionError as e:
        return JSONResponse(content=str(e), status_code=status.HTTP_401_UNAUTHORIZED)

    account_table = get_account_table(country)
    aff_data = account_table.get_affiliate_obj(
        rds_db.session, affiliate_id)
    if aff_data:
        return {"affiliate_id": affiliate_id, **aff_data.__dict__}


@affiliate_router.post("/vn_affiliate_account_webhook")
async def vn_affiliate_account_webhook(body_form: Request):
    crm_data = await convert_body_to_dict(b2c_schemas.ZohoAffiliateAccount, body_form)
    affiliate_id = crm_data.get("affiliate_id")
    country = crm_data.get("country", "vn")

    account_table = get_account_table(country)

    if affiliate_id:
        logger.info(f"Proccesing vn_affiliate_account_webhook:: << {crm_data}")
        token_hook = crm_data.get("token_hook")

        if not token_hook and token_hook != WEBHOOK_ZOHO_TOKEN:
            return JSONResponse(
                content="invalid token hash",
                status_code=status.HTTP_401_UNAUTHORIZED
            )
        crm_data.pop("token_hook")

        contract_date = crm_data.get("contract_date")
        affiliate_contract_type = None
        if isinstance(contract_date, str) and contract_date != "":
            affiliate_contract_type = datetime.datetime.strptime(
                contract_date, "%Y-%m-%d")
        affiliate_contract_type = affiliate_contract_type.strftime(
            "%Y-%m-%d") if affiliate_contract_type else None

        crm_data['contract_date'] = affiliate_contract_type

        aff_data = account_table.get_affiliate_obj(
            rds_db.session, affiliate_id)

        if aff_data is not None:
            account_table.create_or_update_affiliate(
                db_session=rds_db.session, db_obj=crm_data
            )
            return JSONResponse(status_code=status.HTTP_202_ACCEPTED, content=jsonable_encoder(crm_data))
        else:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content='Lead is not available in database'
            )

@affiliate_router.post("/trigger_change_lead_source_for_aff_tool_on_lead")
async def webhook_trigger_change_lead_source_for_aff_tool_on_lead(body_form: Request):
    crm_data = await convert_body_to_dict(b2c_schemas.ZohoLeadTriggerChangeLeadSource, body_form)
    affiliate_id = crm_data.get("affiliate_id", "")
    country = crm_data.get("country", "vn")

    account_table = get_account_table(country)
    lead_table = get_lead_table(country)

    if affiliate_id and affiliate_id != "":
        logger.info(f"trigger_change_lead_source_for_aff_tool_on_lead: {crm_data}")
        token_hook = crm_data.get("token_hook")

        if not token_hook and token_hook != WEBHOOK_ZOHO_TOKEN:
            return JSONResponse(content="invalid token hash",
                                status_code=status.HTTP_401_UNAUTHORIZED)
        crm_data.pop("token_hook")

        # _package: dict = crm_data.get("package")
        # package = zoho_helpers.convert_package_to_str(_package)
        lead_id = crm_data.get("lead_id")

        Account_ID = account_table.get_affiliate_id(
            db_session=rds_db.session,
            affiliate_id=affiliate_id
        )
        response = zoho_services.update_crm_fields(
            record_id=lead_id,
            field_value = {
                "Account": {**Account_ID},
            },
            _type='LEAD'
        )

        logger.info(f"Mapping Account field for LEAD.{lead_id}: Headers: {response.headers}. Response: {response.text}")

        _lead_payout_date = crm_data.get("lead_payout_date")
        lead_payout_date = None
        if isinstance(_lead_payout_date, str) and _lead_payout_date != "":
            lead_payout_date = datetime.datetime.strptime(_lead_payout_date, "%Y-%m-%d")
        lead_payout_date = lead_payout_date.strftime("%Y-%m-%d") if lead_payout_date else None

        data_lead = {
            "lead_id": lead_id,
            "affiliate_id": int(affiliate_id),
            "lead_source": crm_data.get("lead_source", None),
            "full_name": crm_data.get("full_name"),
            "phone_number": crm_data.get("phone_number"),
            "email": crm_data.get("email", None),
            "package": crm_data.get("package"),
            "amount": int(crm_data.get("amount")),
            "utm_source": crm_data.get("utm_source", None),
            "utm_medium": crm_data.get("utm_medium", None),
            "utm_campaign": crm_data.get("utm_campaign", None),
            "utm_content": crm_data.get("utm_content", None),
            "utm_term": crm_data.get("utm_term", None),
            "discount_code": crm_data.get("discount_code", None),
            "discount_code_selling_price": crm_data.get("discount_code_selling_price", None),
            "lead_payout_date": lead_payout_date,
            "lead_payout_status": crm_data.get("lead_payout_status", None),
        }
        lead_table.create_or_update(rds_db.session, data_lead)

        return JSONResponse(content={"msg": "Success"})

@affiliate_router.post("/trigger_change_lead_source_for_aff_tool_on_deal")
async def webhook_trigger_change_lead_source_for_aff_tool_on_deal(body_form: Request):
    crm_data = await convert_body_to_dict(b2c_schemas.ZohoDealTriggerChangeLeadSource, body_form)
    affiliate_id = crm_data.get("affiliate_id")
    country = crm_data.get("country", "vn")

    account_table = get_account_table(country)
    lead_table = get_lead_table(country)

    if affiliate_id:
        print(f"trigger_change_lead_source_for_aff_tool_on_deal: {crm_data}")
        token_hook = crm_data.get("token_hook")

        if not token_hook and token_hook != WEBHOOK_ZOHO_TOKEN:
            return JSONResponse(content="invalid token hash", status_code=status.HTTP_401_UNAUTHORIZED)
        crm_data.pop("token_hook")

        _package: dict = crm_data.get("package")
        package = _package #zoho_helpers.convert_package_to_str(_package)
        deal_id = crm_data.get("deal_id")

        Account_ID = account_table.get_affiliate_id(
            db_session=rds_db.session,
            affiliate_id=affiliate_id
        )
        response = zoho_services.update_crm_fields(
            record_id=deal_id,
            field_value={
                "Account": {**Account_ID},
            },
            _type='DEAL'
        )

        logger.info(f"Mapping Account field for DEAL.{deal_id}: Headers: {response.headers}. Response: {response.text}")

        _deal_closing_date = crm_data.get("deal_closing_date")
        _deal_created_time_c3 = crm_data.get("deal_created_time_c3")

        deal_closing_date = None
        if isinstance(_deal_closing_date, str) and _deal_closing_date != "":
            deal_closing_date = datetime.datetime.strptime(_deal_closing_date, "%Y-%m-%d")
        deal_closing_date = deal_closing_date.strftime("%Y-%m-%d") if deal_closing_date else None

        deal_created_time_c3 = None
        if isinstance(_deal_created_time_c3, str) and _deal_created_time_c3 != "":
            deal_created_time_c3 = datetime.datetime.strptime(_deal_created_time_c3, "%Y-%m-%dT%H:%M:%S+07:00")
        deal_created_time_c3 = deal_created_time_c3.strftime("%Y-%m-%dT%H:%M:%SZ") if deal_created_time_c3 else None
        deal_amount = crm_data.get("deal_amount", 0)
        if "." in deal_amount:
            deal_amount = int(deal_amount.replace(".", ""))

        data_deal = {
            "affiliate_id": affiliate_id,
            "full_name": crm_data.get("full_name"),
            "phone_number": crm_data.get("phone_number"),
            "email": crm_data.get("email"),
            "package": package,
            "amount": crm_data.get("deal_amount"),
            "lead_source": crm_data.get("lead_source", None),
            "deal_id": crm_data.get("deal_id", None),
            "deal_amount": deal_amount,
            "deal_package": crm_data.get("deal_package", None),
            "deal_total_e3": crm_data.get("deal_total_e3", None),
            "deal_owner": crm_data.get("deal_owner", None),
            "deal_stage": crm_data.get("deal_stage", None),
            "deal_closing_date": deal_closing_date,
            "deal_created_time_c3": deal_created_time_c3,
        }
        lead_table.create_or_update(rds_db.session, data_deal)

        return JSONResponse(content={"msg": "Success"})

def get_account_table(country):
    if country == "vn":
        return b2c_table.VNAffiliateAccountTable
    elif country == "Thailand" or country == "th":
        return b2c_table.THAffiliateAccountTable
    elif country == "Indonesia" or country == "id":
        return b2c_table.IDAffiliateAccountTable
    elif country == "Taiwan" or country == "tw":
        return b2c_table.TWAffiliateAccountTable

def get_lead_table(country):
    if country == "vn":
        return b2c_table.VNAffiliateReferenceTable
    elif country == "Thailand" or country == "th":
        return b2c_table.THAffiliateReferenceTable
    elif country == "Indonesia" or country == "id":
        return b2c_table.IDAffiliateReferenceTable
    elif country == "Taiwan" or country == "tw":
        return b2c_table.TWAffiliateReferenceTable
