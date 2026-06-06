import logging
from typing import Dict, Union

import pendulum
from google.ads.googleads.errors import GoogleAdsException
from google.ads.googleads.v23.enums.types.ad_type import AdTypeEnum
from google.ads.googleads.v23.enums.types.device import DeviceEnum
from google.ads.googleads.v23.enums.types.keyword_match_type import KeywordMatchTypeEnum
from google.ads.googleads.v23.services.types.google_ads_service import GoogleAdsRow

from src.elsa_ads.googleads.google_ads_client import client

logger = logging.getLogger()

customer_id = "3903514621"
ga_service = client.get_service("GoogleAdsService")


def get_click_view(gclid, TD) -> Union[GoogleAdsRow, None]:
    query = f"""
            SELECT
            click_view.gclid,
            click_view.ad_group_ad,
            click_view.keyword_info.match_type,
            click_view.keyword_info.text,
            click_view.resource_name,
            segments.device,
            segments.date,
            click_view.resource_name,
            click_view.location_of_presence.city
            FROM click_view
            WHERE click_view.gclid = '{gclid}'
            AND segments.date = '{TD}'
    """
    search_request = client.get_type("SearchGoogleAdsRequest")
    search_request.customer_id = customer_id
    search_request.query = query
    try:
        results = ga_service.search(request=search_request)
        for row in results:
            return row

    except GoogleAdsException as er:
        logger.error(er)


def get_ad_group_ad_from_resource(resource) -> Union[GoogleAdsRow, None]:
    query = f"""
    SELECT
    ad_group_ad.ad.id,
    ad_group_ad.ad.type,
    ad_group_ad.ad.resource_name,
    ad_group_ad.ad_group,
    ad_group.id,
    ad_group.type,
    ad_group.name,
    campaign.id,
    campaign.name,
    campaign.resource_name
    FROM ad_group_ad
    WHERE ad_group_ad.resource_name = '{resource}'
    """
    search_request = client.get_type("SearchGoogleAdsRequest")
    search_request.customer_id = customer_id
    search_request.query = query
    try:
        results = ga_service.search(request=search_request)
        for row in results:
            return row

    except GoogleAdsException as er:
        logger.error(er)


def get_geo_target_constant(geo_target_constant) -> Union[GoogleAdsRow, None]:
    query = f"""
        SELECT
        geo_target_constant.name,
        geo_target_constant.country_code
        FROM geo_target_constant
        WHERE geo_target_constant.resource_name = '{geo_target_constant}'
        """
    search_request = client.get_type("SearchGoogleAdsRequest")
    search_request.customer_id = customer_id
    search_request.query = query

    results = ga_service.search(request=search_request)
    for row in results:
        return row


def get_video_ad(ad_group_ad_id) -> Union[GoogleAdsRow, None]:
    query = f"""
    SELECT
    video.channel_id,
    ad_group_ad.ad.id,
    video.title
    FROM video
    WHERE ad_group_ad.ad.id = {ad_group_ad_id}
    """
    search_request = client.get_type("SearchGoogleAdsRequest")
    search_request.customer_id = customer_id
    search_request.query = query
    try:
        results = ga_service.search(request=search_request)
        for row in results:
            return row

    except GoogleAdsException as er:
        logger.error(er)


def get_group_placement_view(ad_group_resource_name):
    query = f"""
    SELECT
      group_placement_view.display_name,
      group_placement_view.placement,
      group_placement_view.placement_type,
      group_placement_view.resource_name,
      group_placement_view.target_url
    FROM group_placement_view
    WHERE
      ad_group.resource_name = '{ad_group_resource_name}'
    """
    search_request = client.get_type("SearchGoogleAdsRequest")
    search_request.customer_id = customer_id
    search_request.query = query
    try:
        results = ga_service.search(request=search_request)
        for row in results:
            return row

    except GoogleAdsException as er:
        logger.error(er)


def parse_google_ads_info_from_gclid(gclid: str, lead_created_timestamp: int) -> Union[Dict, None]:
    D = 0

    CONVERSION_DATE = pendulum.from_timestamp(lead_created_timestamp, 'Asia/Ho_Chi_Minh')

    click_view_object = get_click_view(gclid, CONVERSION_DATE.subtract(days=D).to_date_string())
    while D <= 7:
        if not click_view_object:
            logger.info(f"Cannot search {gclid} - {CONVERSION_DATE.subtract(days=D).to_date_string()}, trying...")
            D += 1
            click_view_object = get_click_view(gclid, CONVERSION_DATE.subtract(days=D).to_date_string())
        else:
            match_type_enum = click_view_object.click_view.keyword_info.match_type
            ad_group_ad_resource = click_view_object.click_view.ad_group_ad
            if not ad_group_ad_resource:
                return None

            ad_group_ad_object = get_ad_group_ad_from_resource(ad_group_ad_resource)
            if not ad_group_ad_object:
                return None

            geo_target = ''
            if click_view_object.click_view.location_of_presence.city:
                geo_target_object = get_geo_target_constant(click_view_object.click_view.location_of_presence.city)
                geo_target = f"{geo_target_object.geo_target_constant.country_code} " \
                             f"{geo_target_object.geo_target_constant.name}"

            try:
                is_video = False if AdTypeEnum.AdType(
                    ad_group_ad_object.ad_group_ad.ad.type_).name != "VIDEO_RESPONSIVE_AD" else True
            except GoogleAdsException as er:
                logger.error(er)
                is_video = False

            video_title = None
            video_placement = None
            if is_video:
                video_object = get_video_ad(ad_group_ad_id=ad_group_ad_object.ad_group_ad.ad.id)
                video_title = video_object.video.title
                video_placement_object = get_group_placement_view(
                    ad_group_resource_name=ad_group_ad_object.ad_group.resource_name)
                video_placement = video_placement_object.group_placement_view.display_name

            return {
                'G_Matchtype': KeywordMatchTypeEnum.KeywordMatchType(match_type_enum).name,
                'G_Keyword': click_view_object.click_view.keyword_info.text,
                'UTM_Campaign': ad_group_ad_object.ad_group.name,
                'campaign_id': str(ad_group_ad_object.campaign.id),
                'UTM_Medium': ad_group_ad_object.campaign.name,
                'adset_id': str(ad_group_ad_object.ad_group.id),
                'ads_id': str(ad_group_ad_object.ad_group_ad.ad.id),
                'G_Ad_Type': AdTypeEnum.AdType(ad_group_ad_object.ad_group_ad.ad.type_).name,  # ad_group_ad_type
                'G_Device_Type': DeviceEnum.Device(click_view_object.segments.device).name,
                'G_Geo_Target': geo_target,
                'conversion_date': click_view_object.segments.date,
                'video_title': video_title,
                'placement': video_placement,
            }
