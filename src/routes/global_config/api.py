import json
import os
import secrets
from fastapi import APIRouter, status, Request, HTTPException, Depends
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from src.utils.helper import id_generator
from src.utils import cache
from src.models.rds import rds_db
from src.models.postgres import global_config as b2c_table

global_config_router = APIRouter(
    prefix="/e", tags=['APIs'],
    dependencies=[
        # Depends(RateLimiter(times=50, seconds=5))
    ],
)
global_config_view = APIRouter()
security = HTTPBasic()
templates = Jinja2Templates(directory="templates")
ADMIN_USERNAME = os.getenv('ADMIN_USERNAME')
ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD')

def verify_credentials(credentials: HTTPBasicCredentials = Depends(security)):
    correct_username = secrets.compare_digest(credentials.username, ADMIN_USERNAME)
    correct_password = secrets.compare_digest(credentials.password, ADMIN_PASSWORD)
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

@global_config_router.post("/global_config", status_code=201)
async def global_config(request: Request, username: str = Depends(verify_credentials)):
    body = await request.body()
    data_dict: dict = json.loads(body.decode("utf-8"))
    global_config_tbl = b2c_table.GlobalConfigTable
    id = data_dict.get('id', None)
    key_name = data_dict.get('key_name')
    value = data_dict.get('value')

    if key_name == "" or value == "":
        return JSONResponse(status_code=200, content=jsonable_encoder({"status": False, "message": f"key_name and value could not be null"}))

    try:
        if id is None:
            data_dict['id'] = id_generator('')
            result = b2c_table.GlobalConfigTable.save_obj(
                db_session=rds_db.session, db_obj=data_dict
            )
            if not result:
                return JSONResponse(status_code=200, content=jsonable_encoder({"status": False, "message": f"`{key_name}` is existed"}))
            cache.del_cache_key('config_key')
            return JSONResponse(status_code=201, content=jsonable_encoder({"status": True, "message": f"{data_dict.get('key_name')} is created."}))
        else:
            global_config_tbl.create_or_update(session=rds_db.session, data_object=data_dict)
            cache.del_cache_key('config_key')
            return JSONResponse(status_code=200, content=jsonable_encoder({"status": True, "message": f"{key_name} is updated"}))
    except Exception as e:
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content=str(e))

@global_config_router.get("/global_configs", status_code=200)
async def global_configs():
    cache_config = cache.get_cache_string('config_key')
    if cache_config:
        return JSONResponse(status_code=200, content=json.loads(cache_config))

    configs = b2c_table.GlobalConfigTable.get_all_global_config(db_session=rds_db.session)
    data_response = []
    if configs:
        for item in configs:
            data_obj = {
                "key_name": item.key_name,
                "value": item.value,
                "description": item.description,
            }
            data_response.append(data_obj)
        cache.set_cache_string('config_key', json.dumps(data_response))
        return JSONResponse(status_code=200, content=jsonable_encoder(data_response))
    else:
        return JSONResponse(status_code=200, content='No content')

@global_config_view.get("/global_configs/management", response_class=HTMLResponse)
async def global_configs(request: Request, username: str = Depends(verify_credentials)):
    configs = b2c_table.GlobalConfigTable.get_all_global_config(db_session=rds_db.session)
    return templates.TemplateResponse("global-config-list.html", {"request": request, "data": configs})

@global_config_router.post("/global_config/delete", status_code=200)
async def global_config(request: Request):
    body = await request.body()
    data_dict: dict = json.loads(body.decode("utf-8"))
    global_config_tbl = b2c_table.GlobalConfigTable
    id = data_dict.get('id', None)
    if id == "" :
        return JSONResponse(status_code=200, content=jsonable_encoder({"status": False, "message": f"id could not be null"}))

    try:
        global_config_tbl.delete_config(db_session=rds_db.session, id=id)
        return JSONResponse(status_code=200, content=jsonable_encoder({"status": True, "message": "Delete successfully"}))
    except Exception as e:
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content=str(e))
