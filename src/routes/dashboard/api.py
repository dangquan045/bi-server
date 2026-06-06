from typing import Any, Union
import logging
import datetime
import json
import requests
import pendulum
from fastapi import APIRouter, status, Request, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from src.utils.helper import convert_body_to_dict, hidden_email
from src.utils.enviroment import WEBHOOK_ZOHO_TOKEN
from src.models.rds import rds_db
from src.models.postgres import affiliate as b2c_table
from src.schemas import b2c as b2c_schemas
from src.models.elsa_zoho import zoho_services, zoho_helpers
from src.routes.b2c.api import get_prices, get_vnd_currency_rate
from src.utils.enviroment import WEBSITE_BASE_URL
from src.routes.affiliate.api import COUNTRIES, get_account_table, get_lead_table

dashboard_router = APIRouter(
    prefix="/e", tags=['APIs'],
    dependencies=[
        # Depends(RateLimiter(times=50, seconds=5))
    ],
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

@dashboard_router.post("/vn_affiliate_create_lead", status_code=status.HTTP_201_CREATED)
async def vn_affiliate_create_lead(request: Request, country: Union[str, None] = "vn"):
    try:
        assert country in COUNTRIES, f"Invalid country code: {country}"
    except AssertionError as e:
        return JSONResponse(content=str(e), status_code=status.HTTP_401_UNAUTHORIZED)

    body = await request.body()
    data_dict: dict = json.loads(body.decode("utf-8"))
    logger.info(f"vn_affiliate_create_lead:: {data_dict}")

    account_table = get_account_table(country)
    lead_table = get_lead_table(country)
    affiliate_id = data_dict.get("affiliate_id")
    try:
        crm_account_id = account_table.get_crm_id_from_affiliate_id(
            db_session=rds_db.session,
            affiliate_id=affiliate_id
        )
    except:
        crm_account_id = None
        pass

    if not crm_account_id:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=f"Cannot found affiliate_id {affiliate_id} or get invalid data"
        )

    if not crm_account_id.isdigit():
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=f"Should the key affiliate_id is isdigit"
        )

    full_name = data_dict.get("full_name")
    phone_number = data_dict.get("phone_number")
    email = data_dict.get("email")
    amount = data_dict.get("amount")
    prefix = data_dict.get("discount_code", "VNAFF")
    _package: dict = data_dict.get("package")
    package = zoho_helpers.convert_package_to_str_new(_package)
    package_name = zoho_helpers.convert_package_name_to_str(_package)
    total_e3 = sum(_package.values())
    lead_source = data_dict.get("lead_source", "")
    currency_rate = 1
    NOW = pendulum.now(tz='Asia/Ho_Chi_Minh')

    SUBFORM_DATA = {
        "Order_Information": []
    }

    discount_prices_obj = get_prices(prefix)
    if country == "th":
        currency_rate = get_vnd_currency_rate("THB")
    elif country == "id":
        currency_rate = get_vnd_currency_rate("IDR")

    amount = int(currency_rate * amount)
    response_subform = requests.get(f"{WEBSITE_BASE_URL}/api/get-subform-packages", headers={
                    "Content-Type": 'application/json',
                    "User-Agent": 'ELSA Developer'
                })
    if response_subform.status_code != 200:
        return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=jsonable_encoder({"error": "Could not get subform packages list", "status": response_subform.status_code}))
    subform_package = response_subform.json()
    if subform_package is None:
        return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=jsonable_encoder({"error": "Could not get subform packages list"}))
    for package_name, quantity in _package.items():
        quantity = _package.get(package_name)
        price =  discount_prices_obj.get(package_name, 0)
        total_amount = round(price * quantity * currency_rate, 2)
        pre_data = {
            "Created_By": "ELSA VIETNAM",
            "Package_Name": subform_package.get(package_name),
            "Price": round(price * currency_rate, 2),
            "Quantity": quantity,
            "Total_Amount": total_amount
        }
        SUBFORM_DATA["Order_Information"].append(pre_data)

    try:
        lead_exist = lead_table.check_phone_submit(
            db_session=rds_db.session,
            phone=phone_number,
            lead_source=lead_source,
        )
        if lead_exist:
            crm_id = lead_exist.lead_id
            crm_update_data = {
                "data": [{
                    "Package": package,
                    "Amount": amount,
                    "Package_Name": package_name,
                    **SUBFORM_DATA
                }]
            }
            try:
                requests.get(f"{WEBSITE_BASE_URL}/api/clear-record-cache?token_hook={WEBHOOK_ZOHO_TOKEN}&key=zoho_lead_info_{crm_id}", headers={
                    "Content-Type": 'application/json',
                    "User-Agent": 'ELSA Developer'
                })
                response = zoho_services.crm_update_record(
                    record_id=crm_id,
                    data=crm_update_data,
                    module="LEAD"
                )
                logger.info(f"Updated LEAD.{crm_id}: Headers: {response.headers}. Response: {response.text}")
            except Exception as e:
                logger.error(e)
                pass

            lead_table.create_or_update(rds_db.session, {
                "lead_id": crm_id,
                "affiliate_id": affiliate_id,
                "full_name": full_name,
                "phone_number": phone_number,
                "email": email,
                "package": package,
                "amount": amount,
            })
            logger.info(f"Lead {crm_id} was exist. Updated success")
            return JSONResponse(status_code=status.HTTP_200_OK, content=jsonable_encoder({"crm_lead_id": crm_id}))
    except:
        pass

    payout_date = NOW.add(months=1).replace(day=15).to_date_string()

    utm_source = "Affiliate-B2C"

    TRACKING_PARAMS = {
        "Lead_Source": lead_source,
        "UTM_Medium_1": data_dict.get("utm_medium") or "",
        "UTM_Source": data_dict.get("utm_source") or "",
        "UTM_Campaign": data_dict.get("utm_campaign") or "",
        "UTM_Content": data_dict.get("utm_content") or "",
        "UTM_Term": data_dict.get("utm_term") or "",
        "invite_id": data_dict.get("click_id", ""),
    }

    Account_ID = account_table.get_affiliate_id(
        db_session=rds_db.session,
        affiliate_id=affiliate_id
    )

    crm_insert_data = {
        "data": [{
            "Last_Name": full_name,
            "Phone": phone_number,
            "Email": email,
            "Package": package,
            "quantity_package": package,
            "Amount": amount,
            "total_e3": total_e3,
            "Package_Name": package_name,
            "Payout_Status": "Unpaid",
            "Payout_Date": payout_date,
            "UTM_Source": utm_source,
            "Source_List": utm_source,
            **TRACKING_PARAMS,
            "Entity_Lead_Source": "Affiliate-B2C",
            "Discount_Code_Selling_Price": prefix,
            "Account": {**Account_ID},
            "affiliate_id": str(affiliate_id),
            "Children_Name": data_dict.get("children_name", ""),
            "Children_Old": data_dict.get("children_old", ""),
            "Landing_Page": data_dict.get("landing_page", ""),
            "yob": data_dict.get("yob", ""),
            **SUBFORM_DATA,
        }]
    }

    try:
        lead_id = zoho_services.create_lead_handler(crm_insert_data)

        if lead_id:
            _phone = str(phone_number)[:-3] + 'xxx' if len(str(phone_number)) > 3 else str(phone_number)
            _email = hidden_email(email)
            data_lead = {
                "lead_id": lead_id,
                "affiliate_id": affiliate_id,
                "full_name": full_name,
                "phone_number": _phone,
                "email": _email,
                "package": package,
                "amount": amount,
                "other_data": data_dict.get("other_data", None),
                "lead_source": data_dict.get("lead_source", None),
                "utm_source": utm_source,
                "utm_medium": data_dict.get("utm_medium", None),
                "utm_campaign": data_dict.get("utm_campaign", None),
                "utm_content": data_dict.get("utm_content", None),
                "utm_term": data_dict.get("utm_term", None),
                "discount_code": data_dict.get("discount_code", None),
                "discount_code_selling_price": data_dict.get("discount_code_selling_price", None),
                "deal_id": data_dict.get("deal_id", None),
                "deal_amount": data_dict.get("deal_amount", None),
                "deal_package": data_dict.get("deal_package", None),
                "deal_total_e3": data_dict.get("deal_total_e3", None),
                "deal_owner": data_dict.get("deal_owner", None),
                "deal_stage": data_dict.get("deal_stage", None),
                "deal_closing_date": data_dict.get("deal_closing_date", None),
                "deal_created_time_c3": data_dict.get("deal_created_time_c3", None),
                "lead_payout_date": payout_date,
                "lead_payout_status": data_dict.get("lead_payout_status", None),
            }
            lead_table.save(rds_db.session, data_lead)

        logger.info(f"vn_affiliate_create_lead:: << {data_dict}")

        return JSONResponse(status_code=status.HTTP_202_ACCEPTED, content=jsonable_encoder({"crm_lead_id": lead_id}))
    except Exception as e:
        raise HTTPException(status.HTTP_200_OK, detail=e)

@dashboard_router.post("/vn_affiliate_crm_webhook")
async def vn_affiliate_crm_webhook(body_form: Request):
    crm_data = await convert_body_to_dict(b2c_schemas.ZohoAffiliateCDCDeal, body_form)
    logger.info(f"Proccesing vn_affiliate_crm_webhook:: << {crm_data}")
    token_hook = crm_data.get("token_hook")

    if not token_hook and token_hook != WEBHOOK_ZOHO_TOKEN:
        return JSONResponse(
            content="invalid token hash",
            status_code=status.HTTP_401_UNAUTHORIZED
        )

    crm_data.pop("token_hook")
    lead_id = crm_data.get("lead_id")
    affiliate_id = crm_data.get("affiliate_id")
    country = crm_data.get("country", "vn")

    lead_table = get_lead_table(country)
    crm_data.pop("country")

    if affiliate_id is None:
        return JSONResponse(
            status_code=status.HTTP_400_NOT_FOUND,
            content="Affiliate is not available in Deal"
        )

    _deal_closing_date = crm_data.get("deal_closing_date")
    _deal_created_time_c3 = crm_data.get("deal_created_time_c3")
    _lead_payout_date = crm_data.get("lead_payout_date")

    deal_closing_date = None
    if isinstance(_deal_closing_date, str) and _deal_closing_date != "":
        deal_closing_date = datetime.datetime.strptime(
            _deal_closing_date, "%Y-%m-%d")
    deal_closing_date = deal_closing_date.strftime(
        "%Y-%m-%d") if deal_closing_date else None

    deal_created_time_c3 = None
    if isinstance(_deal_created_time_c3, str) and _deal_created_time_c3 != "":
        deal_created_time_c3 = datetime.datetime.strptime(
            _deal_created_time_c3, "%Y-%m-%dT%H:%M:%S+07:00")
    deal_created_time_c3 = deal_created_time_c3.strftime(
        "%Y-%m-%dT%H:%M:%SZ") if deal_created_time_c3 else None

    lead_payout_date = None
    if isinstance(_lead_payout_date, str) and _lead_payout_date != "":
        lead_payout_date = datetime.datetime.strptime(
            _lead_payout_date, "%Y-%m-%d")
    lead_payout_date = lead_payout_date.strftime(
        "%Y-%m-%d") if lead_payout_date else None

    crm_data['deal_closing_date'] = deal_closing_date
    crm_data['deal_created_time_c3'] = deal_created_time_c3
    crm_data['lead_payout_date'] = lead_payout_date

    result = lead_table.get_lead_by_id(
        db_session=rds_db.session, lead_id=lead_id)

    logger.info(f'LEAD ID >> {lead_id} WITH DATA >> {result}')
    if result is not None:
        try:
            lead_table.create_or_update(
                session=rds_db.session, data_object=crm_data
            )
            return JSONResponse(status_code=status.HTTP_202_ACCEPTED, content=jsonable_encoder(crm_data))
        except Exception as e:
            logger.error(f"Error updating lead {lead_id}: {e}")
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content=f"Error updating lead {lead_id}: {e}"
            )

    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content='Lead is not available in database!'
    )

@dashboard_router.get("/vn_affiliate_dashboard/{affiliate_id}", status_code=status.HTTP_200_OK)
async def vn_affiliate_dashboard(affiliate_id: int, country: Union[str, None] = "vn"):
    account_table = get_account_table(country)
    lead_table = get_lead_table(country)
    if not account_table.check_affiliate_id(rds_db.session, affiliate_id):
        return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED, content=f"affiliate_id = {affiliate_id} not found")

    member_ids = account_table.get_affiliate_team_ids(rds_db.session, str(affiliate_id))

    if len(member_ids) > 0 :
        member_ids.append(affiliate_id)
        dashboard_data_team = lead_table.get_aff_dashboard(
            db_session=rds_db.session,
            affiliate_ids=member_ids
        )
    else:
        dashboard_data_team = None

    dashboard_data = lead_table.get_aff_dashboard(
        db_session=rds_db.session,
        affiliate_ids=[affiliate_id]
    )

    individual_items = []
    team_items = []
    aff_account_data = account_table.get_affiliate_obj(
        rds_db.session, affiliate_id)

    if dashboard_data is not None:
        for data in dashboard_data:
            prepare_data = {
                "lead_id": data.lead_id,
                "lead_amount": data.amount,
                "is_converted": False if (data.deal_id == '' or data.deal_id == None) else True,
                "deal_id": data.deal_id,
                "deal_amount": data.deal_amount,
                "deal_package": data.deal_package,
                "deal_owner": "telesales" if aff_account_data.contract_type == "telesales" else "direct",
                "date": data.created_at,
                "deal_closing_date": data.deal_closing_date,
                "deal_stage": data.deal_stage,
                "payout_date": data.lead_payout_date,
                "affiliate_id": data.affiliate_id
            }
            individual_items.append(prepare_data)

    if dashboard_data_team is not None:
        for data in dashboard_data_team:
            prepare_data = {
                "lead_id": data.lead_id,
                "lead_amount": data.amount,
                "is_converted": False if (data.deal_id == '' or data.deal_id == None) else True,
                "deal_id": data.deal_id,
                "deal_amount": data.deal_amount,
                "deal_package": data.deal_package,
                "deal_owner": "telesales" if aff_account_data.contract_type == 'telesales' else "direct",
                "date": data.created_at,
                "deal_closing_date": data.deal_closing_date,
                "deal_stage": data.deal_stage,
                "payout_date": data.lead_payout_date,
                "affiliate_id": data.affiliate_id,
                "contract_type": aff_account_data.contract_type
            }
            team_items.append(prepare_data)

    response = {
        'total_items': len(individual_items),
        'data': individual_items,
        'team_data': team_items,
        'affiliate_discount_code': aff_account_data.affiliate_discount_code,
        'contract_type': aff_account_data.contract_type
    }

    return response

@dashboard_router.get("/vn_affiliate_payout_lead/{affiliate_id}", status_code=status.HTTP_200_OK)
async def vn_affiliate_payout(affiliate_id: int, country: Union[str, None] = "vn"):
    account_table = get_account_table(country)
    lead_table = get_lead_table(country)

    aff_data = account_table.get_affiliate_obj(rds_db.session, affiliate_id)
    return_items = []

    if not aff_data:
        return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED, content=f"affiliate_id {affiliate_id} not found")

    affiliate_data = lead_table.get_aff_dashboard(
        db_session=rds_db.session,
        affiliate_ids=[affiliate_id]
    )

    total_amount = 0
    if affiliate_data is not None:
        for data in affiliate_data:
            total_amount += int(data.amount)
            payout_affiliate = {
                'date': data.lead_payout_date,
                'order_date': data.created_at,
                'amount': data.deal_amount,
                'payout_method': 'Chuyển khoản ngân hàng',
                'status': data.lead_payout_status,
                'affiliate_id': data.affiliate_id
            }
            return_items.append(payout_affiliate)

    response = {
        'contract_type': aff_data.contract_type,
        'total_commission': 0,
        'total_items': len(return_items),
        'leads': return_items,
    }

    return response


@dashboard_router.get("/vn_affiliate_orders/{affiliate_id}", status_code=status.HTTP_200_OK)
async def vn_affiliate_orders(affiliate_id: int, country: Union[str, None] = "vn"):
    account_table = get_account_table(country)
    lead_table = get_lead_table(country)

    aff_data = account_table.get_affiliate_obj(rds_db.session, affiliate_id)
    return_items = {
        'total_commission': '',
        'leads': [],
        'total_leads': 0,
        'deals': [],
        'total_deals': 0,
    }

    if not aff_data:
        return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED, content=f"{affiliate_id} not found")

    member_ids = account_table.get_affiliate_team_ids(rds_db.session, str(affiliate_id))

    if len(member_ids) > 0 :
        member_ids.append(affiliate_id)
        affiliate_data = lead_table.get_aff_dashboard(
            db_session=rds_db.session,
            affiliate_ids=member_ids
        )
    else:
        affiliate_data = lead_table.get_aff_dashboard(
            db_session=rds_db.session,
            affiliate_ids=[affiliate_id]
        )

    total_amount = 0
    if affiliate_data is not None:
        for data in affiliate_data:
            total_amount += int(data.amount)
            if data.deal_id == '' or data.deal_id is None:
                payout_affiliate = {
                    'customer_name': data.full_name,
                    'order_number': data.lead_id,
                    'order_total': data.deal_amount,
                    'order_date': data.created_at,
                    'affiliate_id': data.affiliate_id
                }
                return_items['leads'].append(payout_affiliate)
            else:
                payout_affiliate = {
                    'customer_name': data.full_name,
                    'order_number': data.lead_id,
                    'order_total': data.amount,
                    'order_date': data.created_at,
                    'affiliate_id': data.affiliate_id
                }
                return_items['deals'].append(payout_affiliate)

    return_items['total_leads'] = len(return_items['leads'])
    return_items['total_deals'] = len(return_items['deals'])
    return_items['total_commission'] = 0

    return return_items
