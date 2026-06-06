#!/usr/bin/env python
# Copyright 2020 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""This example illustrates how to get campaign criteria.

Retrieves negative keywords in a campaign.
"""

import argparse
import sys

from google.ads.googleads.client import GoogleAdsClient
from google.ads.googleads.errors import GoogleAdsException
from src.utils.enviroment import GG_ADS_DEVELOPER_TOKEN, GG_ADS_CLIENT_ID, GG_ADS_CLIENT_SECRET, GG_ADS_LOGGING_CUSTOMER, GG_ADS_REFRESH_TOKEN


# [START get_keyword_stats]
def main(client, customer_id):
    ga_service = client.get_service("GoogleAdsService")

    query = """
        SELECT
          campaign.id,
          campaign.name,
          ad_group.id,
          ad_group.name,
          ad_group_criterion.criterion_id,
          ad_group_criterion.keyword.text,
          ad_group_criterion.keyword.match_type,
          metrics.impressions,
          metrics.clicks,
          metrics.cost_micros
        FROM keyword_view WHERE segments.date DURING LAST_7_DAYS
        AND campaign.advertising_channel_type = 'SEARCH'
        AND ad_group.status = 'ENABLED'
        AND ad_group_criterion.status IN ('ENABLED', 'PAUSED')
        ORDER BY metrics.impressions DESC
        LIMIT 50"""

    # Issues a search request using streaming.
    search_request = client.get_type("SearchGoogleAdsStreamRequest")
    search_request.customer_id = customer_id
    search_request.query = query
    stream = ga_service.search_stream(search_request)
    for batch in stream:
        for row in batch.results:
            campaign = row.campaign
            ad_group = row.ad_group
            criterion = row.ad_group_criterion
            metrics = row.metrics

            print(
                f'Keyword text "{criterion.keyword.text}" with '
                # f'match type "{criterion.keyword.match_type.name}" '
                f"and ID {criterion.criterion_id} in "
                f'ad group "{ad_group.name}" '
                f'with ID "{ad_group.id}" '
                f'in campaign "{campaign.name}" '
                f"with ID {campaign.id} "
                f"had {metrics.impressions} impression(s), "
                f"{metrics.clicks} click(s), and "
                f"{metrics.cost_micros} cost (in micros) during "
                "the last 7 days."
            )
    # [END get_keyword_stats]

def get_converstaion_action(client, customer_id):
  ga_service = client.get_service("GoogleAdsService")
  query = """
    SELECT conversion_action.id
    FROM conversion_action
    WHERE conversion_action.name = 'E2 Qualified - Enhanced Conversion Lead'
  """

  search_request = client.get_type("SearchGoogleAdsStreamRequest")
  search_request.customer_id = customer_id
  search_request.query = query
  stream = ga_service.search_stream(search_request)
  for batch in stream:
    for row in batch.results:
       print(" >> ", row)

def monitoring_upload_summaries(client, customer_id):
    ga_service = client.get_service("GoogleAdsService")
    query = """
        SELECT
            customer.id,
            offline_conversion_upload_client_summary.alerts,
            offline_conversion_upload_client_summary.client,
            offline_conversion_upload_client_summary.daily_summaries,
            offline_conversion_upload_client_summary.job_summaries,
            offline_conversion_upload_client_summary.last_upload_date_time,
            offline_conversion_upload_client_summary.resource_name,
            offline_conversion_upload_client_summary.status,
            offline_conversion_upload_client_summary.success_rate,
            offline_conversion_upload_client_summary.successful_event_count,
            offline_conversion_upload_client_summary.total_event_count
        FROM offline_conversion_upload_client_summary
    """

    search_request = client.get_type("SearchGoogleAdsStreamRequest")
    search_request.customer_id = customer_id
    search_request.query = query
    stream = ga_service.search_stream(search_request)
    for batch in stream:
        for row in batch.results:
            print(" >> ", row)

if __name__ == "__main__":
    # GoogleAdsClient will read the google-ads.yaml configuration file in the
    # home directory if none is specified.
    # googleads_client = GoogleAdsClient.load_from_storage(version="v13")

    CRED_CONFIG_DICT = {
        "developer_token": GG_ADS_DEVELOPER_TOKEN,
        "client_id": GG_ADS_CLIENT_ID,
        "client_secret": GG_ADS_CLIENT_SECRET,
        "refresh_token": GG_ADS_REFRESH_TOKEN,
        "use_proto_plus": False
    }
    # login_customer_id must be a 10-digit string; omit if not set
    if GG_ADS_LOGGING_CUSTOMER:
        CRED_CONFIG_DICT["login_customer_id"] = str(GG_ADS_LOGGING_CUSTOMER).strip()
    googleads_client = GoogleAdsClient.load_from_dict(config_dict=CRED_CONFIG_DICT, version="v23")

    parser = argparse.ArgumentParser(
        description=("Retrieves a campaign's negative keywords.")
    )
    # The following argument(s) should be provided to run the example.
    # parser.add_argument(
    #     "-c",
    #     "--customer_id",
    #     type=str,
    #     required=True,
    #     help="The Google Ads customer ID.",
    # )
    # args = parser.parse_args()

    try:
        customer_id = "3903514621" #VN
        # customer_id = "9928021915" #Thailand
        # customer_id = "9244328633" #Indonesia
        # customer_id = "9318750433" #Taiwan

        # main(googleads_client, customer_id)
        # get_converstaion_action(googleads_client, customer_id)
        monitoring_upload_summaries(googleads_client, customer_id)
    except GoogleAdsException as ex:
        print(
            f'Request with ID "{ex.request_id}" failed with status '
            f'"{ex.error.code().name}" and includes the following errors:'
        )
        for error in ex.failure.errors:
            print(f'\tError with message "{error.message}".')
            if error.location:
                for field_path_element in error.location.field_path_elements:
                    print(f"\t\tOn field: {field_path_element.field_name}")
        sys.exit(1)