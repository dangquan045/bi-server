import hashlib


def to_sha256(data: str):
    return hashlib.sha256(data.encode()).hexdigest()
