import json
from tempfile import SpooledTemporaryFile, TemporaryDirectory, TemporaryFile
from src.utils.enviroment import S3_BUCKET, ENVIRONMENT
from .boto import s3_client, s3_resource
import logging


def post_file_to_s3(file: SpooledTemporaryFile, location: str, file_name: str, content_type: str = None,
                    s3_bucket=None):
    s3_file_name = f"{ENVIRONMENT}/{location}/{file_name}"
    s3_bucket = s3_bucket or S3_BUCKET
    s3_client.upload_fileobj(
        file,
        s3_bucket,
        s3_file_name,
        ExtraArgs={
            'ACL': 'public-read',
            'ContentType': content_type
        }
    )

    return f"{s3_bucket}/{s3_file_name}"


def post_dict_data_to_s3(data: dict, location: str, file_name: str):
    with TemporaryDirectory() as dir:
        s3_file_name = f"backend-vn-website/{ENVIRONMENT}/{location}/{file_name}.json"

        s3_client.put_object(
            ACL='public-read',
            Body=json.dumps(data),
            Bucket=S3_BUCKET,
            Key=s3_file_name,
        )

        return f"{S3_BUCKET}/{s3_file_name}"


def exists(location: str, file_name: str):
    s3_file_name = f"{ENVIRONMENT}/{location}/{file_name}"
    obj = s3_resource.Object(S3_BUCKET, s3_file_name)

    try:
        obj.load()
        return True
    except Exception as e:
        logging.error(f"s3 exist {s3_file_name}: {e}")
        return False


def get_s3_download_link(location: str, file_name: str) -> str:
    s3_file_name = f"{ENVIRONMENT}/{location}/{file_name}"

    return s3_client.generate_presigned_url(
        "get_object", ExpiresIn=864e3,  # 10 day
        Params={
            "Bucket": S3_BUCKET,
            "Key": s3_file_name
        }
    )
