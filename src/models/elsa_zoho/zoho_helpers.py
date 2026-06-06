import os
import re
import logging
# import gspread
# import pendulum
from typing import Union, Dict

# from oauth2client.service_account import ServiceAccountCredentials

from src.utils.enviroment import SERVER_STAGE
from src.elsa_ads.facebook.ads_info import FacebookAdsInfo
from .zoho_constants import (
    PACAKGES,
    AMOUNT_PACKAGES,
    QUANTITY_PACKAGES,
    QUANTITY_PACKAGES_LIST,
    QUANTITY_PACKAGES_NAME,
    QUANTITY_PACKAGES_NAME_EN,
    QUANTITY_PACKAGES_NAME_ID,
    QUANTITY_PACKAGES_NAME_TH,
    QUANTITY_PACKAGESOLD_NAME)

server_env = "DEV" if SERVER_STAGE == "DEV" or os.getenv("IS_GITLAB_CI") else "PROD"


def remove_email_vietnamese_accent(s):
    s = s.lower()
    s = re.sub('[áàảãạăắằẳẵặâấầẩẫậ]', 'a', s)
    s = re.sub('[éèẻẽẹêếềểễệ]', 'e', s)
    s = re.sub('[óòỏõọôốồổỗộơớờởỡợ]', 'o', s)
    s = re.sub('[íìỉĩị]', 'i', s)
    s = re.sub('[úùủũụưứừửữự]', 'u', s)
    s = re.sub('[ýỳỷỹỵ]', 'y', s)
    s = re.sub('đ', 'd', s)
    s = s.strip()
    s = s.replace(" ", "")
    return s


def check_phone(phone_number):
    re_phone = re.compile(r'^(?:\+?)?[0-9]\d{2,12}$')
    phone = ''.join([c for c in phone_number if c.isdigit()])
    if re_phone.match(phone) and len(phone) > 9:
        return phone
    else:
        return False


def package_sold_to_membership(package_sold, allow_multiple_package=True) -> str:
    membership = 'lifetime_membership'
    _package_solds = break_quantity_package_sold(package_sold)
    memberships = {}
    for package_sold in _package_solds:
        membership = QUANTITY_PACKAGESOLD_NAME.get(package_sold.lower())

        memberships[membership] = _package_solds[package_sold]
    if allow_multiple_package and sum(memberships.values()) > 1:
        membership = ' and '.join(
            [f'{memberships[name]} x {name}' for name in memberships if memberships[name]])

    return membership


def lead_tracking_mapper(lead_dict_data):
    if not isinstance(lead_dict_data, dict):
        raise ValueError('lead_dict_data must be dict')

    deal_out_put = {
        # TODO: Check deal out put key
        "Phone_number": lead_dict_data.get("Phone"),
        "Email": lead_dict_data.get("Email"),
        "Package": lead_dict_data.get("Package"),
        "Package_sold": lead_dict_data.get("Package_Name"),
        "Promotions": lead_dict_data.get("Promotions"),
        "Discount_Code": lead_dict_data.get("Discount_Code"),
        "Discount_Code_Selling_Price": lead_dict_data.get("Discount_Code_Selling_Price"),
        "Lead_Source": lead_dict_data.get("Lead_Source"),
        "UTM_Source": lead_dict_data.get("UTM_Source"),
        "Source_List": lead_dict_data.get("Source_List"),
        "UTM_Medium_1": lead_dict_data.get("UTM_Medium_1"),
        "UTM_Campaign": lead_dict_data.get("UTM_Campaign"),
        "UTM_Content": lead_dict_data.get("UTM_Content"),
        "UTM_Term": lead_dict_data.get("UTM_Content"),
        "campaign_id": lead_dict_data.get("campaign_id"),
        "adset_id": lead_dict_data.get("adset_id"),
        "ads_id": lead_dict_data.get("ads_id"),
        "GCLID_Field": lead_dict_data.get("GCLID_Field"),
        "FBCLID_Field": lead_dict_data.get("FBCLID_Field"),
        "crm_lead_id": lead_dict_data.get("crm_lead_id"),
        "Pick_up_address_N_i_l_y_h_ng": lead_dict_data.get("Street"),
        "Ward_Ph_ng_X1": lead_dict_data.get("Ward"),
        "District_Qu_n_Huya_n": lead_dict_data.get("District"),
        "City_Th_nh_Ph": lead_dict_data.get("City_new"),
        "messenger_user_id": lead_dict_data.get("messenger_user_id"),
        "G_Keyword": lead_dict_data.get("G_Keyword"),
        "G_Matchtype": lead_dict_data.get("G_Matchtype"),
        "fbp": lead_dict_data.get("fbp"),
        "ga": lead_dict_data.get("ga"),
        "gid": lead_dict_data.get("gid"),
        "browser_id": lead_dict_data.get("browser_id"),
        "user_agent": lead_dict_data.get("user_agent"),
        "user_ip": lead_dict_data.get("user_agent"),
    }

    return deal_out_put


def deal_tracking_mapper(deal_dict_data):
    if not isinstance(deal_dict_data, dict):
        raise ValueError('lead_dict_data must be dict')

    lead_out_put = {
        "Phone": deal_dict_data.get("Phone_number"),
        "Email": deal_dict_data.get("Email"),
        "Package_Name": deal_dict_data.get("Package_sold"),

    }


# def create_gspread_client():
#     scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
#     creds = ServiceAccountCredentials.from_json_keyfile_name(
#         os.path.join(settings.MAIN_DIR, 'client_secret.json'), scope)
#     return gspread.authorize(creds)


# def fetch_data_from_spreadsheet(work_sheet_name):
#     client = create_gspread_client().open_by_key(key="1m0e8c2xAjPPAKp_vCp7wiv5h0AplzvnR_qT3P2KMTbg")
#     worksheet = client.worksheet(work_sheet_name)
#     return worksheet.get_all_records()


# def write_blacklist_deal_to_spreadsheet(deal_id, deal_name, deal_phone, deal_email, package_sold,
#                                         deal_owner, closed_lost_count):
#     deal_link = f'https://crm.zoho.com/crm/org670830725/tab/Potentials/{deal_id}'
#     client = create_gspread_client().open_by_key(key="1TAxPFm6GonW1sOxGaO40dVcEfXnn8IpOzkydJFrNzCw")
#     updated_time = pendulum.now(tz='Asia/Ho_Chi_Minh').to_datetime_string()
#     ws = client.worksheet("deal_list")
#     row = [deal_id, deal_name, deal_phone, deal_email, package_sold,
#            deal_owner, deal_link, closed_lost_count, updated_time]
#     ws.append_row(values=row)


def break_quantity_memberships(membership) -> dict:
    _memberships = membership.split(' and ')
    memberships = {}
    for _ in _memberships:
        info = _.split(' x ')
        number, name = info if len(info) > 1 else (1, info[0])
        memberships[name] = int(number)
    return memberships


def break_quantity_package_sold(package_sold) -> dict:
    _memberships = package_sold.split(' + ')
    memberships = {}
    for _ in _memberships:
        info = _.lower().split(' x ')
        number, name = info if len(info) > 1 else (1, info[0])
        memberships[name] = int(number)
    return memberships


def is_quantity_package_changed(crm_data: dict):
    quantity_package_old = get_old_quantity_package(crm_data)

    quantity_package_new, package = parse_quantity_package_from_crm(crm_data)
    if quantity_package_old != quantity_package_new:
        return True, quantity_package_new, package
    else:
        return False, quantity_package_new, package


def get_old_quantity_package(crm_data: dict) -> dict:
    membership = crm_data.get("package")
    if is_quantity(membership):
        membership = break_quantity_memberships(membership)
        if sum(membership.values()) > 1:
            _quantity_dict = {key + "_quantity": membership.get(key, None) for key in PACAKGES}
            # Remove key has value = 0
            dict_filtered = {k: v for k, v in _quantity_dict.items() if v is not None}
            dict_filtered = dict(sorted(dict_filtered.items()))

            return dict_filtered


def parse_quantity_package_from_crm(dict_obj: dict) -> dict:
    quantity_package_new = {k: int(v) for k, v in dict_obj.items() if
                            k in QUANTITY_PACKAGES and v is not None and int(v) > 0}
    quantity_package_new = dict(sorted(quantity_package_new.items()))
    package = {k.replace('_quantity', ''): v for k, v in quantity_package_new.items()}
    return quantity_package_new, package


def parse_quantity_amount_from_crm(dict_obj: dict) -> dict:
    amount = {k: int(v) for k, v in dict_obj.items() if k in AMOUNT_PACKAGES and v is not None and int(v) > 0}
    amount = dict(sorted(amount.items()))
    return amount


def is_quantity(membership) -> bool:
    memberships = break_quantity_memberships(membership)
    quantity = sum(memberships.values())
    return True if quantity > 1 else False


def is_package_sold_quantity(package_sold) -> bool:
    package_sold = break_quantity_package_sold(package_sold)
    quantity = sum(package_sold.values())
    return True if quantity > 1 else False


def parse_quantity_package(membership, amount_dict):
    """
    membership: "2 x one_year_credit and 1 x lifetime_membership"
    amount_dict: {'one_year_credit': 895, 'lifetime_membership': 1499}
    """
    _membership = break_quantity_memberships(membership)

    # This line return {'lifetime_membership_quantity': 1, 'two_years_credit_quantity': 0, }
    _quantity_dict = {k + "_quantity": _membership.get(k, 0) for k in QUANTITY_PACKAGES}

    # This line return {'one_year_credit': 1790, 'lifetime_membership': 1499}
    _multiply_amount: dict = {k: _membership[k] * amount_dict[k] for k in _membership}
    # This line return {'lifetime_membership_amount': 1499, 'one_year_credit_amount': 1790}
    multiply_amount: dict = {k + "_amount": _multiply_amount.get(k, 0) for k in QUANTITY_PACKAGES}

    return {**_quantity_dict, **multiply_amount}


def convert_package_name_to_str(package: dict) -> str:
    def _get_package_name_from_sku(sku: str):
        return QUANTITY_PACKAGES_NAME.get(sku).upper()

    result = {}
    for name in package:
        result[name] = _get_package_name_from_sku(name)

    package_name = ' + '.join(
        [f'{package[name]} x {result[name]}' for name in package if package[name]]
    )

    return package_name


def convert_package_to_str(memberships: dict) -> str:
    def _get_package_from_sku(sku: str):
        return QUANTITY_PACKAGES_LIST.get(sku)

    result = {}
    for name in memberships:
        result[name] = _get_package_from_sku(name)

    return ' and '.join(
        [f'{memberships[name]} x {result[name]}' for name in memberships if memberships[name]]
    )

def convert_package_to_str_new(memberships: dict) -> str:
    if len(memberships) == 1:
        package_name, quantity = next(iter(memberships.items()))
        return f"{package_name}"
    else:
        membership_strings = []
        for package_name, quantity in memberships.items():
            membership_strings.append(f"{quantity} x {package_name}")
        return " and ".join(membership_strings)

def get_package_from_package_sold(package_sold: str) -> Union[str, Dict]:
    if is_package_sold_quantity(package_sold):
        _package_solds = dict(sorted(break_quantity_package_sold(package_sold).items()))
        memberships = {}
        for package_sold in _package_solds:
            membership = QUANTITY_PACKAGESOLD_NAME.get(package_sold.lower())

            memberships[membership] = _package_solds[package_sold]
        if sum(memberships.values()) > 1:
            membership = ' and '.join(
                [f'{memberships[name]} x {name}' for name in memberships if memberships[name]])

        return membership

    elif package_sold[:4] == "1 x ":
        _ = package_sold.lower()
        return QUANTITY_PACKAGESOLD_NAME.get(package_sold.lower()[4:])
    else:
        return QUANTITY_PACKAGESOLD_NAME.get(package_sold.lower())


def get_list_package_name_by_country(country: str = "") -> dict:
    if country == "Thailand":
        return QUANTITY_PACKAGES_NAME_TH
    elif country == "Indonesia":
        return QUANTITY_PACKAGES_NAME_ID
    elif country == "Taiwan":
        return QUANTITY_PACKAGES_NAME_EN
    else:
        return QUANTITY_PACKAGES_NAME


def convert_packagename_from_package(package: Union[str, Dict], country: str) -> str:
    quantity_package_name = get_list_package_name_by_country(country)
    if is_quantity(package):
        packagename = convert_package_name_to_str(
            break_quantity_memberships(package)
        )
        return packagename
    elif package[:4] == "1 x ":
        _ = package.lower()
        packagename = quantity_package_name.get(package.lower()[4:])
        return packagename
    else:
        packagename = quantity_package_name.get(package.lower())
        return packagename


def join_package(memberships: Union[Dict, str]) -> str:
    return memberships if not isinstance(memberships,
                                         Dict) else " and ".join(
        [f"{memberships[name]} x {name}" for name in memberships if memberships[name]])


def get_fb_ad_info(ad_id):
    # try:
    ad_info: tuple = FacebookAdsInfo().get_ad_info_from_ad_id(ad_id)
    if ad_info:
        account_id = list(list(ad_info)[0].keys())[0]
        account_name = list(list(ad_info)[0].values())[0]
        campaign_id = list(list(ad_info)[1].keys())[0]
        campaign_name = list(list(ad_info)[1].values())[0]
        adset_id = list(list(ad_info)[2].keys())[0]
        adset_name = list(list(ad_info)[2].values())[0]
        ads_id = list(list(ad_info)[3].keys())[0]
        ads_name = list(list(ad_info)[3].values())[0]

        return campaign_id, campaign_name, adset_id, adset_name, ads_id, ads_name
    else:
        return None, None, None, None, None, None
