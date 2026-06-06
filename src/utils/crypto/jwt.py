from datetime import datetime, timedelta
import jwt
from src.utils.enviroment import ELSA_SECRET
import arrow


def jwt_encode(payload_data: dict) -> str:
    encoded_jwt = jwt.encode(
        payload_data, ELSA_SECRET, algorithm="HS256")
    return encoded_jwt


def jwt_decode(token: str, exp: timedelta = None) -> dict:
    options = {}
    if exp:
        options.update({
            "exp": datetime.utcnow() + exp
        })

    decoded_data = jwt.decode(token, ELSA_SECRET, algorithms=["HS256"])
    return decoded_data
