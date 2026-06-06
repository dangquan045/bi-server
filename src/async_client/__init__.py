import json
import time
import logging
from socket import AF_INET
from typing import Dict, Optional
from dataclasses import dataclass, field

from aiohttp import ClientSession, ClientTimeout, TCPConnector


@dataclass
class AsyncClient:
    headers: dict = field(default_factory=dict)
    aiohttp_client: Optional[ClientSession] = field(default=None)
    logger = logging.getLogger(__name__)

    def __post_init__(self):
        if isinstance(self.headers, dict):
            self.headers = {**self._get_default_headers(), **self.headers}
        else:
            self.headers = self._get_default_headers()

    def add_custom_header(self, key: str = None, value: str = None):
        self.headers.update({key: value})

    def clear_custom_headers(self):
        self.headers = self._get_default_headers()

    @staticmethod
    def _get_default_headers() -> Dict[str, any]:
        return {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "bi-server",
        }

    @classmethod
    def get_aiohttp_client(cls) -> ClientSession:
        if cls.aiohttp_client is None:
            timeout = ClientTimeout(total=30)
            connector = TCPConnector(family=AF_INET, limit_per_host=10)
            cls.aiohttp_client = ClientSession(timeout=timeout, connector=connector)

        return cls.aiohttp_client

    @classmethod
    async def close_aiohttp_client(cls) -> None:
        if cls.aiohttp_client:
            await cls.aiohttp_client.close()
            cls.aiohttp_client = None

    async def get(
            self,
            url: str = None,
            params: Dict = None
    ) -> Dict[str, any]:
        return await self._execute_request(
            method="GET",
            url=url,
            params=params,
            headers=self.headers,
        )

    async def post(
            self,
            url: str = None,
            params: Dict = None,
            body: str = None
    ) -> Dict[str, any]:
        return await self._execute_request(
            method="POST",
            url=url,
            params=params,
            body=body,
            headers=self.headers,
        )

    async def put(
            self,
            url: str = None,
            params: Dict = None,
            body: str = None
    ) -> Dict[str, any]:
        return await self._execute_request(
            method="PUT",
            url=url,
            params=params,
            body=body,
            headers=self.headers,
        )

    async def patch(
            self,
            url: str = None,
            params: Dict = None,
            body: str = None
    ) -> Dict[str, any]:
        return await self._execute_request(
            method="PATCH",
            url=url,
            params=params,
            body=body,
            headers=self.headers,
        )

    async def delete(
            self,
            url: str = None,
            params: Dict = None
    ) -> Dict[str, any]:
        return await self._execute_request(
            method="DELETE",
            url=url,
            params=params,
            headers=self.headers,
        )

    @classmethod
    async def _execute_request(
            cls,
            method: str = None,
            url: str = None,
            headers: Dict = None,
            params: Dict = None,
            body: str = None,
    ) -> Dict[str, any]:
        client = cls.get_aiohttp_client()
        response = {"status_code": None, "body": None, "error": None}
        start_time = time.perf_counter()
        try:
            async with client.request(
                    method=method, url=url, headers=headers, params=params, data=body
            ) as http_response:
                response["body"] = (
                    json.loads(await http_response.text()) if http_response.text else None
                )
                response["status_code"] = http_response.status
                http_response.raise_for_status()
                finish_time = time.perf_counter()
                execution_time = finish_time - start_time
                if http_response.status < 400:
                    cls.logger.info(f"{method} {url} {http_response.status}, body={body,} tooks={execution_time:0.4f}s")
        except Exception as error:
            response["error"] = error
        return response


api_client = AsyncClient()
