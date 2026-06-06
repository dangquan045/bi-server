import logging
import json
import requests

from .settings import BOTCAKE_API_URL, BOTCAKE_API_TOKEN

logger = logging.getLogger(__name__)

class BOTCAKE:
    def __init__(self, request_host: str = None, api_token: str = None):
        self.request_host = request_host if request_host else BOTCAKE_API_URL
        self.api_token = api_token if api_token else BOTCAKE_API_TOKEN

        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": 'application/json',
            "access-token": self.api_token
        })

    async def send_request(self, method: str, url_path: str, payload: dict=None, headers: dict=None):
        request_url = self.request_host + url_path
        response = self.session.request(method, url=request_url, data=payload, headers=headers)
        return response

    async def send_flow_customer(self, crm_data: dict={}, page_id: str=''):
        try:
            response = await self.send_request(
                method="POST",
                url_path=f"/pages/{page_id}/flows/send_flow",
                payload=json.dumps(crm_data),
                headers=self.session.headers
            )
            if response.status_code != 200:
                logger.info(f'text: {response.text}, status_code {response.status_code}')
                return
            return response.json()
        except Exception as e:
            raise e
