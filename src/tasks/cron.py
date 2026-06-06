import json
import logging
# from src.models.rds.db_config import SessionMySQL
from urllib import parse
from src.models.rds import rds_db
from src.models.postgres import affiliate as b2c_table
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from fastapi import status
from src.models.elsa_zoho import zoho_services

logging.basicConfig()
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

def insert_accounts():
    def search_to_json(str):
        try:
            return dict(parse.parse_qsl(parse.urlsplit(str).query))
        except:
            return {}
    
    return None
    try:
        mysql_session = SessionMySQL()
        results = mysql_session.execute('SELECT * FROM wp_affiliate_accounts_dropped WHERE is_inserted=0')
        results_as_dict = results.mappings().all()

        logger.info("Running cron....")
        if results_as_dict:
            for account in results_as_dict:
                affiliate_id = account.get("affiliate_id")
                email = account.get("email")
                assert email is not None, "Email must not be None"
                current_step = account.get("current_step", 0)
                country = account.get("country", "vn")
                account_table = b2c_table.VNAffiliateAccountTable if country == "vn" else b2c_table.THAffiliateAccountTable
                search = account.get("search", "")
                search_dict = search_to_json(search)
                utm_source = account.get("utm_source") or search_dict.get("utm_source") or ""
                channel = "Facebook" if utm_source.strip() == "Facebook_" else ("Organic" if utm_source == "" else "")
                sub_channel = "Facebook_FA3" if utm_source.strip() == "Facebook_" else ""

                TRACKING_DATA = {
                    "lead_source": "INDIVIDUAL_AFF",
                    "utm_source": utm_source,
                    "utm_content": account.get("utm_content") or search_dict.get("utm_content") or "",
                    "utm_medium": account.get("utm_medium") or search_dict.get("utm_medium") or "",
                    "utm_term": "INDIVIDUAL_AFF",
                    "utm_campaign": account.get("utm_campaign") or search_dict.get("utm_campaign") or "",
                    "placement": search_dict.get("placement", ""),
                    "channel": channel,
                    "sub_channel": sub_channel,
                }
                prepare_data = {
                    "affiliate_id": int(affiliate_id),
                    "full_name": account.get("full_name"),
                    "phone": account.get("phone"),
                    "email": account.get("email"),
                    "account": account.get("account"),
                    "you_know_elsa": account.get("you_know_elsa"),
                    "you_used_elsa": account.get("you_used_elsa"),
                    "job_title": account.get("job_title"),
                    "affiliate_team_id": account.get("affiliate_team_id"),
                    "country": country,
                    **TRACKING_DATA,
                }

                if current_step > 1: # inserted CRM but incompleted insert to db
                    prepare_data["crm_account_id"] = account.get("crm_id")
                    account_table.create_or_update_affiliate(
                        db_session=rds_db.session, db_obj=prepare_data
                    )
                    print("Inserted db")
                else:
                    crm_data = {
                        "data": [
                            {
                                "Account_Name": account.get("full_name"),
                                "Account": account.get("account"),
                                "Email": email,
                                "Phone": account.get("phone"),
                                "Account_Type": "Affiliate",
                                "You_Know_ELSA": account.get("you_know_elsa"),
                                "You_Used_ELSA": account.get("you_used_elsa"),
                                "Contract_Type": account.get("contract_type"),
                                "affiliate_id": str(affiliate_id),
                                "Job_title": account.get("job_title"),
                                "affiliate_team_id": account.get("affiliate_team_id"),
                                "country": country,
                                "Shipping_Street": account.get("shipping_street"),
                                **TRACKING_DATA
                            }
                        ]
                    }

                    try:
                        response = zoho_services.create_custom_record_handler(module="Accounts",  crm_insert_data=crm_data)
                        response_json = json.loads(response.text)

                        crm_id = response_json["data"][0]["details"]["id"]
                        if not crm_id:
                            mysql_session.execute(f'UPDATE wp_affiliate_accounts_dropped SET current_step="1" WHERE affiliate_id="{affiliate_id}"')
                            mysql_session.commit()
                            return

                        prepare_data["crm_account_id"] = crm_id

                        account_table.create_or_update_affiliate(
                            db_session=rds_db.session, db_obj=prepare_data
                        )
                        mysql_query = f'UPDATE wp_affiliate_accounts_dropped SET is_inserted="1", current_step="2" WHERE affiliate_id="{affiliate_id}"'
                        mysql_session.execute(mysql_query)
                        mysql_session.commit()
                        mysql_session.close()
                        print(f"vn_affiliate_program_crm_resp:: << insert crm_account_id {crm_id} into table..")
                    except Exception as e:
                        raise e

    except Exception as e:
        raise e

