import boto3
from app.config import settings

def r2_enabled() -> bool:
    return all([settings.r2_access_key, settings.r2_secret_key,
                settings.r2_bucket_name, settings.r2_endpoint_url])

def client():
    return boto3.client(
        "s3",
        endpoint_url=settings.r2_endpoint_url,
        aws_access_key_id=settings.r2_access_key,
        aws_secret_access_key=settings.r2_secret_key,
        region_name="auto",
    )

def upload_file(local_path: str, key: str):
    if not r2_enabled():
        return None
    client().upload_file(local_path, settings.r2_bucket_name, key)
    return key
