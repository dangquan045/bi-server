"""
Implement a 2 way encryption
"""

from Crypto.Cipher import (
    AES
)
from Crypto.Util.strxor import strxor
import base64 as b64
import base64
import hashlib
import hmac


class Crypto:
    def __init__(self, key, salt):
        self.salt = salt
        self.cipher = AES.new(key, AES.MODE_CBC, self.salt)

    def encrypt(self, message):
        message = message.rjust(
            AES.block_size*(len(message)//AES.block_size+1))
        encrypted_bytes = self.cipher.encrypt(message)
        b64_bytes = b64.b64encode(encrypted_bytes)
        return b64_bytes

    def decrypt(self, coded_msg):
        encrypted_bytes = b64.b64decode(coded_msg)
        message = self.cipher.decrypt(self.salt+encrypted_bytes)
        return message[len(self.salt):].lstrip()


def hide(key: str, plain_text: str):
    data_bytes = strxor(key.encode(), plain_text.encode())
    return b64.b64encode(data_bytes)


def show(key: str, cipher_text: str):
    data_bytes = b64.b64decode(cipher_text)
    return strxor(key.encode(), data_bytes).decode()


def signature(message: bytes, secret: bytes) -> str:
    return hmac.new(secret, message, hashlib.sha256).hexdigest()
