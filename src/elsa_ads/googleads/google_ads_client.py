import logging

import pendulum
from google.ads.googleads.client import GoogleAdsClient

from src.utils.enviroment import GG_ADS_DEVELOPER_TOKEN, GG_ADS_CLIENT_ID, GG_ADS_CLIENT_SECRET, GG_ADS_LOGGING_CUSTOMER, GG_ADS_REFRESH_TOKEN

logger = logging.getLogger()


CRED_CONFIG_DICT = {
    "developer_token": GG_ADS_DEVELOPER_TOKEN,
    "client_id": GG_ADS_CLIENT_ID,
    "client_secret": GG_ADS_CLIENT_SECRET,
    "refresh_token": GG_ADS_REFRESH_TOKEN,
    "login_customer_id": GG_ADS_LOGGING_CUSTOMER,
    "use_proto_plus": False
}

print(CRED_CONFIG_DICT)

NOW = pendulum.now(tz='Asia/Ho_Chi_Minh')
client = GoogleAdsClient.load_from_dict(config_dict=CRED_CONFIG_DICT, version="v23")

