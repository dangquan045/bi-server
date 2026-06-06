import logging
import asyncio
from typing import Any, List
import arrow
from ws4py.client.threadedclient import WebSocketClient


class WSClient(WebSocketClient):
    is_connected: bool = False
    message_queue: List[Any] = []

    def opened(self):
        self.is_connected = True
        logging.info(f"Socket connected")

    def closed(self, code, reason=None):
        self.is_connected = False
        logging.info(f"Socket closed: {code} - {reason}")

    def received_message(self, m):
        self.message_queue.append(str(m))

    async def pop(self, timeout_in_second=0.1):
        start_time = arrow.utcnow().timestamp()
        retries = 0

        while True:
            current_time = arrow.utcnow().timestamp()
            if not self.is_connected:
                return None

            if current_time - start_time > timeout_in_second:
                return None

            try:
                # print(self.message_queue)
                return self.message_queue.pop(0)
            except Exception:
                retries += 1

            await asyncio.sleep(1)
