import logging
from typing import List, Dict, Union
import requests
from src.models.elsa_zoho import zoho_helpers, zoho_services
from src.pos import POS
from .list_users import users
from src.utils.enviroment import WEBSITE_BASE_URL
import json

logger = logging.getLogger(__name__)

def __parse_items(items: dict, country: str):
    _package = __parse_package(items)
    assert isinstance(_package, (dict, str)), "package cannot be None type"
    total_e3 = sum(_package.values()) if isinstance(_package, Dict) else 1
    package = zoho_helpers.join_package(_package)

    package_name = zoho_helpers.convert_packagename_from_package(package, country)

    return total_e3, package, package_name


def __parse_package(itemlist: List[Dict]) -> Union[Dict, str]:
    package = {}
    for i in itemlist:
        variation_info = i["variation_info"]
        if not variation_info["product_display_id"]:
            _package_name = variation_info["name"]
            _package = {__convert_package_from_name(_package_name): i.get("quantity", 1)}
        else:
            _package = {variation_info["product_display_id"]: i["quantity"]}
        package.update(_package)
    return package

def __convert_package_from_name(_package_name: str):
    package = "one_year_credit"
    if _package_name.lower().__contains__("1 tháng"):
        package = "one_month_credit"
    elif _package_name.lower().__contains__("3 tháng"):
        package = "three_months_credit"
    elif _package_name.lower().__contains__("6 tháng"):
        package = "six_months_credit"
    elif _package_name.lower().__contains__("1 năm"):
        package = "one_year_credit"
    elif _package_name.lower().__contains__("2 năm"):
        package = "two_years_credit"
    elif _package_name.lower().__contains__("không giới hạn"):
        package = "lifetime_membership"
    elif _package_name.lower().__contains__("starter"):
        package = "oxford_starter"
    elif _package_name.lower().__contains__("elementary"):
        package = "oxford_elementary"
    elif _package_name.lower().__contains__("pre-intermediate"):
        package = "oxford_pre_intermediate"
    elif _package_name.lower().__contains__("intermediate"):
        package = "oxford_intermediate"
    elif _package_name.lower().__contains__("upper intermediate"):
        package = "oxford_upper_intermediate"
    elif _package_name.lower().__contains__("oxford_advanced"):
        package = "oxford_advanced"
    elif _package_name.lower().__contains__("all books"):
        package = "oxford_all_books"
    elif _package_name.lower().__contains__("test"):
        package = "elsa_momo_test"

    return package


# CHECK FOR MARKET THAILAND
async def __get_vnd_currency_rate(currency):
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
        return global_config.get("THBVND", 1)/100
    elif currency.upper() == "IDR":
        return global_config.get("IDRVND", 1)
    elif currency.upper() == "TWD":
        return global_config.get("TWDVND", 1)
    elif currency.upper() == "HKD":
        return global_config.get("HKDVND", 1)/100
    elif currency.upper() == "JPY":
        return global_config.get("JPYVND", 1)
    elif currency.upper() == "BRL":
        return global_config.get("BRLVND", 1)/100
    elif currency.upper() == "USD":
        return global_config.get("USDVND", 1)/100
    else:
        return 1

def __get_prefix(currency):
    if currency == "THB":
        prefix = "THTEL"
        country = "Thailand"
    elif currency == "IDR":
        prefix = "IDTEL"
        country = "Indonesia"
    elif currency == "TWD":
        prefix = "TWTELTW"
        country = "Taiwan"
    elif currency == "HKD":
        prefix = "HKTELHK"
        country = "Hongkong"
    elif currency == "JPY":
        prefix = "JPTELJP"
        country = "Japan"
    elif currency == "BRL":
        prefix = "BRTELBR"
        country = "Brazil"
    elif currency == "USD":
        prefix = "USTELUS"
        country = "United States"
    else:
        prefix = "VNBOT"
        country = ""
    return prefix, country

def __parse_data_pos_to_object(data_pos: dict):
    currency = data_pos.get("order_currency", "VND")
    utm_term = data_pos.get("p_utm_term")
    discount_code = data_pos.get("activated_promotion_advances")

    promotion_advance_key = None if not discount_code else discount_code[0]
    discount_code_name = None if not promotion_advance_key else discount_code[0].get("promotion_advance_info").get("name")
    prefix, country = __get_prefix(currency=currency.upper())

    return {
        "currency": currency,
        "prefix": utm_term if utm_term else prefix,
        "discount_code": discount_code_name if discount_code_name is not None else ""
    }

def __convert_package_order_to_string(data: dict):
    memberships = []
    str = ""

    for item in data.get('items'):
        memberships.append({
            'name': item.get('variation_info').get('product_display_id'),
            'quantity': item.get('quantity')
        })
    if len(memberships) == 1 and memberships[0].get('quantity') == 1:
        return memberships[0]['name']

    for member in memberships:
        name = member.get('name')
        quantity = member.get('quantity')
        str += f'{quantity} x {name} and '

    return str[:-5]

async def get_address_details(shipping_address):
    province_id = shipping_address.get("province_id", "")
    district_id = shipping_address.get("district_id", "")
    commune_id = shipping_address.get("commune_id", "")

    POS_Client = POS()

    province_name = ""
    district_name = ""
    ward_name = ""
    provinces = await POS_Client.get_province()
    if provinces.get('data'):
        province = {}
        for item in provinces.get('data'):
            if province_id == item.get('id'):
                province = item
                break
        province_name = province.get('name', '')

        district = {}
        if province_id:
            districts = await POS_Client.get_district(province_id)
            for item in districts.get('data'):
                if district_id in item.get('id'):
                    district = item
                    break
            district_name = district.get('name', '')

        ward = {}
        if district_id:
            wards = await POS_Client.get_ward(district_id)
            for item in wards.get('data'):
                if commune_id in item.get('id'):
                    ward = item
                    break
            ward_name = ward.get('name', '')

    return {
        "City_Th_nh_Ph" : province_name,
        "District_Qu_n_Huya_n" : district_name,
        "Ward_Ph_ng_X1" : ward_name,
    }

def __gen_subform_data(itemlist: List[Dict], vnd_rate, discount = 0):
    subform_data = []
    if len(itemlist):
        try:
            num_of_item = len(itemlist)
            discount_per_product = discount/num_of_item
            response = requests.get(f"{WEBSITE_BASE_URL}/api/get-subform-packages",
                            timeout=5,
                            headers={
                                "Content-Type": 'application/json',
                                "User-Agent": 'ELSA Developer'
                            })
            if response.status_code != 200:
                return []
            subform_packages = response.json()
            for i in itemlist:
                variation_info = i["variation_info"]
                if not variation_info["product_display_id"]:
                    _package_name = variation_info["name"]
                    _package = __convert_package_from_name(_package_name)
                else:
                    _package = variation_info["product_display_id"]

                price = vnd_rate * variation_info["retail_price"]
                quantity = i.get("quantity", 1)
                product_discount = vnd_rate * i.get("discount_each_product", 0)
                sub_discount = float(product_discount) + float(discount_per_product) / int(quantity)
                product_price = float(price) - float(sub_discount)
                total = product_price * int(quantity)
                prepare_data = {
                    "Created_By": "ELSA VIETNAM",
                    "Package_Name": subform_packages[_package],
                    "Price": round(product_price, 2),
                    "Quantity": int(quantity),
                    "Total_Amount": round(total, 2),
                }
                subform_data.append(prepare_data)
            return subform_data
        except Exception as e:
            raise e

def get_user_by_email(email: str):
    for user in users:
        if user.get("email") == email:
            return user

def get_psid_from_pos(conversation_id):
    if conversation_id and "_" in conversation_id:
        piece = conversation_id.split("_")
        return piece[len(piece) - 1]

    return ""


def search_lead_by_pos_id(pos_id):
    criteria = f"(POS_ID:equals:{pos_id})"
    """
    TODO: Since now we have 2 stores, the POS ID in the Zoho can be duplicated.
    So we should add one more criteria, example for Shop ID
    """

    response = zoho_services.search_custom_record_handler("Deals", f"({criteria})")
    if response:
        return json.loads(response)
    return None

