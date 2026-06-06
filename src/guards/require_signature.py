from datetime import datetime
import hmac
import json
from fastapi import HTTPException, Header, status, Request
from src.models.dynamo.api_access import ApiAccess
from src.utils.crypto.crypto import signature
from src.utils.enviroment import ELSA_SECRET, ENVIRONMENT
from src.utils.errors import INVALID_TOKEN
from urllib.parse import urlencode

from src.utils.helper import Environment

TIME_TO_EXPIRE = 600


def get_server_hash(payload: str, secret: str = ELSA_SECRET):
    return signature(payload.encode(), secret=secret.encode())


async def require_post_signature(
    request: Request,
    elsa_access: str = Header(None),
    elsa_signature: str = Header(None)
):
    if ENVIRONMENT in [Environment.staging, Environment.development]:
        return elsa_signature

    data = await request.json()
    api_access = await ApiAccess.find_by_id_async(elsa_access)
    if not api_access or\
            not api_access.secret or\
            not api_access.ttl or\
            api_access.ttl < datetime.utcnow():
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            detail=INVALID_TOKEN)

    if not data:
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            detail="Empty Body or Query")

    ts = data.get('ts', 0)
    payload = json.dumps(data)

    if datetime.utcnow().timestamp() > (int(ts) + TIME_TO_EXPIRE):
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            detail="Expired")

    server_hash = get_server_hash(payload=payload)
    if not hmac.compare_digest(elsa_signature, server_hash):
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            detail="Signature not matched")

    return elsa_signature


async def require_get_signature(
    request: Request,
    elsa_access: str = Header(None),
    elsa_signature: str = Header(None)
):
    if ENVIRONMENT in [Environment.staging, Environment.development]:
        return elsa_signature

    data = request.query_params or None
    api_access = await ApiAccess.find_by_id_async(elsa_access)

    if not api_access or\
            not api_access.secret or\
            not api_access.ttl or\
            api_access.ttl < datetime.utcnow():
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            detail=INVALID_TOKEN)

    if not data:
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            detail="Empty Body or Query")

    ts = data.get('ts', 0)
    payload = urlencode(data)

    if datetime.utcnow().timestamp() > (int(ts) + TIME_TO_EXPIRE):
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            detail="Expired")

    server_hash = get_server_hash(payload=payload)
    if not hmac.compare_digest(elsa_signature, server_hash):
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            detail="Signature not matched")

    return elsa_signature
