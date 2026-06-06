from typing import List
from .boto import sqs
import asyncio
import logging

QUEUE_LISTENER_MAP: dict[str, List] = {}


def on_message_received(response):
    messages = response.get('Messages', [])
    payload = []

    for item in messages:
        data = item.get("Body", None)
        receipt = item.get("ReceiptHandle", None)
        payload.append({"data": data, "receipt": receipt})

    return payload


async def subcribe_queue(queue_url: str, queue_name: str = 'default'):
    while True:
        response = sqs.receive_message(
            QueueUrl=queue_url,
            AttributeNames=["All"],
            MessageAttributeNames=['Author'],
            MaxNumberOfMessages=1,
        )

        messages = on_message_received(response)
        listeners = QUEUE_LISTENER_MAP.get(queue_name, [])

        if listeners:
            for item in messages:
                for fn in listeners:
                    try:
                        await fn(item.get('data'))
                    except Exception as e:
                        logging.error(
                            f"{queue_name}-worker: handle sqs message error: {e}. message: {item}")

                try:
                    sqs.delete_message(
                        QueueUrl=queue_url, ReceiptHandle=item.get('receipt'))
                except Exception as e:
                    logging.error(
                        f"{queue_name}-worker: deleting sqs message error: {e}")

        await asyncio.sleep(2)


def subscribe(fn, queue_name: str = 'default'):
    if not QUEUE_LISTENER_MAP.get(queue_name):
        QUEUE_LISTENER_MAP[queue_name] = []

    QUEUE_LISTENER_MAP[queue_name].append(fn)


def listen_queue(queue_url: str, queue_name: str = 'default'):
    asyncio.create_task(subcribe_queue(queue_url, queue_name))
