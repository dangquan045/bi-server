from fastapi import APIRouter
from .affiliate.api import affiliate_router
from .dashboard.api import dashboard_router
from .admin.api import admin_router
from .b2c import api, vn_botcake, lsm_api, lead_api, deal_api
from .pmblog.api import pmblog_router
from .global_config.api import global_config_router, global_config_view

apiRoute = APIRouter(
    prefix="/api"
)
apiRouteView = APIRouter(prefix="/config")

apiRoute.include_router(affiliate_router)
apiRoute.include_router(admin_router)
apiRoute.include_router(dashboard_router)
apiRoute.include_router(pmblog_router)
apiRoute.include_router(global_config_router)
apiRoute.include_router(api.b2c_router)
apiRoute.include_router(lsm_api.router)
apiRoute.include_router(lead_api.router)
apiRoute.include_router(deal_api.router)
apiRoute.include_router(vn_botcake.router)
apiRouteView.include_router(global_config_view)
