from fastapi import HTTPException, Header, status
from src.utils.enviroment import ELSA_ACCESS_KEY, ELSA_ACCESS_SECRET
from src.utils.errors import INVALID_TOKEN
import jwt
import arrow


async def require_jws_signature(
    elsa_signature: str = Header(None)
):
    try:
        if (not elsa_signature):
            raise Exception(INVALID_TOKEN)

        payload = jwt.decode(
            elsa_signature, ELSA_ACCESS_SECRET, algorithms="HS256")
        elsa_access = payload.get('elsa_access')
        expire_time = payload.get('exp')

        if not expire_time:
            raise Exception(f"no expire time")

        if int(expire_time) > arrow.utcnow().shift(minutes=10).timestamp():
            raise Exception(f"expire time maximum is 10 minutes")

        if (not elsa_access or elsa_access != ELSA_ACCESS_KEY):
            raise Exception(INVALID_TOKEN)

        return elsa_access
    except Exception as e:
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            detail=str(e))
