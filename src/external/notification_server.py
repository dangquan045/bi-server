import json
import logging
import arrow
import hmac
import hashlib
from typing import List
from src.utils.async_request import post_async
from src.utils.enviroment import INTERNAL_NOTIFICATION_URL, ELSA_ACCESS_KEY, ELSA_ACCESS_SECRET
from src.observability.otel import capture_exception
from src.utils.errors import INVALID_CREDENTIAL, INVALID_EMAIL

DEFAULT_HEADER = {
    "Content-Type": "application/json"
}


def sign(message, secret):
    res = hmac.new(secret, message.encode(), hashlib.sha256).hexdigest()
    return res


def timestamp():
    return arrow.utcnow().timestamp()


async def send_mail(external_id: str, sender_id: str, data: dict):
    try:
        body = json.dumps({
            "recipient": external_id,
            "sender": sender_id,
            "data": data,
            "ts": timestamp()
        })
        headers = {
            "Content-Type": "application/json",
            "elsa-access": ELSA_ACCESS_KEY,
            "elsa-signature": sign(body, secret=ELSA_ACCESS_SECRET.encode())
        }

        response = await post_async(
            f"{INTERNAL_NOTIFICATION_URL}/internal/transaction/email",
            headers=headers,
            data=body
        )

        if response.status_code >= 400 and response.status_code < 500:
            response_data = response.json()
            logging.debug(f"send_mail {response.status_code}: {json.dumps(response_data)}")
            return None, INVALID_CREDENTIAL

        response.raise_for_status()
        data = response.json()
        logging.debug(f"send_mail successful {response.status_code}: {json.dumps(data)}")
        return data, None

    except Exception as e:
        logging.error(
            f"send_mail error: {e}")
        capture_exception(e)
        return None, None


async def send_mail_by_sendgrid(template_id: str, emails: List, data: dict, sender_name: str = None, cc_emails: List = []):
    try:
        body = {
            "template_id": template_id,
            "emails": emails,
            "data": data,
            "ts": timestamp(),
            "sender_name": sender_name or "Speech Analyzer"
        }

        if cc_emails:
            body['cc_emails'] = cc_emails

        body = json.dumps(body)

        headers = {
            "Content-Type": "application/json",
            "elsa-access": ELSA_ACCESS_KEY,
            "elsa-signature": sign(body, secret=ELSA_ACCESS_SECRET.encode())
        }

        response = await post_async(
            f"{INTERNAL_NOTIFICATION_URL}/internal/transaction/email/sendgrid",
            headers=headers,
            data=body
        )

        if response.status_code >= 400 and response.status_code < 500:
            response_data = response.json()
            logging.debug(f"send_mail_by_sendgrid {response.status_code}: {json.dumps(response_data)}")
            return None, INVALID_EMAIL

        response.raise_for_status()
        data = response.json()
        logging.debug(f"send_mail_by_sendgrid successful {response.status_code}: {json.dumps(data)}")
        return data, None

    except Exception as e:
        logging.error(
            f"send_mail_by_sendgrid error: {e}")
        capture_exception(e)
        return None, None