import boto3
from fastapi import Request
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
import pendulum

import string
import json
from datetime import datetime
from math import ceil
from random import getrandbits, choices
from typing import TypeVar, Type, Dict
from tempfile import TemporaryDirectory
from src.utils.enviroment import AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION, SQS_QUEUE_REGION, S3_BUCKET, SERVER_STAGE


session = boto3.Session(
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=AWS_REGION
)

s3_client = session.client('s3')
s3_resource = session.resource('s3')
sqs = boto3.client("sqs", region_name=SQS_QUEUE_REGION)

ModelType = TypeVar("ModelType", bound=BaseModel)

async def convert_body_to_dict(cls: Type[ModelType], body_form: Request) -> Dict:
    data = cls(**await body_form.form())
    crm_data = jsonable_encoder(data)
    return crm_data


def id_generator(prefix: str):
    return prefix + "".join(choices(string.ascii_uppercase + string.digits, k=9))


def gen_subcriber_id() -> str:
    _PREFIX = "DIRECT-"
    _bytes = (hex(ceil(datetime.utcnow().timestamp() * 1000))[2:] + hex(getrandbits(96))[2:])[:32]
    return f"{_PREFIX}{_bytes[:8]}-{_bytes[8:12]}-4{_bytes[13:16]}-{_bytes[16:19]}9-{_bytes[20:32]}"

def post_dict_data_to_s3(data: dict, file_name: str):
    since = pendulum.yesterday().subtract(days=0).to_date_string()
    
    with TemporaryDirectory() as dir:
        s3_file_name = f"backend-vn-website/{SERVER_STAGE}/{since}/{file_name}.json"

        s3_client.put_object(
            # ACL='public-read',
            Body=json.dumps(data).encode('utf-8'),
            Bucket=S3_BUCKET,
            Key=s3_file_name,
        )

        return f"{S3_BUCKET}/{s3_file_name}"