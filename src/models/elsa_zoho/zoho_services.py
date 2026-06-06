import json
import pendulum
import time
import random

import logging
from src.models.elsa_zoho.auth.token_handler import TokenHandler
from src.models.elsa_zoho.crm.v6.client import CRMClient
# from src.models.elsa_zoho.zoho_helpers import create_gspread_client
from src.models.elsa_zoho import zoho_helpers

SUPER_ADMIN_EMAIL = 'crm.admin@elsanow.io'
SUPER_ADMIN_ID = '3360854000000161021'
UQ = ['C_3.3', 'E_1.3', 'E_2.3']
QL = ['E_1.1', 'E_1.2', 'E_2.1', 'E_2.2']
DEAL_QL = ['E_3.2', 'E_4.2', 'E_5.2']
WHITE_LIST_EMAIL = ['abc@gmail.com', 'crm.admin@elsanow.io', 'noinfo@elsanow.io', 'noinfor@elsanow.io',
                    'pm@elsanow.io', 'noinfo@gmail.com', 'noinfor@gmail.com']
TODAY = pendulum.today(tz='Asia/Ho_Chi_Minh')

"""
['current_lead', '#1_duped_lead', '#2_duped_lead', '#n_duped_lead']

- 0: Current lead
- 1: Exists lead
"""


def token_handler(refresh=False):
    if not refresh:
        return TokenHandler().token_controller()
    else:
        return TokenHandler().refresh_access_token()


def crm_client_handler(refresh=False):
    crm_token = token_handler(refresh=refresh)
    crm_client = CRMClient(crm_token=crm_token)
    return crm_client


def crm_custom_module_client_handler(refresh=False, custom_module: str = None):
    crm_token = token_handler(refresh=refresh)
    crm_client = CRMClient(crm_token=crm_token, custom_module=custom_module)
    return crm_client


def create_custom_record_handler(module: str, crm_insert_data):
    try:
        crm_client = crm_custom_module_client_handler(custom_module=module)
        return crm_client.CUSTOM.create_record(data=crm_insert_data)
    except Exception as e:
        logging.error(e)


def create_lead_handler(crm_insert_data: dict):
    token = token_handler()
    crm_client = CRMClient(crm_token=token)
    response = crm_client.LEADS.create_lead(data=crm_insert_data)

    if response.status_code == 201:
        response_json = json.loads(response.text)

        crm_id = response_json["data"][0]["details"]["id"]
        logging.info("Sync lead to ZohoCRM. Data: {} crm_id: {}".format(
            crm_insert_data, crm_id))
        return crm_id

    elif response.status_code == 401 and json.loads(response.text)["code"] == "INVALID_TOKEN":
        logging.error(f"An error occurred while creating new Lead cause {json.loads(response.text)}, trying new one")
        time.sleep(random.random())
        TokenHandler().refresh_access_token()
        return None
    # TODO: else status_code == 401 with another response codes
    else:
        msg = f"An error occurred while creating new Lead, can not refresh token::: {response.text}"
        logging.error(msg)
        raise msg


def crm_update_record(record_id, data, module="LEAD"):
    try:
        if module == "LEAD":
            response = crm_client_handler().LEADS.update_lead_info(record_id=record_id, data=data)
            if response.status_code == 401:
                response = crm_client_handler(refresh=True).LEADS.update_lead_info(record_id=record_id, data=data)
        elif module == "DEAL":
            response = crm_client_handler().DEALS.update_deal_info(record_id=record_id, data=data)
            if response.status_code == 401:
                response = crm_client_handler(refresh=True).DEALS.update_deal_info(record_id=record_id, data=data)
        elif module == "ACCOUNT":
            client = crm_custom_module_client_handler(custom_module="Accounts")
            response = client.CUSTOM.update_record(record_id=record_id, data=data)
        elif module == "PMBlogs":
            client = crm_custom_module_client_handler(custom_module="PMBlogs")
            response = client.CUSTOM.update_record(record_id=record_id, data=data)
        else:
            raise ValueError('UNIMPLEMENTED')
        logging.info(f'Update {module}/record_id {record_id}, {data}: {response.text}')

        return response

    except Exception as e:
        logging.exception(f'Update {module}/record_id {record_id}, {data}: cause {e}')
        return None


def update_crm_fields(record_id, field_value, _type="LEAD"):
    data = {
        "data": [{**field_value}],
        "wf_trigger": "true"
    }

    return crm_update_record(record_id=record_id, data=data, module=_type)


def convert_phone_number(phone: str):
    """
    VIETTEL: 086, 096, 097, 098 | 016 ==> 03 | 032, 033, 034, 035, 036, 037, 038, 039
    VINAPHONE: 088, 091, 094 | 0123 > 083, 0124 > 084, 0125 > 085, 0127 > 081, 0129 > 082
    MOBIPHONE: 089, 090, 093 | 0120 > 070, 0121 > 079, 0122 > 077, 0126 > 076, 0128 > 078
    VIETNAMMOBILE: 092, 056, 058
    GMOBILE: 099, 059
    """
    phone = phone.replace(".", "") if phone.__contains__(".") else phone
    phone = phone.replace(" ", "")
    phone = phone.replace("-", "")
    phone = phone.replace("(", "")
    phone = phone.replace(")", "")
    if len(phone) == 10:
        P = phone
        return P
    elif len(phone) == 9:
        P = '0' + phone
        return P
    else:
        if phone.startswith('84'):
            if phone[2:3] == '0':
                P = phone[2:]
                return P
            else:
                P = '0' + phone[2:]
                return P
        elif phone.startswith('084'):
            P = '0' + phone[3:]
            return P
        elif phone.startswith('+84'):
            if phone[3:4] == '0':
                P = phone[3:]
                return P
            else:
                P = '0' + phone[3:]
                return P
        elif phone.startswith('(+84)'):
            P = '0' + phone[5:]
            return P


def junk_lead_handler(lead_id, phone_number):
    phone_number = convert_phone_number(phone_number)
    if len(phone_number) != 10:
        logging.info(f"junk_lead_handler:: {lead_id} <== set CRM Reason: C3_Junk.")
        update_crm_reason_v2(lead_id, 'C3_Junk')
        return True
    else:
        return False


def update_crm_reason_v2(lead_id, reason):
    return update_crm_fields(record_id=lead_id,
                             field_value={
                                 'CRM_Reason_V2': reason
                             },
                             _type='LEAD')


# def insert_duplicated_record_to_spreadsheet(current_lead_id, email, lead_name, phone, created_time, lead_owner):
#     lead_link = f'https://crm.zoho.com/crm/org670830725/tab/Leads/{current_lead_id}'
#     client = create_gspread_client().open_by_key('1ceRxwgvXpNln_SyWuJvlvTFd811ECgdquH_cT7TU2cY')
#     update_time = pendulum.now(tz='Asia/Ho_Chi_Minh').to_date_string()
#     ws = client.worksheet('api_duplicated_list')
#     row = [update_time, email, lead_name, phone, created_time, lead_owner, lead_link]
#     ws.append_row(values=row)


def search_lead_by_phone(current_lead_id, current_lead_name, current_created_time, phone, email) -> bool:
    crm_client = crm_client_handler()
    try:
        P_response = crm_client.LEADS.search_lead(phone=phone)
        P_response_json: dict = {}
        
        if junk_lead_handler(lead_id=current_lead_id, phone_number=phone):
            return False, None

        elif P_response.status_code == 204:
            # Can not find the record
            attempts_retry = 3  # Increase attempts = 3, total 9s
            import time
            while attempts_retry > 0:
                time.sleep(3)
                _P_response = crm_client.LEADS.search_lead(phone=phone)
                if _P_response.status_code == 204:
                    attempts_retry += -1

                elif _P_response.status_code == 200:
                    P_response_json = json.loads(_P_response.text)
                    logging.info(f"search_lead_by_phone:: Handle lead {current_lead_id} | "
                                f"GET 200 after {3 - attempts_retry} retries")
                    break
                else:
                    logging.info(f"search_lead_by_phone:: Handle lead {current_lead_id} GET 204 after tried 3 times. "
                                f"There is no content available for the request.")
                    return False, None

        elif P_response.status_code == 200:
            P_response_json = json.loads(P_response.text)

        elif P_response.status_code == 401:
            logging.info(f"search_lead_by_phone:: Handle lead {current_lead_id} GET 401. Hence refreshing...")
            crm_client = crm_client_handler(refresh=True)
            P_response = crm_client.LEADS.search_lead(phone=phone)
            P_response_json = json.loads(P_response.text)

        P_info = P_response_json.get('info', None)

        if not P_info:
            P_count = 0
        else:
            P_count = P_info.get('count', 0)

        if P_count <= 1:
            # Case No.1: Unique lead
            logging.info(f"search_lead_by_phone:: Handle lead {current_lead_id} GET 200. Case No.1: Unique lead")
            return False, None
        else:
            logging.info(f"search_lead_by_phone:: Handle lead {current_lead_id} GET 200. Case No.2: Duplicated lead")
            # Case No.2: Duplicated lead
            P_data = P_response_json['data']
            Sub_Level_V2 = P_data[1]['Sub_Level_V2']
            logging.info(f"P_data >> {P_data}")
            logging.info(f"Sub_Level_V2 >> {Sub_Level_V2}")
            
            if P_data[0]['$converted']:
                logging.info(f"search_lead_by_phone:: Handle lead {current_lead_id} was converted.")
                return True, None

            elif Sub_Level_V2 in UQ:
                # Case unqualified lead
                logging.info(f"search_lead_by_phone:: Handle lead {current_lead_id} GET 200. Case: Unqualified lead")
                return True, None

            else:
                list_owner_email: list = []
                owner_ids: list = []
                owner_name: list = []
                for i in P_data:
                    # Get owner infos from P
                    list_owner_email.append(i['Owner']['email'])
                    owner_ids.append(i['Owner']['id'])
                    owner_name.append(i['Owner']['name'])

                logging.info("Owner >>", str(crm_client.USERS.get_user_status(owner_ids[0])).lower())
                
                if str(owner_ids[0]) != SUPER_ADMIN_ID:
                    # Case a lead was assigned to saleman.
                    logging.info(
                        f"search_lead_by_phone:: Handle lead {current_lead_id} GET 200. A lead was assigned to saleman.")
                    return True, None

                # Case qualified lead/converted but found more than 2 leads/deals
                P_created_time = pendulum.parse(P_data[1]['Created_Time'], tz='Asia/Ho_Chi_Minh')

                if TODAY.diff(P_created_time).in_days() > 30:
                    # In case > T30
                    logging.info(
                        f"search_lead_by_phone:: Handle lead {current_lead_id} GET 200. Case greater than 30 days")
                    return False, None
                else:
                    try:
                        if str(crm_client.USERS.get_user_status(owner_ids[0])).lower() == 'active':
                            # Return lead to the last owner
                            update_crm_fields(record_id=current_lead_id,
                                              field_value={
                                                  'Owner': {
                                                      'id': owner_ids[1],
                                                  },
                                                  'CRM_Reason_V2': 'C3_Duplicated',
                                              },
                                              _type='LEAD')

                            # insert_duplicated_record_to_spreadsheet(current_lead_id=current_lead_id, email=email,
                            #                                         lead_name=current_lead_name, phone=phone,
                            #                                         created_time=current_created_time,
                            #                                         lead_owner=owner_name[1])
                            logging.info(
                                f"search_lead_by_phone:: Handle lead {current_lead_id} GET 200. Updated CRM Reason")
                            return True, list_owner_email[1]
                        else:
                            logging.info(
                                f"search_lead_by_phone:: Handle lead {current_lead_id} >> {owner_ids[0]} was deactivated.")
                            return False, None
                    except Exception as e:
                        logging.error(
                            f"search_lead_by_phone:: Handle lead {current_lead_id} << Get an error when check User status, cause {e}.")
                        return False, None

    except Exception as ex:
        raise ex


def search_lead_by_email(current_lead_id, current_lead_name, current_created_time, phone: str, email: str) -> bool:
    if email.__contains__('test') or email.__contains__('dev') or email.__contains__(
            'elsanow.io') or email in WHITE_LIST_EMAIL:
        return True, None

    else:
        try:
            crm_client = crm_client_handler()
            E_response = crm_client.LEADS.search_lead(email=email)
            E_response_json: dict = {}

            if E_response.status_code == 204:
                # Can not find the record
                attempts_retry = 2
                import time
                while attempts_retry > 0:
                    time.sleep(3)
                    _E_response = crm_client.LEADS.search_lead(email=email)
                    if _E_response.status_code == 204:
                        attempts_retry += -1

                    elif _E_response.status_code == 200:
                        E_response_json = json.loads(_E_response.text)
                        logging.info(f"search_lead_by_email:: Handle lead {current_lead_id} | "
                                    f"GET 200 after {3 - attempts_retry} retries")
                        break
                    else:
                        logging.info(
                            f"search_lead_by_email:: Handle lead {current_lead_id} GET 204 after tried 3 times. "
                            f"There is no content available for the request.")
                        return True, None

            elif E_response.status_code == 200:
                E_response_json = json.loads(E_response.text)

            elif E_response.status_code == 401:
                logging.info(f"search_lead_by_email:: Handle lead {current_lead_id} GET 401. Hence refreshing...")
                crm_client = crm_client_handler(refresh=True)
                E_response = crm_client.LEADS.search_lead(email=email)
                E_response_json = json.loads(E_response.text)

            E_info = E_response_json.get('info', None)

            if not E_info:
                E_count = 0
            else:
                E_count = E_info.get('count', 0)

            if E_count <= 1:
                # Case No.1: Unique lead
                logging.info(f"search_lead_by_email:: Handle lead {current_lead_id} GET 200. Case: Unique lead")
                return False, None
            else:
                # Case No.2: Duplicated lead
                P_data = E_response_json['data']
                Sub_Level_V2 = P_data[1]['Sub_Level_V2']
                if Sub_Level_V2 in UQ:
                    # Case unqualified lead
                    logging.info(f"search_lead_by_email:: Handle lead {current_lead_id} GET 200. Case: Unqualified lead")
                    return True, None
                else:
                    list_owner_email: list = []
                    owner_ids: list = []
                    owner_name: list = []
                    for i in P_data:
                        # Get owner infos from P
                        list_owner_email.append(i['Owner']['email'])
                        owner_ids.append(i['Owner']['id'])
                        owner_name.append(i['Owner']['name'])

                    # Case qualified lead/converted but found more than 2 leads/deals
                    P_created_time = pendulum.parse(P_data[1]['Created_Time'], tz='Asia/Ho_Chi_Minh')

                    if TODAY.diff(P_created_time).in_days() > 30:
                        # In case > T30
                        logging.info(
                            f"search_lead_by_email:: Handle lead {current_lead_id} GET 200. Case greater than 30 days")
                        return False, None
                    else:
                        try:
                            if str(crm_client.USERS.get_user_status(owner_ids[0])).lower() == 'active':
                                # Return lead to the last owner
                                update_crm_fields(record_id=current_lead_id,
                                                  field_value={
                                                      'Owner': {
                                                          'id': owner_ids[1],
                                                      },
                                                      'CRM_Reason_V2': 'C3_Duplicated',
                                                  },
                                                  _type='LEAD')

                                insert_duplicated_record_to_spreadsheet(current_lead_id=current_lead_id, email=email,
                                                                        lead_name=current_lead_name, phone=phone,
                                                                        created_time=current_created_time,
                                                                        lead_owner=owner_name[1])

                                logging.info(
                                    f"search_lead_by_email:: Handle lead {current_lead_id} GET 200. Updated CRM Reason")
                                return True, list_owner_email[1]
                            else:
                                logging.info(
                                    f"search_lead_by_email:: Handle lead {current_lead_id} >> {owner_ids[0]} was deactivated.")
                                return False, None
                        except Exception as e:
                            logging.error(
                                f"search_lead_by_email:: Handle lead {current_lead_id} << Get an error when check User status, cause {e}.")
                            return False, None

        except Exception as ex:
            raise ex


def update_crm_field(record_id, field, value, _type="LEAD"):
    data = {"data": [{field: value}],
            "wf_trigger": "true"}

    return crm_update_record(record_id=record_id, data=data, module=_type)


def search_failed_deal(deal_id, phone):
    # TODO: Set logging here

    try:
        crm_client = crm_client_handler()
        fields = ['Deal_Name', 'Phone_number', 'Email', 'Package_sold', 'Stage', 'Payment_method', 'Owner']
        response = crm_client.DEALS.search_deal(phone=phone, fields=fields)
        if response.status_code == 200:
            response_json = json.loads(response.text)
            if response_json['info']['count'] > 1:
                closed_lost_count = 0
                deal_name = ''
                deal_owner_email = ''
                for i in response_json['data']:
                    if i['Stage'] in ['Duplicated', 'Closed Lost']:
                        closed_lost_count += 1

                    if i['id'] == deal_id:
                        deal_name = i['Deal_Name']
                        deal_name = deal_name + ' [BLACKLIST]'
                        deal_owner_email = i['Owner']['email']

                if closed_lost_count >= 2:
                    update_crm_field(record_id=deal_id, field='Deal_Name', value=deal_name, _type="DEAL")
                    # Save records to spreadsheet
                    deal_phone = response_json['data'][0]['Phone_number']
                    deal_email = response_json['data'][0]['Email']
                    package_sold = response_json['data'][0]['Package_sold']
                    deal_owner_name = response_json['data'][0]['Owner']['name']
                    zoho_helpers.write_blacklist_deal_to_spreadsheet(deal_id, deal_name, deal_phone, deal_email,
                                                                     package_sold,
                                                                     deal_owner_name, closed_lost_count)

                    return deal_owner_email
        else:
            logging.warning(f"search_failed_deal::: Get an error when search Deal, record {deal_id}, "
                           f"response {response.text}")

    except Exception as ex:
        logging.error(ex)
        raise ex


def get_deal_by_deal_id(deal_id, fields=()):
    try:
        crm_client = crm_client_handler()
        response = crm_client.DEALS.get_deal_by_deal_id(record_id=deal_id, fields=fields)

        if response.status_code == 401:
            crm_client = crm_client_handler(refresh=True)
            response = crm_client.DEALS.get_deal_by_deal_id(record_id=deal_id, fields=fields)
            return response.text

        elif response.status_code == 200:
            return response.text

        else:
            raise ValueError(f"Get an error when search Deal, record {deal_id}")

    except Exception as ex:
        logging.error(ex)
        raise ex


def clone_deal_from_deal(in_deal_id):
    try:
        crm_client = crm_client_handler()

        fields = (
            "Deal_Name", "Phone_number", "Email", "Package", "Package_sold", "Amount", "Payment_method", "Promotions",
            "Owner", "Discount_Code", "Discount_Code_Selling_Price", "Lead_Source", "UTM_Source", "Source_List",
            "UTM_Medium", "UTM_Campaign", "UTM_Content", "UTM_Term", "campaign_id", "adset_id", "ads_id",
            "GCLID_Field", "FBCLID_Field", "crm_lead_id", "Pick_up_address_N_i_l_y_h_ng", "Ward_Ph_ng_X1",
            "District_Qu_n_Huya_n", "City_Th_nh_Ph", "messenger_user_id", "G_Keyword", "G_Matchtype", "fbp",
            "browser_id", "user_agent", "user_ip", "Contact_Name")
        response = get_deal_by_deal_id(deal_id=in_deal_id)
        json_response = json.loads(response)['data'][0]

        out_data = {}
        for i in fields:
            if i == 'Owner':
                out_data['Owner'] = json_response[i]['id']
            else:
                out_data[i] = json_response[i]

        deal_data = {"data": [{**out_data}]}

        # Create a new deal
        deal_response = crm_client.DEALS.create_deal(data=deal_data)
        if deal_response.status_code == 401:
            deal_response = crm_client_handler(True).DEALS.create_deal(data=deal_data)

        deal_id = json.loads(deal_response.text)['data'][0]['details']['id']
        logging.info(f"clone_deal_from_deal::: {in_deal_id} ==>> {deal_id}")

        return deal_id

    except Exception as ex:
        raise ex


def get_lead_by_lead_id(lead_id):
    """
    Returns the informations for single deal by lead id.
    If the lead has been converted, will look on the Converted Leads Module
    """
    try:
        crm_client = crm_client_handler()
        response = crm_client.LEADS.get_lead_by_lead_id(record_id=lead_id)

        if response.status_code == 401:
            crm_client = crm_client_handler(refresh=True)
            response = crm_client.LEADS.search_lead(criteria=f'crm_lead_id:equals:{lead_id}')
            return response.text

        elif response.status_code == 200:
            return response.text

        elif response.status_code == 204:
            logging.warning(f"Record {lead_id} was converted/deleted, try to look on the Converted Lead Module")
            response = crm_client.LEADS.search_lead(criteria=f'crm_lead_id:equals:{lead_id}')
            return response.text

        else:
            raise ValueError(f"Get an error when search lead, record {lead_id}")

    except Exception as ex:
        logging.error(ex)
        raise ex


def get_lead_owner(record_id):
    try:
        response = get_lead_by_lead_id(lead_id=record_id)
        lead_owner_id = json.loads(response)['data'][0]['Owner']['id']
    except Exception:
        lead_owner_id = "3360854000000161021"  # default Owner ELSA PM

    return lead_owner_id


def convert_lead_to_deal(record_id, payment_method, amount, deal_name, lead_owner_id=None):
    if not lead_owner_id:
        lead_owner_id = get_lead_owner(record_id)

    data = {
        "data": [
            {
                "overwrite": True,
                "assign_to": lead_owner_id,
                "notify_lead_owner": True,
                "Deals": {
                    "Payment_method": payment_method,
                    "Deal_Name": deal_name,
                    "Amount": int(amount),
                    "Pipeline": "Standard (Standard)",
                }
            }
        ]
    }

    try:
        deal_id = ''
        crm_client = crm_client_handler()
        crm_update_record(record_id=record_id,
                          data={"data": [{"Submit_Deal": True}]},
                          module="LEAD")
        response = crm_client.LEADS.convert_lead(record_id=record_id, data=data)

        if response.status_code == 401:
            logging.warning("convert_lead_to_deal::: Invalid token, refresh new one...")
            crm_client = crm_client_handler(refresh=True)
            response = crm_client.LEADS.convert_lead(record_id=record_id, data=data)
            deal_id = json.loads(response.text)['data'][0]['Deals']

        elif response.status_code == 200:
            deal_id = json.loads(response.text)['data'][0]['Deals']

        logging.info(f"lead_id {record_id} converted to deal {deal_id}")
        return deal_id

    except Exception as e:
        logging.exception(f'convert_lead_to_deal lead_id {record_id}, deal_name {deal_name} cause {e}')

def convert_lead_to_deal_from_botcake(record_id, payment_method, amount, deal_name):
    data = {
        "data": [
            {
                "overwrite": True,
                "Deals": {
                    "Payment_method": payment_method,
                    "Deal_Name": deal_name,
                    "Amount": int(amount),
                    "Pipeline": "Standard (Standard)",
                }
            }
        ]
    }

    try:
        deal_id = ''
        crm_client = crm_client_handler()
        crm_update_record(
            record_id=record_id,
            data={"data": [{"Submit_Deal": True}]},
            module="LEAD"
        )
        response = crm_client.LEADS.convert_lead(record_id=record_id, data=data)
        logging.info(f"response:: {response}")

        if response.status_code == 401:
            logging.warning("convert_lead_to_deal::: Invalid token, refresh new one...")
            crm_client = crm_client_handler(refresh=True)
            response = crm_client.LEADS.convert_lead(record_id=record_id, data=data)
            deal_id = json.loads(response.text)['data'][0]['Deals']
            logging.info(f"Status=401::deal_id: {deal_id}")

        elif response.status_code == 200:
            deal_id = json.loads(response.text)['data'][0]['Deals']
            logging.info(f"Status=200::deal_id: {deal_id}")

        logging.info(f"lead_id {record_id} converted to deal {deal_id}")
        return deal_id

    except Exception as e:
        logging.exception(f'convert_lead_to_deal lead_id {record_id}, deal_name {deal_name} cause {e}')


def search_custom_record_handler(module: str, criteria):
    crm_client = crm_custom_module_client_handler(custom_module=module)
    response = crm_client.CUSTOM.search_custom_record(criteria=criteria)
    if response.status_code == 200:
        return response.text
    else:
        return None


def convert_lead_cod_into_deal(lead_id, lead_name, phone_number, email, amount, package):
    # TODO: 1. Convert lead into deal
    deal_id = convert_lead_to_deal(record_id=lead_id, payment_method='COD', amount=amount, deal_name=lead_name, phone=phone_number, email=email, lead_owner_id=SUPER_ADMIN_ID)
    # now = pendulum.now(tz='Asia/Ho_Chi_Minh').to_date_string()
    if deal_id:
        return deal_id