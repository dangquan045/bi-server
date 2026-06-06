import logging
import json
from biserver.elsa_zoho.zoho_services import create_lead_handler, crm_update_record
from biserver.db import rds_db
from biserver.db.models import b2c
from biserver.core.limiter import FastAPILimiter
logger = logging.getLogger(__name__)

SOURCE = "Tiktok_LF"

class Handler:
  @staticmethod
  async def event(data):
    try:
      redis = FastAPILimiter.redis
      timestamp = data.time
      entries = data.entry
      for entry in entries:
        lead_name = None
        phone_number = None
        email = None
        for item in entry.changes:
          if item.field == 'name':
            lead_name = item.value
          if item.field == "phone_number":
            phone_number = item.value
          if item.field == "email":
            email = item.value

        key = "tiktok-leads:" + entry.id
        existed_leads = await redis.get(key)
        crm_data = {
          "data": [{
            "lead_name": lead_name,
            "Last_Name": lead_name,
            "Phone": phone_number,
            "Email": email,
            "campaign_id": str(entry.campaign_id),
            "adset_id": str(entry.adgroup_id),
            "ads_id": str(entry.ad_id),
            "Lead_Source": "LEAD_FORM_TIKTOK",
            "UTM_Source": SOURCE,
            "UTM_Medium_1": entry.campaign_name,
            "UTM_Campaign": entry.adgroup_name,
            "UTM_Content": entry.ad_name,
          }]
        }

        is_new = True
        if existed_leads:
          existed_leads = json.loads(existed_leads)
          zoho_id = existed_leads.get('zoho_id')
          current_timestamp = existed_leads.get('timestamp')
          if zoho_id:
            if current_timestamp and current_timestamp >= timestamp:
              return
            is_new = False

        if is_new:
          zoho_id = create_lead_handler(crm_data)
        else:
          crm_update_record(
            record_id=zoho_id,
            data=crm_data,
            module="LEAD",
          )
        tracking_informations = {
          "lead_id": entry.id,
          "utm_source": SOURCE,
          "utm_medium": entry.campaign_name,
          "utm_campaign": entry.adgroup_name,
          "utm_content": entry.ad_name,
          "campaign_id": entry.campaign_id,
          "adset_id": entry.adgroup_id,
          "ads_id": entry.ad_id,
          "zoho_id": zoho_id,
          "timestamp": timestamp,
        }

        await redis.set(key, json.dumps(tracking_informations))
        logger.info(f'[Tiktok handler] Success {tracking_informations}')
    except Exception as ex:
      logger.error(f"[Tiktok handler] Failed {ex}")
    return