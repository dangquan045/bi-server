from typing import Union
from fastapi import APIRouter, status, Request
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
import json
import pendulum
from src.models.rds import rds_db
from src.models.postgres import affiliate as b2c_table
from src.routes.affiliate.api import get_account_table, get_lead_table, COUNTRIES

admin_router = APIRouter(
    prefix="/e", tags=['APIs'],
    dependencies=[
        # Depends(RateLimiter(times=50, seconds=5))
    ],
)

@admin_router.get("/admin/affiliates/", status_code=status.HTTP_200_OK)
async def get_affiliates(_page: int = None, s_affiliate_id: int = 0, country: Union[str, None] = "vn"):
    try:
        assert country in COUNTRIES, f"Invalid country code: {country}"
    except AssertionError as e:
        return JSONResponse(content=str(e), status_code=status.HTTP_404_NOT_FOUND)
    account_table = get_account_table(country)

    if _page is None:
        _page = 1
    affiliates = account_table.get_affiliates(
        db_session = rds_db.session,
        page = (_page - 1) * 20
    )
    if s_affiliate_id:
        aff_account_data = account_table.get_affiliate_obj(
            rds_db.session, s_affiliate_id
        )
        affiliates = {
            "total_rows": 1,
            "per_page": 1,
            "affiliates": [aff_account_data]
        }
    return affiliates

@admin_router.get("/admin/affiliate/{affiliate_id}", status_code=status.HTTP_200_OK)
async def get_affiliate(affiliate_id: int, country: Union[str, None] = "vn"):
    try:
        assert country in COUNTRIES, f"Invalid country code: {country}"
    except AssertionError as e:
        return JSONResponse(content=str(e), status_code=status.HTTP_404_NOT_FOUND)
    account_table = get_account_table(country)
    lead_table = get_lead_table(country)

    try:
        is_affiliate_exist = account_table.check_affiliate_id(rds_db.session, affiliate_id)
        if not is_affiliate_exist:
            return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED, content=f"{affiliate_id} not found")
    except Exception as e:
        return JSONResponse(status_code=status.HTTP_401_UNAUTHORIZED, content=str(e))

    affiliate_data = lead_table.get_aff_dashboard(
        db_session=rds_db.session,
        affiliate_ids=[affiliate_id]
    )

    aff_account_data = account_table.get_affiliate_obj(
        rds_db.session, affiliate_id)

    account_data_prepare = {
        "id_image_1": aff_account_data.id_image_1,
        "id_image_2": aff_account_data.id_image_2,
        "full_name": aff_account_data.full_name,
        "crm_account_id": aff_account_data.crm_account_id,
        "account": aff_account_data.account,
        "date_issued": aff_account_data.date_issued,
        "contract_type": aff_account_data.contract_type,
        "email": aff_account_data.email,
        "place_issued": aff_account_data.place_issued,
        "contract_date": aff_account_data.contract_date,
        "phone": aff_account_data.phone,
        "bank_name": aff_account_data.bank_name,
        "affiliate_discount_code": aff_account_data.affiliate_discount_code,
        "landing_page_link": aff_account_data.landing_page_link,
        "bank_account_no": aff_account_data.bank_account_no,
        "job_title": aff_account_data.job_title,
        "created_at": aff_account_data.created_at,
        "tax_code": aff_account_data.tax_code,
        "bank_account_name": aff_account_data.bank_account_name,
        "affiliate_id": aff_account_data.affiliate_id,
        "id_code": aff_account_data.id_code,
        "bank_account_branch": aff_account_data.bank_account_branch,
    }
    response = {
        **account_data_prepare,
        "leads": affiliate_data,
    }

    return response

@admin_router.get("/admin/leads/", status_code=status.HTTP_200_OK)
async def get_all_leads(_page: int = None, affiliate_id: int = None, country: Union[str, None] = "vn"):
    try:
        assert country in COUNTRIES, f"Invalid country code: {country}"
    except AssertionError as e:
        return JSONResponse(content=str(e), status_code=status.HTTP_404_NOT_FOUND)
    lead_table = get_lead_table(country)
    if _page is None:
        _page = 1

    leads = lead_table.get_all_leads(
        db_session = rds_db.session,
        page=_page
    )
    if affiliate_id:
        lead_filtered = lead_table.get_aff_dashboard(
            db_session=rds_db.session,
            affiliate_ids=[affiliate_id]
        )
        leads = {
            "total_rows": len(lead_filtered),
            "per_page": 20,
            "leads": lead_filtered[(_page-1)*20 :_page*20 - 1]
        }

    return leads

@admin_router.get("/admin/affiliate_get_lead/{lead_id}", status_code=status.HTTP_200_OK)
async def get_lead(lead_id: str, country: Union[str, None] = "vn"):
    try:
        assert country in COUNTRIES, f"Invalid country code: {country}"
    except AssertionError as e:
        return JSONResponse(content=str(e), status_code=status.HTTP_404_NOT_FOUND)
    lead_table = get_lead_table(country)
    lead_data = lead_table.get_lead_by_id(
        db_session=rds_db.session,
        lead_id=lead_id
    )
    if lead_data is not None:
        return lead_data
    else:
        return []

@admin_router.post("/admin/create_or_update_account", status_code=status.HTTP_201_CREATED)
async def create_or_update_account(request: Request):
    body = await request.body()
    data_dict: dict = json.loads(body.decode("utf-8"))
    action = data_dict.get("action", None)
    data_dict.pop("action")
    affiliate_id = data_dict.get("affiliate_id")
    country = data_dict.get("country", "vn")
    try:
        assert country in COUNTRIES, f"Invalid country code: {country}"
    except AssertionError as e:
        return JSONResponse(content=str(e), status_code=status.HTTP_404_NOT_FOUND)
    account_table = get_account_table(country)

    if type(affiliate_id) != int:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=f"Should the key affiliate_id is number"
        )
    account_table.create_or_update_affiliate(
        db_session=rds_db.session,
        db_obj=data_dict
    )
    if action == "add":
        return JSONResponse(status_code=status.HTTP_202_ACCEPTED, content=jsonable_encoder(data_dict))
    else:
        return JSONResponse(status_code=status.HTTP_200_OK, content={"msg": "Cập nhật thành công"})

@admin_router.post("/admin/create_or_update_lead", status_code=status.HTTP_201_CREATED)
async def create_or_update_lead(request: Request, country: Union[str, None] = "vn"):
    try:
        assert country in COUNTRIES, f"Invalid country code: {country}"
    except AssertionError as e:
        return JSONResponse(content=str(e), status_code=status.HTTP_404_NOT_FOUND)
    account_table = get_account_table(country)
    lead_table = get_lead_table(country)

    body = await request.body()
    data_dict: dict = json.loads(body.decode("utf-8"))

    NOW = pendulum.now(tz='Asia/Ho_Chi_Minh')
    data_dict.pop("action")

    affiliate_id = data_dict.get("affiliate_id")
    crm_account_id = account_table.get_crm_id_from_affiliate_id(
        db_session=rds_db.session,
        affiliate_id=affiliate_id
    )

    if not crm_account_id:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=f"Cannot found affiliate_id {affiliate_id} or get invalid data"
        )

    if data_dict.get("lead_payout_date") is None:
        payout_date = NOW.add(months=1).replace(day=15).to_date_string()
    else:
        payout_date = data_dict.get("lead_payout_date")

    data_lead = {
        "lead_id": data_dict.get("lead_id"),
        "affiliate_id": data_dict.get("affiliate_id"),
        "full_name": data_dict.get("full_name"),
        "phone_number": data_dict.get("phone_number"),
        "email": data_dict.get("email"),
        "package": data_dict.get("package"),
        "amount": data_dict.get("amount"),
        "other_data": data_dict.get("other_data", None),
        "lead_source": data_dict.get("lead_source", None),
        "utm_source": "Affiliate-B2C",
        "utm_medium": data_dict.get("utm_medium", None),
        "utm_campaign": data_dict.get("utm_campaign", None),
        "utm_content": data_dict.get("utm_content", None),
        "utm_term": data_dict.get("utm_term", None),
        "discount_code": data_dict.get("discount_code", None),
        "deal_id": data_dict.get("deal_id", None),
        "deal_amount": data_dict.get("deal_amount", None),
        "deal_package": data_dict.get("deal_package", None),
        "deal_owner": data_dict.get("deal_owner", None),
        "deal_stage": data_dict.get("deal_stage", None),
        "deal_closing_date": data_dict.get("deal_closing_date", None),
        "lead_payout_date": payout_date,
        "lead_payout_status": data_dict.get("lead_payout_status", None),
    }

    try:
        lead_table.create_or_update(rds_db.session, data_lead)
        return JSONResponse(content={"msg": "Success"})
    except:
        raise JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content={"msg": "failed"})

@admin_router.post("/admin/delete_lead", status_code=status.HTTP_200_OK)
async def affiliate_delete_lead(request: Request, country: Union[str, None] = "vn"):
    try:
        assert country in COUNTRIES, f"Invalid country code: {country}"
    except AssertionError as e:
        return JSONResponse(content=str(e), status_code=status.HTTP_404_NOT_FOUND)
    lead_table = get_lead_table(country)

    body = await request.body()
    data_dict: dict = json.loads(body.decode("utf-8"))
    lead_id = data_dict.get("lead_id")
    if lead_id is None:
        return JSONResponse(content={"msg": "lead not found"}, status_code=status.HTTP_404_NOT_FOUND)
    try:
        lead_table.delete(rds_db.session, lead_id)
        return JSONResponse(content={"msg": "Xóa thành công"})
    except Exception as e:
        print(e)
        return JSONResponse(content={"msg": "Xóa không thành công"}, status_code=status.HTTP_404_NOT_FOUND)

@admin_router.post("/admin/delete_affiliate", status_code=status.HTTP_200_OK)
async def affiliate_delete_affiliate(request: Request, country: Union[str, None] = "vn"):
    try:
        assert country in COUNTRIES, f"Invalid country code: {country}"
    except AssertionError as e:
        return JSONResponse(content=str(e), status_code=status.HTTP_404_NOT_FOUND)
    account_table = get_account_table(country)

    body = await request.body()
    data_dict: dict = json.loads(body.decode("utf-8"))
    affiliate_id = data_dict.get("affiliate_id")
    if affiliate_id is None:
        return JSONResponse(content={"msg": "affiliate not found"}, status_code=status.HTTP_404_NOT_FOUND)
    try:
        account_table.delete(rds_db.session, affiliate_id)
        return JSONResponse(content={"msg": "Xóa thành công"}, status_code=status.HTTP_200_OK)
    except Exception as e:
        raise e
