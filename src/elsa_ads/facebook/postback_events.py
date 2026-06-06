from fastapi import status
from fastapi.responses import JSONResponse

import pendulum
from facebook_business.adobjects.serverside.action_source import ActionSource
from facebook_business.adobjects.serverside.custom_data import CustomData
from facebook_business.adobjects.serverside.event import Event
from facebook_business.adobjects.serverside.event_request import EventRequest, EventResponse
from facebook_business.adobjects.serverside.user_data import UserData

import logging

from .api_initialize import MarketingAPI
from src.models.elsa_zoho import zoho_services

logger = logging.getLogger(__name__)

def postback_data_to_facebook_pixels(crm_id, fb_lead_id, sale_level, meta_event_name, module):
    event_name = ""
    if sale_level in ["C3", "E1"]:
        event_name = "initial_lead"
    elif sale_level == "E2":
        event_name = "qualified_lead"
    elif sale_level in ["E3", "E4", "E5"]:
        event_name = "sales_opportunity"
    elif sale_level == "E6":
        event_name = "converted"
    
    logger.info(f'Meta event.{meta_event_name}, event name.{event_name}')
    if meta_event_name and meta_event_name != event_name:
        MarketingAPI()

        event: list = [
            Event(
                event_name=event_name,
                event_time=pendulum.now(tz='Asia/Ho_Chi_Minh').int_timestamp,
                user_data=UserData(
                    lead_id=fb_lead_id,
                ),
                action_source=ActionSource.SYSTEM_GENERATED,
                custom_data=CustomData(
                    custom_properties={
                        "lead_event_source": 'Zoho',
                        "event_source": 'crm',
                    }
                ),
            )
        ]

        event_request = EventRequest(
            events=event,
            pixel_id=1116112352342583,
        )

        response = event_request.execute()
        logger.info(f'postback_data_to_facebook_pixels.{event_name}|{crm_id}::: '
                    f'{EventResponse(response.events_received, response.messages, response.fbtrace_id)}')
        
        zoho_services.update_crm_fields(record_id=crm_id,
                                        field_value={
                                            'meta_event_name': event_name,
                                        },
                                        _type=module)
        return f'Meta event name is {meta_event_name} update on {crm_id}'
    return "No `meta_event_name` found."
