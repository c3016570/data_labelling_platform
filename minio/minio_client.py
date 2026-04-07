import boto3
import uuid
import hashlib
from botocore.client import Config
from config import get_config

cfg = get_config()

# boto3 with MinIO endpoint (S3-compatible)

s3 = boto3.client(
    's3',
    endpoint_url = f"http://{cfg.MINIO_ENDPOINT}",
    aws_access_key_id = cfg.MINIO_ACCESS_KEY,
    aws_secret_access_key = cfg.MINIO_SECRET_KEY,
    config = Config(signature_version='s3v4'),
    region_name='us-east-1'                                    # MinIO ignores this bu boto3 requires it
)

def ensure_bucket():
    """Create bucket if it doesn't exist - call once at app startup."""
    try:
        s3.head_bucket(Bucket=cfg.MINIO_BUCKET)
    except Exception:
        s3.create_bucket(Bucket=cfg.MINIO_BUCKET)
        print(f"Created MinIO bucket: {cfg.MINIO_BUCKET}")

def upload_file(file_obj, original_filename):
    """Upload file to MinIO, return object name and md5 hash."""
    content = file_obj.read()
    file_hash = hashlib.md5(content).hexdigest()
    ext = original_filename.rsplit('.', 1)[-1] if '.' in original_filename else 'bin'
    obj_name = f"{uuid.uuid4()}.{ext}"

    s3.put_object(
        Bucket=cfg.MINIO_BUCKET,
        Key=obj_name,
        Body=content,
        ContentType=_content_type(original_filename)

    )
    return obj_name, file_hash

def get_file(obj_name):
    """Download file bytes from MinIO."""
    response =s3.get_object(Bucket=cfg.MINIO_BUCKET, Key=obj_name)
    return response['Body'].read()

def get_presigned_url(obj_name):
    """Generate a time-limited URL for browser preview."""
    return s3.generate_presigned_url(
        'get_object',
        Params={'Bucket': cfg.MINIO_BUCKET, 'KEY': obj_name},
        ExpiresIn = cfg.MINIO_URL_EXPIRY
    )

def delete_file(obj_name):
    """Remove a file from MinIO."""
    s3.delete_object(Bucket=cfg.MINIO_BUCKET, Key=obj_name)

def list_files():
    """List all objects in the bucket."""
    response = s3.list_objects_v2(Bucket=cfg.MINIO_BUCKET)
    return [obj['Key'] for obj in response.get('Contents', [])]
        
def _content_type(filename):
    ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    return {
        'jpg': 'image/jpeg', 'jpeg': 'image/jpeg',
        'png': 'image/png', 'gif': 'image/gif',
        'webp': 'image/webp', 'txt': 'text/plain',
        'csv': 'text/csv', 'json': 'application/json'
    }.get(ext, 'application/octet-stream')

