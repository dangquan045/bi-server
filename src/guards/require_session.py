from src.models.dynamo.session import Session
from src.utils.crypto.crypto import Crypto
from src.utils.crypto.time import i2t, now
from src.utils.enviroment import ELSA_SECRET
from src.utils.errors import EXPIRED_TOKEN, INVALID_TOKEN
from typing import Optional
from fastapi.param_functions import Header
from fastapi import HTTPException, status
import json
from datetime import timedelta as delta

SESSION_VALIDITY = delta(days=2)


def decrypt_token(token: str) -> dict:
    try:
        decryptor = Crypto(
            ELSA_SECRET[:32].encode(), ELSA_SECRET[-16:].encode())
        decrypted = decryptor.decrypt(token.encode())
        json_string = decrypted.decode()

        return json.loads(json_string)
    except (json.JSONDecodeError, ValueError):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail=INVALID_TOKEN)


def validate_token(session_id: str, created_at: str, user_id: str, validity: delta = SESSION_VALIDITY):
    if now() > (i2t(created_at) + validity):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail=EXPIRED_TOKEN)

    current_session = Session.find_by_id(session_id)

    if not current_session:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, detail=EXPIRED_TOKEN)

    if current_session.owner_id != user_id:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, detail=INVALID_TOKEN)

    return current_session


def require_session(x_session_token: Optional[str] = Header(None)):
    if (not x_session_token):
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            detail=INVALID_TOKEN)

    token_payload = decrypt_token(x_session_token)
    validity = token_payload.get("validity")
    validity_delta = delta(seconds=validity) if validity else SESSION_VALIDITY

    session_id = token_payload.get("session_id")
    user_id = token_payload.get("user_id")
    created_at = token_payload.get("created_at")
    validate_token(session_id=session_id, created_at=created_at,
                   user_id=user_id, validity=validity_delta)

    return user_id


def require_full_session(x_session_token: Optional[str] = Header(None)):
    if (not x_session_token):
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            detail=INVALID_TOKEN)

    token_payload = decrypt_token(x_session_token)
    validity = token_payload.get("validity")
    validity_delta = delta(seconds=validity) if validity else SESSION_VALIDITY

    session_id = token_payload.get("session_id")
    user_id = token_payload.get("user_id")
    created_at = token_payload.get("created_at")
    current_session = validate_token(session_id=session_id, created_at=created_at,
                                     user_id=user_id, validity=validity_delta)

    return current_session
