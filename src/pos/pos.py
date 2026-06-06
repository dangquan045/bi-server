from dataclasses import asdict
import logging

import requests

from .settings import POS_API_HOST, POS_API_KEY, POS_API_KEY_NEW, SHOP_ID, SHOP_ID_NEW

logger = logging.getLogger(__name__)

class POS:
    PROVINCE_API_PATH = "/geo/provinces"
    DISTRICT_API_PATH = "/geo/districts?province_id="
    WARD_API_PATH = "/geo/communes?district_id="

    def __init__(self, request_host: str = None, shop_id: str = None):
        self.request_host = request_host if request_host else POS_API_HOST
        self.shop_id = shop_id if (shop_id and shop_id != "") else SHOP_ID
        self.api_key = POS_API_KEY_NEW if self.shop_id == SHOP_ID_NEW else POS_API_KEY
        self.order_api_path = "/shops/" + self.shop_id + "/orders/"

        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": 'application/json',
        })

    async def send_request(self, method: str, url_path: str, payload: dict=None, headers: dict=None):
        request_url = self.request_host + url_path
        response = self.session.request(method, url=request_url, json=payload, headers=headers)
        return response
    
    async def get_province(self):
        response = await self.send_request(method = "GET", url_path = self.PROVINCE_API_PATH)

        return response.json()
    
    async def get_district(self, province_id: str):
        if not province_id:
            return None

        param_request = self.DISTRICT_API_PATH + province_id
        response = await self.send_request(method = "GET", url_path = param_request)

        return response.json()
    
    async def get_ward(self, district_id: str):
        if not district_id:
            return None

        param_request = self.WARD_API_PATH + district_id
        response = await self.send_request(method = "GET", url_path = param_request)

        return response.json()
    
    async def update_order(self, order_id: str, payload: dict=None):
        if not order_id:
            return None

        param_request = self.order_api_path + order_id + "?api_key=" + self.api_key
        response = await self.send_request(method = "PUT", url_path = param_request, payload = payload)

        return response.json()
