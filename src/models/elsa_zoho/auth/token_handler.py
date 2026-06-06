#!/usr/bin/env python
# -*- coding: utf-8 -*-
import logging
import os
from pathlib import PurePosixPath, Path
from urllib.parse import urljoin

import attr
import pendulum
import requests
from tinydb import TinyDB

from src.utils.enviroment import ZOHO_CRM_V6_BASE_URL, ZOHO_CRM_REFRESH_TOKEN_URL, ZOHO_CRM_REDIRECT_URI, ZOHO_CRM_SCOPE, ZOHO_CRM_CLIENT_ID, ZOHO_CRM_CLIENT_SECRET, ZOHO_CRM_REFRESH_TOKEN
from src.models.elsa_zoho.commons.crm_utils import Singleton

SECONDS = 60 * 45

@attr.s(repr=False)
class TokenHandler(metaclass=Singleton):
    persistence_name = "zoho_crm_token"
    __path = os.path.join(Path(__file__).resolve().parents[2])

    def __attrs_post_init__(self):
        self.base_url: str = ZOHO_CRM_V6_BASE_URL
        self.base_auth_url: str = ZOHO_CRM_REFRESH_TOKEN_URL
        self.redirect_uri: str = ZOHO_CRM_REDIRECT_URI
        self.scope: str = ZOHO_CRM_SCOPE
        self.client_id: str = ZOHO_CRM_CLIENT_ID
        self.client_secret: str = ZOHO_CRM_CLIENT_SECRET
        self.refresh_token: str = ZOHO_CRM_REFRESH_TOKEN

    def token_controller(self) -> str:
        try:
            _saved_token: dict = TokenPersistenceHandler().get_token

            if _saved_token is not None:
                access_token = _saved_token.get("access_token")
                now: int = pendulum.now("Asia/Ho_Chi_Minh").int_timestamp
                token_expired_in: int = int((int(_saved_token.get("expired_time")) - now) / 60)
                logging.info(f"access_token: {access_token[:37]}, created_time: {_saved_token.get('created_time')}, "
                            f"expired after {token_expired_in} minutes")
                if not access_token:
                    return self.refresh_access_token()

                if access_token:
                    if token_expired_in > 0:
                        return access_token

                    elif token_expired_in <= 0:
                        logging.info("Access token has expired, try to refresh new one")
                        return self.refresh_access_token()

            if _saved_token is None:
                # Avoid can't get token from redis
                logging.warning("Access token is empty, request new token from Zoho")
                return self.refresh_access_token()

        except Exception as ex:
            raise ex

    def refresh_access_token(self):
        logging.info("Refresh new token from server.....")
        url = (urljoin(self.base_auth_url, "token") +
               f"?refresh_token={self.refresh_token}"
               f"&client_id={self.client_id}"
               f"&client_secret={self.client_secret}"
               "&grant_type=refresh_token")
        response = requests.post(url=url)
        logging.info(f"Response refresh new token >> {response}")
        
        try:
            if response.status_code == 200:
                response_json = response.json()
                access_token = response_json.get("access_token")
                self._persistence_token(access_token)
                return access_token

        except Exception as ex:
            raise ex

    @staticmethod
    def _persistence_token(access_token):
        now = pendulum.now("Asia/Ho_Chi_Minh")
        created_time = now.to_datetime_string()
        expired_time = now.add(seconds=SECONDS).int_timestamp
        dict_obj = {
            'created_time': created_time,
            'access_token': access_token,
            'expired_time': str(expired_time)
        }

        try:
            TokenPersistenceHandler().set_token(dict_obj=dict_obj)
            logging.info(f"Update new token successfully Token::: {access_token[:37]}")
        except Exception as er:
            msg = f"An error occurred while saving the token!!!::: {er}"
            raise msg


class TokenPersistenceHandler:
    persistence_name = "zoho_crm_token"

    @property
    def persistence_connect_handle(self):
        __path = os.path.join(Path(__file__).resolve().parents[2])

        tiny_db = TinyDB(
            PurePosixPath(__path).joinpath("zohocrm_oauthtokens.json"),
            sort_keys=True,
            indent=4,
            separators=(',', ': ')
        )
        return tiny_db.table(self.persistence_name)

    def set_token(self, dict_obj):
        self.remove_old_token()
        self.persistence_connect_handle.insert(dict_obj)

    @property
    def get_token(self) -> dict:
        return self.persistence_connect_handle.get(
            doc_id=len(self.persistence_connect_handle)
            # always returns a last record
        )

    def remove_old_token(self) -> None:
        tokens = len(self.persistence_connect_handle)
        if tokens > 5:
            logging.info(f"Removed {tokens}")
            return self.persistence_connect_handle.truncate()
