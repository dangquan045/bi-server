import json
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, status, Request, Depends
from fastapi.responses import JSONResponse

from src.utils.helper import convert_body_to_dict
from src.models.rds import rds_db
from src.pos import BOTCAKE
from src.models.postgres import b2c as b2c_table
from src.elsa_ads.facebook.postback_events import postback_data_to_facebook_pixels
from src.elsa_ads.googleads.gclid_parser import parse_google_ads_info_from_gclid
from src.elsa_ads.googleads.qualified_enhanced_conversion_lead import qualified_enhanced_conversion_lead
from src.models.elsa_zoho import zoho_helpers, zoho_services
from src.models.elsa_zoho.lead_phone_handler import convert_phone_number
from src.pos.settings import BOTCAKE_API_TOKEN_TH, BOTCAKE_API_TOKEN_TW, BOTCAKE_API_TOKEN_VN, BOTCAKE_API_TOKEN
from src.utils.enviroment import WEBHOOK_ZOHO_TOKEN
from src.schemas import b2c
from src.external.notification_server import send_mail_by_sendgrid
from src.routes.b2c.usecase.crm_module import send_event_qualified_to_pos
from src.routes.b2c.usecase.common import __get_vnd_currency_rate
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
router = APIRouter(
    prefix="/b2c",
    tags=["api"],
)

NOTIFICATION_EMAIL_TO_LOGISTICS_TEMPLATE_ID = "d-5418be550a8f45189c191a67e31f4d96"
NOTIFICATION_EMAIL_TO_LEAL_OWNER_TEMPLATE_ID = "d-c4984d6f8c224ea1875824ca549a4963"

@router.post("/lead_send_event_qualified_lead_to_pos", status_code=status.HTTP_200_OK)
async def webhook_lead_send_event_qualified_lead_to_pos(body_form: Request):
    ORDER_STATUS_CONFIRMED = 1
    try:
        crm_data = await convert_body_to_dict(b2c.ZohoSendEventQualifiedLeadToPOSLead, body_form)
        logger.info(f"lead_send_event_qualified_lead_to_pos: {crm_data}")
        token_hook = crm_data.get("token_hook")
        old_shop_reason_v2 = ['E2']
        new_shop_reason_v2 = ['E2', 'E3', 'E4', 'E5', 'E6']

        lead_id = crm_data.get("lead_id")
        crm_reason_v2 = crm_data.get("crm_reason_v2")
        pos_id = crm_data.get("pos_id")
        shop_id = crm_data.get("shop_id", "3258000")

        if token_hook != WEBHOOK_ZOHO_TOKEN:
            return JSONResponse(content="invalid token hash",
                                status_code=status.HTTP_401_UNAUTHORIZED)

        if shop_id == "3258000":
            if not any(crm_reason_v2.startswith(reason) for reason in old_shop_reason_v2):
                logger.info(f"CRM Reason V2 {crm_reason_v2} not contain E2 for shop_id {shop_id}")
                return JSONResponse(
                    content=f'CRM Reason V2 not contain E2',
                    status_code=status.HTTP_204_NO_CONTENT
                )

        elif shop_id == "30054691":
            if not any(crm_reason_v2.startswith(reason) for reason in new_shop_reason_v2):
                logger.info(f"CRM Reason V2 {crm_reason_v2} not contain E2 for shop_id {shop_id}")
                return JSONResponse(
                    content=f'CRM Reason V2 not contain E2',
                    status_code=status.HTTP_204_NO_CONTENT
                )

        await send_event_qualified_to_pos(crm_id=lead_id, pos_id=pos_id, status=ORDER_STATUS_CONFIRMED, module="LEAD", shop_id=shop_id)
    except Exception as e:
        return JSONResponse(content=str(e), status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


@router.post("/postback_lead_to_facebook", status_code=status.HTTP_200_OK)
async def webhook_postback_lead_to_fb_pixels(body_form: Request):
    try:
        crm_data = await convert_body_to_dict(b2c.ZohoPostBackFacebookLead, body_form)
        logger.info(f"postback_leal_to_facebook: {crm_data}")
        token_hook = crm_data.get("token_hook")
        lead_id = crm_data.get("lead_id")
        fb_lead_id = crm_data.get("fb_lead_id", "")
        sale_level = crm_data.get("sale_level_v2")
        meta_event_name = crm_data.get("meta_event_name")

        if token_hook != WEBHOOK_ZOHO_TOKEN:
            return JSONResponse(content="invalid token hash",
                                status_code=status.HTTP_401_UNAUTHORIZED)

        res = postback_data_to_facebook_pixels(crm_id=lead_id, fb_lead_id=fb_lead_id, sale_level=sale_level, meta_event_name=meta_event_name, module="LEAD")
        return JSONResponse(content=res, status_code=status.HTTP_200_OK)

    except Exception as ex:
        logger.error(f"/postback_lead_to_facebook:: Server Error {ex}, crm_data: {crm_data}")
        return JSONResponse(content=str(ex),
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.post("/e2_qualified_enhanced_conversion_lead", status_code=status.HTTP_200_OK)
async def webhook_e2_qualified_enhanced_conversion_lead(body_form: Request):
    try:
        crm_data = await convert_body_to_dict(b2c.ZohoE2QualifiedEnhancedConversionLead, body_form)
        logger.info(f"e2_qualified_enhanced_conversion_lead: {crm_data}")
        token_hook = crm_data.get("token_hook")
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
            e2_conversion_action_id = "6509026260"
            rate_money = 35.46
        elif country == "Taiwan":
            customer_id = "9318750433"
            e2_conversion_action_id = "6853047033"
            rate_money = 32.04
        elif country.lower() == "hongkong":
            customer_id = "5939915674"
            e2_conversion_action_id = "7316583095"
            rate_money = 7.78
        elif country.lower() == "indonesia":
            customer_id = "9244328633"
            e2_conversion_action_id = "6806300551"
            rate_money = 16590
        elif country.lower() == "japan":
            customer_id = "7732611593"
            e2_conversion_action_id = "7454843959"
            rate_money = 94
        else:
            customer_id = "3903514621"
            e2_conversion_action_id = "6503690062"
            rate_money = 24000

        result = qualified_enhanced_conversion_lead(crm_id=lead_id, email=email, phone=phone, amount=amount, module="LEAD", customer_id=customer_id, rate_money=rate_money, e2_conversion_action_id=e2_conversion_action_id)
        if isinstance(result, JSONResponse):
            return result
        return JSONResponse(content=result, status_code=status.HTTP_200_OK)

    except Exception as ex:
        logger.error(f"/e2_qualified_enhanced_conversion_lead:: Server Error {ex}")
        return JSONResponse(content=str(ex),
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.post("/check_dup_and_junk_lead")
async def webhook_check_dup_and_junk_lead(body_form: Request):
    crm_data = await body_form.json()
    try:
        if crm_data:
            token_hook = crm_data.get("token_hook")
            current_lead_id = crm_data.get("current_lead_id", "")
            current_lead_name = crm_data.get("current_lead_name", "")
            current_created_time = crm_data.get("current_created_time", "")
            _current_lead_phone = crm_data.get("current_lead_phone", "")
            current_lead_email = crm_data.get("current_lead_email", "")
            if token_hook != WEBHOOK_ZOHO_TOKEN:
                return JSONResponse(content="invalid token hash",
                                    status_code=status.HTTP_401_UNAUTHORIZED)
            if len(_current_lead_phone) < 10:
                zoho_services.update_crm_fields(record_id=current_lead_id,
                                                field_value={
                                                    'CRM_Reason_V2': 'C3_Junk',
                                                },
                                                _type='LEAD')
                return JSONResponse(
                    content=f'{current_lead_id} is junk',
                    status_code=status.HTTP_200_OK,
                )
            if _current_lead_phone == "098000000":
                return JSONResponse(
                    content=f'{current_lead_id} skip pipeline',
                    status_code=status.HTTP_200_OK,
                )

            current_lead_phone = convert_phone_number(_current_lead_phone)

            duplicated_phone, P_owner_email = zoho_services.search_lead_by_phone(
                current_lead_id=current_lead_id,
                current_lead_name=current_lead_name,
                current_created_time=current_created_time,
                phone=current_lead_phone,
                email=current_lead_email
            )

            duplicated_email, E_owner_email = zoho_services.search_lead_by_email(
                current_lead_id=current_lead_id,
                current_lead_name=current_lead_name,
                current_created_time=current_created_time,
                phone=current_lead_phone,
                email=current_lead_email,
            )

            logger.info(f"duplicated_phone >> {duplicated_phone}")
            logger.info(f"P_owner_email >> {P_owner_email}")
            if duplicated_phone:
                if P_owner_email is not None:
                    data = {
                        'subject': f"[CRM - DUPLICATED LEAD] - {current_lead_id}",
                        'current_lead_id': current_lead_id,
                        'current_lead_name': current_lead_name,
                        'current_created_time': current_created_time,
                        'phone_number': current_lead_phone,
                    }
                    await send_mail_by_sendgrid(
                        template_id=NOTIFICATION_EMAIL_TO_LEAL_OWNER_TEMPLATE_ID,
                        emails=[current_lead_email],
                        data=data,
                        sender_name=None,
                        cc_emails=['crm.admin@elsanow.io'])

                return JSONResponse(
                    content=f'{current_lead_id} with {current_lead_phone} was '
                            'duplicated/assigned/converted/unqualified.',
                    status_code=status.HTTP_200_OK,
                )
            else:
                logger.info(f"duplicated_email >> {duplicated_email}")
                logger.info(f"E_owner_email >> {E_owner_email}")
                if duplicated_email:
                    if E_owner_email is not None:
                        data = {
                            'subject': f"[CRM - DUPLICATED LEAD] - {current_lead_id}",
                            'current_lead_id': current_lead_id,
                            'current_lead_name': current_lead_name,
                            'current_created_time': current_created_time,
                            'phone_number': current_lead_phone,
                        }
                        await send_mail_by_sendgrid(
                            template_id=NOTIFICATION_EMAIL_TO_LEAL_OWNER_TEMPLATE_ID,
                            emails=[E_owner_email],
                            data=data, sender_name=None,
                            cc_emails=['crm.admin@elsanow.io'])

                    return JSONResponse(
                        content=f'{current_lead_id} with {current_lead_phone} was '
                                'duplicated/assigned/converted/unqualified.',
                        status_code=status.HTTP_200_OK
                    )

                else:
                    return JSONResponse(
                        content=f'{current_lead_id} is unique.',
                        status_code=status.HTTP_200_OK
                    )

    except Exception as ex:
        logger.error(f"/check_dup_and_junk_lead:: Server Error cause {ex}")
        return JSONResponse(content=str(ex),
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


@router.post("/update_created_time_E2_first_time")
async def update_created_time_E2_first_time(body_form: Request):
    crm_data = await convert_body_to_dict(b2c.ZohoValidateLeadUpdateReason, body_form)
    logger.info(f"Proccesing LEAD: {crm_data}")
    token_hook = crm_data.get("token_hook")
    lead_id = crm_data.get("lead_id")
    crm_reason_v2 = crm_data.get("crm_reason_v2")
    created_time_e2 = crm_data.get("created_time_e2")

    if token_hook != WEBHOOK_ZOHO_TOKEN:
        return JSONResponse(content="invalid token hash", status_code=status.HTTP_401_UNAUTHORIZED)

    if crm_reason_v2 != None and 'E2' in crm_reason_v2 and created_time_e2 is None:
        TODAY = datetime.now(timezone.utc).replace(tzinfo=None)
        TODAY_STRING = TODAY.strftime('%Y-%m-%dT%H:%M:%SZ')
        response = zoho_services.update_crm_fields(
            record_id=lead_id,
            field_value={
                "Created_Time_E2": TODAY_STRING
            },
            _type='LEAD'
        )
        logger.info(
                f"Updated LEAD.{lead_id}: Headers: {response.headers}. Response: {response.text}")
        return JSONResponse(content={"msg": "Success"})

@router.post("/convert_cod_lead_to_deal")
async def webhook_convert_cod_lead_to_deal(body_form: Request):
    try:
        crm_data = await convert_body_to_dict(b2c.ZohoConvertCODLeadToDeal, body_form)
        token_hook = crm_data.get("token_hook")
        lead_id = crm_data.get("lead_id")
        package = crm_data.get("package")
        lead_name = crm_data.get("lead_name")
        lead_phone = crm_data.get("lead_phone")
        email = crm_data.get("email")
        amount = crm_data.get("amount")

        if token_hook != WEBHOOK_ZOHO_TOKEN:
            return JSONResponse(content="invalid token hash",
                                status_code=status.HTTP_401_UNAUTHORIZED)

        logger.info(f"/convert_cod_lead_to_deal:: handle lead_id {lead_id}")
        _package = zoho_helpers.package_sold_to_membership(package_sold=package)
        deal_id = zoho_services.convert_lead_cod_into_deal(lead_id=lead_id, lead_name=lead_name,
                                                           phone_number=lead_phone, email=email,
                                                           amount=amount, package=_package)
        if deal_id:
            data = {
                'subject': f"LEAD COD CONVERTED TO DEAL - {lead_id}",
                'lead_name': lead_name,
                'lead_id': lead_id,
                'deal_id': deal_id
            }
            await send_mail_by_sendgrid(
                template_id=NOTIFICATION_EMAIL_TO_LOGISTICS_TEMPLATE_ID,
                emails=['logistics@elsanow.io'],
                data=data, sender_name=None,
                cc_emails=['crm.admin@elsanow.io'])

            return JSONResponse(
                content="/convert_cod_lead_to_deal:: Success",
                status_code=status.HTTP_200_OK,
            )
        else:
            return JSONResponse(
                content="/convert_cod_lead_to_deal:: Failed",
                status_code=status.HTTP_200_OK,
            )

    except Exception as ex:
        logger.error(f"/convert_cod_lead_to_deal:: Server Error cause {ex}")
        return JSONResponse(content=str(ex),
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.post("/convert_package_to_packagename")
async def webhook_convert_packagesold_to_package(body_form: Request):
    try:
        crm_data = await convert_body_to_dict(b2c.ZohoConvertPackageToPackageName, body_form)
        token_hook = crm_data.get("token_hook")
        if token_hook != WEBHOOK_ZOHO_TOKEN:
            return JSONResponse(content="invalid token hash",
                                status_code=status.HTTP_401_UNAUTHORIZED)
        lead_id = crm_data.get("lead_id")
        _package = crm_data.get("lead_package") # Package
        if len(_package) > 120:
            logger.error(f"Package too long: {_package}")
            return JSONResponse(content="Package too long", status_code=status.HTTP_200_OK)
        lead_package = "one_month_credit" if _package == "one_month_credit1" else _package
        lead_package_name = crm_data.get("lead_package_name") # Package Name
        country = crm_data.get("country", "")
        packagename_from_package = zoho_helpers.convert_packagename_from_package(lead_package, country)

        if lead_package_name == packagename_from_package:
            return JSONResponse(content="No content", status_code=status.HTTP_204_NO_CONTENT)
        else:
            if packagename_from_package is None:
                packagename_from_package = lead_package_name

            zoho_services.update_crm_fields(record_id=lead_id,
                                            field_value={
                                                'Package_Name': f'{packagename_from_package}',
                                                'quantity_package': f'{lead_package}',
                                                'package_payment': f'{lead_package}',
                                            },
                                            _type='LEAD')
            logger.info(f"Updated lead_id {lead_id} from {lead_package_name} to {packagename_from_package}")
            return JSONResponse(content="OK", status_code=status.HTTP_200_OK)

    except Exception as ex:
        logger.error(f"Server Error cause {str(ex)}")
        return JSONResponse(content=str(ex),
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


@router.post("/convert_quantity_lead")
async def webhook_convert_quantity_lead(body_form: Request):
    try:
        crm_data = await convert_body_to_dict(b2c.ZohoConvertQuantityLead, body_form)
        token_hook = crm_data.get("token_hook")

        if token_hook != WEBHOOK_ZOHO_TOKEN:
            return JSONResponse(content="invalid token hash",
                                status_code=status.HTTP_401_UNAUTHORIZED)
        lead_id = crm_data.get("lead_id")
        lead_name = crm_data.get("lead_name")
        phone = crm_data.get("phone")
        email = crm_data.get("lead_name")
        amount = crm_data.get("amount")
        lead_owner_id = json.loads(crm_data.get("lead_owner")).get("id", 3360854000158352174)
        payment_method = crm_data.get("payment_method", "COD")

        deal_id = zoho_services.convert_lead_to_deal(
            record_id=lead_id,
            payment_method=payment_method,
            amount=amount,
            deal_name=lead_name,
            phone=phone,
            email=email,
            lead_owner_id=lead_owner_id
        )

        return JSONResponse(
            content={"msg": "Successfully",
                     "deal_id": deal_id},
            status_code=status.HTTP_201_CREATED
        )

    except Exception as ex:
        logger.error(f"Server Error cause {ex}")
        return JSONResponse(content=str(ex),
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.post("/parse_google_ads_from_gclid", status_code=status.HTTP_200_OK)
async def webhook_parse_google_ads_from_gclid(
        body: b2c.ZohoValidateGoogleAds = Depends(b2c.ZohoValidateGoogleAds.as_form),
):
    crm_data = body.dict()
    token_hook = crm_data.get("token_hook")
    lead_id = crm_data.get("lead_id")
    lead_created_timestamp: int = crm_data.get("lead_created_time").timestamp()
    gclid = crm_data.get("gclid")

    if token_hook != WEBHOOK_ZOHO_TOKEN:
        return JSONResponse(
            content="invalid token hash",
            status_code=status.HTTP_401_UNAUTHORIZED
        )

    if len(gclid) < 50:
        # Minimum length of gclid equal 55 characters
        return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=f"Invalid gclid, got {gclid}")

    if not gclid:
        return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=f"Not found gclid")
    try:
        google_data = parse_google_ads_info_from_gclid(gclid, lead_created_timestamp)
    except:
        logger.error("parse_google_ads_info_from_gclid is not successful.")
        google_data = None

    try:
        if not google_data:
            logger.info(f"Can not query {lead_id}'s ads info from {gclid}. Retry after 60 minutes...")
            db_obj = {
                "lead_id": lead_id,
                "lead_created_time": str(crm_data.get("lead_created_time")),
                "gclid": crm_data.get("gclid"),
                "is_updated": False,
                "is_closed_won": False
            }
            b2c_table.ZohoGoogleAdsDemographic.save_and_count_num_of_try(
                db_session=rds_db.session,
                db_obj=db_obj,
                lead_id=lead_id
            )
            return JSONResponse(content=db_obj)

        elif isinstance(google_data, dict):
            logger.info(f"Query executed successfully {lead_id}'s ads info from {gclid}.")
            db_obj = {
                "lead_id": lead_id,
                "lead_created_time": crm_data.get("lead_created_time"),
                "conversion_date": google_data.get("conversion_date"),
                "ad_group_ad_id": google_data.get("ads_id"),
                "G_Ad_Type": google_data.get("G_Ad_Type"),
                "G_Device_Type": google_data.get("G_Device_Type"),
                "G_Matchtype": google_data.get("G_Matchtype"),
                "G_Keyword": google_data.get("G_Keyword"),
                "UTM_Campaign": google_data.get("UTM_Campaign"),
                "campaign_id": google_data.get("campaign_id"),
                "UTM_Medium": google_data.get("UTM_Medium"),
                "adset_id": google_data.get("adset_id"),
                "geo": google_data.get("G_Geo_Target"),
                "gclid": crm_data.get("gclid"),
                "is_updated": True,
                "video_title": google_data.get("video_title"),
                "placement": google_data.get("placement"),
            }

            google_data["UTM_Medium_1"] = google_data.get("UTM_Medium")
            google_data.pop("UTM_Medium")
            zoho_services.update_crm_fields(
                record_id=lead_id,
                field_value=google_data,
                _type='LEAD'
            )
            b2c_table.ZohoGoogleAdsDemographic.create_or_update(
                session=rds_db.session,
                data_object=db_obj
            )
            return JSONResponse(content=db_obj)
    except Exception as ex:
        return JSONResponse(content=str(ex), status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.post("/botcake_send_flow", status_code=status.HTTP_200_OK)
async def webhook_push_data_to_botcake(body_form: Request):
    try:
        crm_data = await convert_body_to_dict(b2c.ZohoLeadConfirmOrder, body_form)
        token_hook = crm_data.get("token_hook")
        logger.info(f"send_flow_customer crm_data: {crm_data}")
        crm_data.pop("token_hook")
        psid = crm_data.get("psid", None)
        phone = crm_data.get("phone")
        amount = crm_data.get("amount")
        country = crm_data.get("country", "")
        flow_str = crm_data.get("flow_id", None)
        page_id = ""
        currency_rate = 1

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
                currency_rate = await __get_vnd_currency_rate('IDR')
        else:
            if country == "Indonesia":
                page_id = "waba_114894484991257"
                currency_rate = await __get_vnd_currency_rate('IDR')
            elif country == "Thailand":
                currency_rate = await __get_vnd_currency_rate('THB')*100
                page_id = "102511802551403"
                api_token = BOTCAKE_API_TOKEN_TH
                if "_" in psid:
                    psid = psid.split("_")[1]
            elif country == "Taiwan":
                currency_rate = await __get_vnd_currency_rate('TWD')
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

        new_currency = int(amount)/currency_rate
        amount_format = "{:0,.0f}".format(int(new_currency))

        botcake_data = {
            "flow_id": int(flow_id),
            "psid": psid,
            "payload": {
                "lead_name": crm_data.get("lead_name"),
                "lead_id": crm_data.get("lead_id"),
                "email": crm_data.get("email"),
                "phone": crm_data.get("phone"),
                "package_name": crm_data.get("package_name"),
                "amount": amount_format,
                "discount_code": crm_data.get("discount_code"),
            }
        }
        logger.info(f"botcake data >>> {botcake_data}")

        botcake_api = BOTCAKE(api_token=api_token)
        result = await botcake_api.send_flow_customer(crm_data=botcake_data, page_id=page_id)
        logger.info(f"send_flow_customer result: {result}")
        return JSONResponse(content="OK", status_code=status.HTTP_200_OK)

    except Exception as e:
        logger.error(f"Server Error cause {e}")
        return JSONResponse(content=str(e), status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.post("/subform_on_modify", status_code=status.HTTP_200_OK)
async def webhook_handle_on_subform_change(body_form: Request):
    try:
        crm_data = await convert_body_to_dict(b2c.ZohoLeadTriggerChangeSubform, body_form)
        token_hook = crm_data.get("token_hook")
        if token_hook != "ElsaZohoXXXXXXX":
            return JSONResponse(content="invalid token hash", status_code=status.HTTP_401_UNAUTHORIZED)

        order_information = crm_data.get("order_information")
        if order_information != "":
            logger.info(f"subform data changed: {crm_data}")
            lead_id = crm_data.get("lead_id")
            deal_id = crm_data.get("deal_id")
            record_id = lead_id if lead_id else deal_id
            _type = "LEAD" if lead_id else "DEAL"
            order_information_list = json.loads(order_information)
            membership_quantity = {}
            membership_amount = {}

            for item in order_information_list:
                membership_quantity.update({
                    item["Package_Name"]: int(item["Quantity"])
                })

            for item in order_information_list:
                membership_amount.update({
                    item["Package_Name"]: int(item["Total_Amount"])
                })
            new_membership = zoho_helpers.convert_package_to_str_new(membership_quantity)

            if new_membership != crm_data.get("package"):
                total_e3 = sum(membership_quantity.values())
                total_amount = 0
                for order in order_information_list:
                    total_amount += order["Total_Amount"]

                crm_data_update = {
                    "package_payment": new_membership,
                    "Amount": total_amount,
                    "total_e3": total_e3,
                }
                response = zoho_services.update_crm_fields(
                    record_id=record_id,
                    field_value=crm_data_update,
                    _type=_type
                )
                logger.info(f"Trigger subform changed -> updated CRM {_type}.{record_id}: {crm_data_update}. Headers: {response.headers}. Response: {response.text}")

                crm_fields_second = {
                    "Package": new_membership[:120],
                    "quantity_package": new_membership[:120],
                    "Package_sold": new_membership[:120],
                    "Submit_Order_Information": False
                }
                response = zoho_services.update_crm_fields(
                    record_id=record_id,
                    field_value=crm_fields_second,
                    _type=_type
                )
                return JSONResponse(content={"msg": "Success"})

    except Exception as ex:
        logger.error(f"/subform_on_modify:: Server Error cause {ex}")
        return JSONResponse(content=crm_data, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
