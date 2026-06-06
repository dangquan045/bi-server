import logging
from fastapi.responses import JSONResponse

from src.models.rds import rds_db
from src.models.postgres.b2c import VNPancake
from src.pos import POS

logger = logging.getLogger(__name__)

async def send_event_qualified_to_pos(crm_id, pos_id, status, module, shop_id):
    try:
        POS_Client = POS(shop_id=shop_id)
        if crm_id is None and pos_id is None:
            return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=f"Not found pancake_id")
        else:
            if module == 'LEAD':
                order_info = VNPancake.get_object_by_lead_id(db_session=rds_db.session, lead_id=str(crm_id))
            else:
                order_info = VNPancake.get_object_by_pancake_id(db_session=rds_db.session, pancake_id=str(pos_id))

            if order_info is None and pos_id is not None:
                pancake_id = pos_id
                response_data = await POS_Client.update_order(order_id=pos_id, payload={"status": status})
                logger.info(f"order_info is None and pos_id is not None >> {response_data}")
                return response_data
            else:
                logger.info(f"LOAD Pancake ID - Lead ID >> {order_info}")
                pancake_id = order_info.get('pancake_id')
                response_data = await POS_Client.update_order(order_id=pancake_id, payload={"status": status})
                logger.info(f"order_info is not none >> {response_data}")
                return response_data
    except Exception as e:
        logger.error(f"send_event_qualified_to_pos:: Error - crm_id: {crm_id}, pos_id: {pos_id}, module: {module}, shop_id: {shop_id}, error: {str(e)}")
        return JSONResponse(status_code=500, content=f"Internal Server Error: {str(e)}")
