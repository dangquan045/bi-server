from fastapi.encoders import jsonable_encoder
import logging

from fastapi import APIRouter, status, Request, Depends
from fastapi.responses import JSONResponse

from src.utils.helper import convert_body_to_dict
from src.pos import BOTCAKE
from src.schemas import b2c as b2c_schema
from src.elsa_ads.facebook.postback_events import postback_data_to_facebook_pixels
from src.elsa_ads.googleads.qualified_enhanced_conversion_lead import qualified_enhanced_conversion_lead
from src.routes.b2c.usecase.crm_module import send_event_qualified_to_pos
from src.models.elsa_zoho import zoho_helpers, zoho_services
from src.pos.settings import BOTCAKE_API_TOKEN_TH, BOTCAKE_API_TOKEN_TW, BOTCAKE_API_TOKEN_VN, BOTCAKE_API_TOKEN
from src.utils.enviroment import WEBHOOK_ZOHO_TOKEN
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
router = APIRouter(
    prefix="/b2c",
    tags=["api"],
)


@router.post("/deal_send_event_qualified_lead_to_pos", status_code=status.HTTP_200_OK)
async def webhook_deal_send_event_qualified_lead_to_pos(body_form: Request):
    ORDER_STATUS_PAID = 16
    crm_data = await convert_body_to_dict(b2c_schema.ZohoSendEventQualifiedLeadToPOSDeal, body_form)
    logger.info(f"deal_send_event_qualified_lead_to_pos: {crm_data}")
    token_hook = crm_data.get("token_hook")

    deal_id = crm_data.get("deal_id")
    sale_level_v2 = crm_data.get("sale_level_v2")
    pos_id = crm_data.get("pos_id")
    shop_id = crm_data.get("shop_id")

    if token_hook != WEBHOOK_ZOHO_TOKEN:
        return JSONResponse(content="invalid token hash",
                            status_code=status.HTTP_401_UNAUTHORIZED)

    if sale_level_v2.startswith("E6"):
        result = await send_event_qualified_to_pos(crm_id=deal_id, pos_id=pos_id, status=ORDER_STATUS_PAID, module="DEAL", shop_id=shop_id)
        return JSONResponse(content=result, status_code=status.HTTP_200_OK)


@router.post("/postback_deal_to_facebook")
async def webhook_postback_deal_to_facebook(body_form: Request):
    crm_data = await convert_body_to_dict(b2c_schema.ZohoPostBackFacebookDeal, body_form)
    logger.info(f"postback_deal_to_facebook: {crm_data}")
    token_hook = crm_data.get("token_hook")
    try:
        deal_id = crm_data.get("deal_id")
        fb_lead_id = crm_data.get("fb_lead_id")
        sale_level = crm_data.get("sale_level_v2")
        meta_event_name = crm_data.get("meta_event_name")

        if token_hook != WEBHOOK_ZOHO_TOKEN:
            return JSONResponse(content="invalid token hash",
                                status_code=status.HTTP_401_UNAUTHORIZED)

        res = postback_data_to_facebook_pixels(crm_id=deal_id, fb_lead_id=fb_lead_id, sale_level=sale_level, meta_event_name=meta_event_name, module="DEAL")
        return JSONResponse(content=res, status_code=status.HTTP_200_OK)

    except Exception as ex:
        logger.error(f"/postback_deal_to_facebook:: Server Error {ex}")
        return JSONResponse(content="Server error", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.post("/e6_qualified_enhanced_conversion_lead", status_code=status.HTTP_200_OK)
async def webhook_e6_qualified_enhanced_conversion_deal(body_form: Request):
    crm_data = await convert_body_to_dict(b2c_schema.ZohoE2QualifiedEnhancedConversionLead, body_form)
    logger.info(f"e6_qualified_enhanced_conversion_deal: {crm_data}")

    token_hook = crm_data.get("token_hook")
    try:
        lead_id = crm_data.get("lead_id")
        email = crm_data.get("email")
        phone = crm_data.get("phone")
        amount = crm_data.get("amount")
        country = crm_data.get("country")

        if token_hook != WEBHOOK_ZOHO_TOKEN:
            return JSONResponse(content="invalid token hash",
                                status_code=status.HTTP_401_UNAUTHORIZED)

        if country == "Thailand":
            customer_id = "9928021915"
            e6_conversion_action_id = "6509026443"
            rate_money = 35.46
        elif country == "Taiwan":
            customer_id = "9318750433"
            e6_conversion_action_id = "6774690450"
            rate_money = 32.04
        elif country.lower() == "hongkong":
            customer_id = "5939915674"
            e6_conversion_action_id = "7316523022"
            rate_money = 7.78
        elif country.lower() == "indonesia":
            customer_id = "9244328633"
            e6_conversion_action_id = "6810111505"
            rate_money = 16590
        elif country.lower() == "japan":
            customer_id = "7732611593"
            e6_conversion_action_id = "7454846119"
            rate_money = 94
        else:
            customer_id = "3903514621"
            e6_conversion_action_id = "6503807030"
            rate_money = 24000

        result = qualified_enhanced_conversion_lead(crm_id=lead_id, email=email, phone=phone, amount=amount, module="DEAL", customer_id=customer_id, rate_money=rate_money, e6_conversion_action_id=e6_conversion_action_id)
        return JSONResponse(content=result, status_code=status.HTTP_200_OK)

    except Exception as ex:
        logger.error(f"/e6_qualified_enhanced_conversion_lead:: Server Error {ex}, crm_data: {crm_data}")
        return JSONResponse(content=str(ex),
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.post("/clone_deal_from_deal_lost")
async def clone_deal_from_deal_lost(body_form: Request):
    try:
        crm_data = await convert_body_to_dict(b2c_schema.ZohoCloneDealFromDealLost, body_form)
        token_hook = crm_data.get("token_hook")
        deal_id = crm_data.get("deal_id")
        if token_hook != WEBHOOK_ZOHO_TOKEN:
            return JSONResponse(
                content="invalid token hash",
                status_code=status.HTTP_401_UNAUTHORIZED)

        logger.info(f"clone_deal_from_deal_lost:: Processing deal_id {deal_id}")
        new_deal_id = zoho_services.clone_deal_from_deal(in_deal_id=deal_id)

        if new_deal_id:
            return JSONResponse(
                content={'msg': 'Check clone_deal_from_deal_lost successfully',
                         'new_deal_id': new_deal_id},
                status_code=status.HTTP_201_CREATED
            )
        else:
            return JSONResponse(
                content=f'Check clone_deal_from_deal_lost successfully',
                status_code=status.HTTP_200_OK
            )
    except Exception as ex:
        logger.error(f"/clone_deal_from_deal_lost:: Server Error {ex}")
        return JSONResponse(
            content=str(ex),
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


@router.post("/convert_packagesold_to_package")
async def webhook_convert_packagesold_to_package(body_form: Request):
    try:
        crm_data = await convert_body_to_dict(b2c_schema.ZohoConvertPackageSoldToPackage, body_form)
        token_hook = crm_data.get("token_hook")

        if token_hook != WEBHOOK_ZOHO_TOKEN:
            return JSONResponse(content="invalid token hash",
                                status_code=status.HTTP_401_UNAUTHORIZED)

        deal_id = crm_data.get("deal_id")
        deal_package_sold = crm_data.get("deal_package_sold")
        deal_package = crm_data.get("deal_package")

        if zoho_helpers.is_quantity(deal_package) or isinstance(deal_package, dict):
            deal_package = zoho_helpers.break_quantity_memberships(deal_package)
            deal_package = dict(sorted(deal_package.items()))
        from_packagesold = zoho_helpers.get_package_from_package_sold(deal_package_sold)

        if isinstance(from_packagesold, dict):
            deal_package_from_packagesold = zoho_helpers.convert_package_to_str(from_packagesold)
            deal_package_from_packagesold = dict(sorted(deal_package_from_packagesold))
        else:
            deal_package_from_packagesold = from_packagesold

        if deal_package == deal_package_from_packagesold:
            return JSONResponse(content="OK", status_code=status.HTTP_200_OK)
        else:
            zoho_services.update_crm_fields(record_id=deal_id,
                                            field_value={
                                                'Package': f'{deal_package_from_packagesold}',
                                                'quantity_package': f'{deal_package_from_packagesold}',
                                                'package_payment': f'{deal_package_from_packagesold}',
                                            },
                                            _type='DEAL')
            logger.info(f"Updated deal_id {deal_id} from {deal_package} to {deal_package_from_packagesold}")
            return JSONResponse(content="OK", status_code=status.HTTP_200_OK)

    except Exception as ex:
        logger.error(f"Server Error cause {ex}")
        return JSONResponse(content=str(ex),
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.post("/botcake_send_deal_flow", status_code=status.HTTP_200_OK)
async def webhook_push_data_to_botcake(body_form: Request):
    try:
        crm_data = await convert_body_to_dict(b2c_schema.ZohoLeadConfirmOrder, body_form)
        token_hook = crm_data.get("token_hook")
        logger.info(f"send_flow_customer crm_data: {crm_data}")
        crm_data.pop("token_hook")
        psid = crm_data.get("psid", None)
        phone = crm_data.get("phone")
        amount = crm_data.get("amount")
        country = crm_data.get("country", "")
        flow_str = crm_data.get("flow_id", None)
        page_id = ""

        if flow_str is None:
            return JSONResponse(
                content="Internal Server Error",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        flow_ids = flow_str.split("|")
        for item in flow_ids:
            if "ID" in item and country == "Indonesia":
                flow_id = item.split("ID_")[1].strip()
                break
            elif country == "Thailand" and "TH" in item:
                flow_id = item.split("TH_")[1].strip()
                break
            elif country == "Taiwan" and "TW" in item:
                flow_id = item.split("TW_")[1].strip()
                break
            elif country == "" and "VN" in item:
                flow_id = item.split("VN_")[1].strip()
                break
            else:
                flow_id = None

        if not token_hook and token_hook != WEBHOOK_ZOHO_TOKEN:
            return JSONResponse(
                content="invalid token hash",
                status_code=status.HTTP_401_UNAUTHORIZED
            )
        api_token = BOTCAKE_API_TOKEN
        if psid is None or psid == "":
            if country == "Indonesia":
                psid = f"wa_62{phone[1:]}" if phone[0] == "0" else phone
        else:
            if country == "Indonesia":
                page_id = "waba_114894484991257"
            elif country == "Thailand":
                page_id = "102511802551403"
                api_token = BOTCAKE_API_TOKEN_TH
                if "_" in psid:
                    psid = psid.split("_")[1]
            elif country == "Taiwan":
                page_id = "177014248830691"
                api_token = BOTCAKE_API_TOKEN_TW
                if "_" in psid:
                    psid = psid.split("_")[1]
            elif country == "":
                page_id = "1404812802892809"
                api_token = BOTCAKE_API_TOKEN_VN
                if "_" in psid:
                    psid = psid.split("_")[1]

        if not psid or not page_id or not flow_id:
            logger.warning(f"psid: {psid}, page_id: {page_id}, flow_id: {flow_id} can not be empty.")
            return

        amount_format = "{:0,.0f}".format(int(amount))
        new_currency = amount_format.replace(",", ".")

        botcake_data = {
            "flow_id": int(flow_id),
            "psid": psid,
            "payload": {
                "lead_name": crm_data.get("lead_name"),
                "lead_id": crm_data.get("lead_id"),
                "email": crm_data.get("email"),
                "phone": crm_data.get("phone"),
                "package_name": crm_data.get("package_name"),
                "amount": new_currency,
                "discount_code": crm_data.get("discount_code"),
            }
        }
        logger.info(f"botcake data >>> {botcake_data}")

        botcake_api = BOTCAKE(api_token=api_token)
        result = await botcake_api.send_flow_customer(crm_data=botcake_data, page_id=page_id)
        logger.info(f"send_flow_customer result: {result}")
        return JSONResponse(scontent="OK", tatus_code=status.HTTP_200_OK)

    except Exception as e:
        logger.error(f"Server Error cause {e}")
        return JSONResponse(content=str(e), status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
