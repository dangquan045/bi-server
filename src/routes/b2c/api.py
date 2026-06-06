import logging
import json
from datetime import datetime
from fastapi import APIRouter, status, Request
import requests
from urllib import parse
from src.models.elsa_zoho import zoho_services, zoho_helpers
from src.models.postgres import b2c as b2c_table
from src.models.rds import rds_db
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from src.utils.enviroment import WEBSITE_BASE_URL
from src.utils.helper import hidden_email

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

b2c_router = APIRouter(
    prefix="/e",
    tags=['APIs'],
)

# @b2c_router.post("/google_ads_insert_lead", status_code=status.HTTP_200_OK)
async def webhook_insert_lead_from_google_ads(body_form: Request):
    data_response = await body_form.body()
    data_dict = json.loads(data_response)
    # logger.info(f"data request: {data_dict}")
    user_data: list = data_dict.get("user_column_data", [])
    google_key = data_dict.get("google_key")
    prefix = "VNLEADFORM"
    discount_code = ""
    phone = find_user_data_by_column_id(user_data, "PHONE_NUMBER")
    lead_source = "Google_LeadForm_85"
    _package = None
    currency = "VND"
    country = None

    if google_key == "GG-LEADFORM-1":
        phone = phone.replace("+84", "0")
        membership = find_user_data_by_column_id(user_data, "bạn_quan_tâm_đến_khóa_học_nào?")
        package_key_loopup = "1 năm"
    elif google_key == "TH_GG-LEADFORM-1":
        phone = phone.replace("+66", "0")
        membership = find_user_data_by_column_id(user_data, "คุณสนใจหลักสูตรไหน")
        package_key_loopup = "1 ปี"
        prefix = "THKOL"
        lead_source = "TH_Google_LeadForm"
        discount_code = "GOLF"
        currency = "THB"
        country = "Thailand"

    if not membership:
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content=jsonable_encoder({"message: Wrong data"}))
    _package = "one_year_credit" if membership.__contains__(package_key_loopup) else "lifetime_membership"
    full_name = find_user_data_by_column_id(user_data, "FULL_NAME")
    email = find_user_data_by_column_id(user_data, "EMAIL")
    discount_prices_obj = get_prices(prefix)
    amount = discount_prices_obj.get(_package, 0)

    if currency == "THB":
        if discount_code:
            result = check_discount_2c2p_thailand(discount_code, prefix, _package, 'thb', email, phone)
            if result:
                new_amount = result.get("new_price", amount)
                amount = new_amount
        currency_rate = get_vnd_currency_rate(currency)
        amount = round(currency_rate * amount, 2)
    response_subform = requests.get(f"{WEBSITE_BASE_URL}/api/get-subform-packages", headers={
                    "Content-Type": 'application/json',
                    "User-Agent": 'ELSA Developer'
                })
    if response_subform.status_code != 200:
        return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=jsonable_encoder({"error": "Could not get subform packages list", "status": response_subform.status_code}))
    subform_package = response_subform.json()
    if subform_package is None:
        return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=jsonable_encoder({"error": "Could not get subform packages list"}))
    package_name = zoho_helpers.convert_packagename_from_package(_package)
    subform_data = [{
        "Created_By": "ELSA VIETNAM",
        "Package_Name": subform_package.get(_package),
        "Price": amount,
        "Quantity": 1,
        "Total_Amount": amount
    }]
    crm_insert_data = {
        "data": [
            {
                "Last_Name": full_name,
                "Email": email,
                "Phone": phone,
                "Package": _package,
                "Amount": amount,
                "Package_Name": package_name,
                "Lead_Source": lead_source,
                "UTM_Source": "Google",
                "Country": country,
                "Discount_Code_Selling_Price": prefix,
                "Discount_Code": discount_code,
                "ads_id": str(data_dict.get("creative_id", "")),
                "campaign_id": str(data_dict.get("campaign_id", "")),
                "adset_id": str(data_dict.get("adgroup_id", "")),
                "GCLID_Field": data_dict.get("gcl_id", ""),
                "Order_Information": subform_data
            }
        ]
    }

    try:
        lead_id = zoho_services.create_lead_handler(crm_insert_data)
        logger.info(f"Insert lead from GA >> {lead_id}")
        if lead_id:
            return JSONResponse(status_code=status.HTTP_200_OK, content=jsonable_encoder({"message": "OK"}))
        else:
            return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content=jsonable_encoder({"message: Free form error text, describing what was wrong with request"}))
    except Exception as e:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content=jsonable_encoder({"message: Intermittent retraible error optional message"}))

def find_user_data_by_column_id(user_data:list, column_id: str) -> str:
    if len(user_data) == 0:
        return None
    for item in user_data:
        if item["column_id"] == column_id:
            return item["string_value"]
    return None

@b2c_router.post("/create_account", status_code=status.HTTP_201_CREATED)
async def create_account(
    request: Request,
):
    def search_to_json(str):
        try:
            return dict(parse.parse_qsl(parse.urlsplit(str).query))
        except:
            return {}

    body = await request.body()
    data_dict: dict = json.loads(body.decode("utf-8"))
    logger.info(f"create_account:: {data_dict}")
    account_table = b2c_table.B2C2BAccountTable
    search = data_dict.get("search", {})
    tracking_form_data = data_dict.get("tracking", {})
    account_type = data_dict.get("account_type", "")
    email = data_dict.get("email")
    assert email is not None, "Email must not be None"

    data_dict.pop("search")
    search_dict = search_to_json(search)
    data_dict.pop("tracking")

    TRACKING_DATA = {
        "utm_source": tracking_form_data.get("utm_source") or search_dict.get("utm_source") or "",
        "utm_content": tracking_form_data.get("utm_content") or search_dict.get("utm_content") or "",
        "utm_medium": tracking_form_data.get("utm_medium") or search_dict.get("utm_medium") or "",
        "utm_term": tracking_form_data.get("utm_term") or search_dict.get("utm_term") or "",
        "utm_campaign": tracking_form_data.get("utm_campaign") or search_dict.get("utm_campaign") or "",
        "placement": search_dict.get("placement", ""),
    }

    crm_data = {
        "data": [
            {
                "Account_Name": data_dict.get("full_name"),
                "Email": email,
                "Phone": data_dict.get("phone"),
                "Account_Type": account_type,
                "lead_source": tracking_form_data.get("lead_source", ""),
                "organization_name": data_dict.get("organization_name", ""),
                "expected_number_of_learner": data_dict.get("expected_number_of_learner", ""),
                "Description": data_dict.get("note", ""),
                **TRACKING_DATA
            }
        ]
    }

    try:
        response = zoho_services.create_custom_record_handler(module="Accounts", crm_insert_data=crm_data)
        response_json = json.loads(response.text)
        logger.info(f"CREATING ACCOUNTS ITEMS :: << {response_json}")
        _phone = str(data_dict.get("phone"))[:-3] + 'xxx' if len(str(data_dict.get("phone"))) > 3 else str(data_dict.get("phone"))
        _email = hidden_email(email)
        data_object = {
            "full_name": data_dict.get("full_name"),
            "email": _email,
            "phone": _phone,
            "description": data_dict.get("note", ""),
            "account_type": account_type,
            "organization_name": data_dict.get("organization_name", ""),
            "expected_number_of_learner": data_dict.get("expected_number_of_learner", ""),
            "lead_source": tracking_form_data.get("lead_source", ""),
            "tracking": TRACKING_DATA
        }

        crm_id = response_json["data"][0]["details"]["id"]
        data_dict["crm_account_id"] = crm_id

        logger.info(f"insert crm_account_id {crm_id} into table..")
        account_table.save(
            session=rds_db.session, db_obj=data_object
        )
        return JSONResponse(status_code=status.HTTP_201_CREATED, content=jsonable_encoder({"account_id": crm_id}))
    except Exception as e:
        logger.error(e)

def get_prices(prefix):
    if prefix is None:
        return None
    try:
        response = requests.get(f"{WEBSITE_BASE_URL}/api/get-price-by-code?code={prefix}",
                        timeout=5,
                        headers={
                            "Content-Type": 'application/json',
                            "User-Agent": 'ELSA Developer'
                        })
        response.raise_for_status()
        price_data = response.json()
        price_obj = price_data["data"][prefix].get("discount_prices", {})
        return price_obj

    except requests.exceptions.RequestException as e:
        print(f"Error occurred: {e}")
        return None

def get_vnd_currency_rate(currency):
    if currency.upper() == "VND":
        return 1

    response = requests.get(f"{WEBSITE_BASE_URL}/config/get/global",
                        timeout=5,
                        headers={
                            "Content-Type": 'application/json',
                            "User-Agent": 'ELSA Developer'
                        })
    global_config = response.json()

    if currency.upper() == "THB":
        return global_config.get("THBVND", 1)
    elif currency.upper() == "IDR":
        return global_config.get("IDRVND", 1)
    else:
        return 1

def check_discount_2c2p_thailand(voucher, discount_code, membership, currency, email, phone):
    if not voucher:
        return None

    data = {
        "voucher": voucher,
        "currency": currency,
        "discount_code": discount_code,
        "membership": membership,
        "email": email,
        "phone": phone,
    }
    logger.info(f"Thai check-discount-paypal-vietnam payload: {data}")
    try:
        response = requests.post(f"{WEBSITE_BASE_URL}/payment/check-discount-paypal-vietnam",
                                data=data,
                                headers={"User-Agent": 'ELSA Developer'})
        data_json = response.json()
        return data_json
    except Exception as e:
        logger.error(f"Can not get discount price, cause {e}")
        return None
