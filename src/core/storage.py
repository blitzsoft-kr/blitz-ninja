import boto3
from django.conf import settings


class S3Client:
    """S3/MinIO client for file storage operations."""

    _client = None
    _presign_client = None

    @classmethod
    def get_client(cls):
        """Get or create boto3 S3 client for internal operations."""
        if cls._client is None:
            cls._client = boto3.client(
                "s3",
                endpoint_url=settings.S3_ENDPOINT_URL,
                aws_access_key_id=settings.S3_ACCESS_KEY,
                aws_secret_access_key=settings.S3_SECRET_KEY,
                region_name=settings.S3_REGION,
            )
        return cls._client

    @classmethod
    def get_presign_client(cls):
        """Get or create boto3 S3 client for presigned URLs (uses public endpoint)."""
        if cls._presign_client is None:
            endpoint = settings.S3_PRESIGN_ENDPOINT_URL or settings.S3_ENDPOINT_URL
            cls._presign_client = boto3.client(
                "s3",
                endpoint_url=endpoint,
                aws_access_key_id=settings.S3_ACCESS_KEY,
                aws_secret_access_key=settings.S3_SECRET_KEY,
                region_name=settings.S3_REGION,
            )
        return cls._presign_client

    @classmethod
    def generate_presigned_put_url(
        cls,
        object_key: str,
        content_type: str,
        expires_in: int = 3600,
    ) -> str:
        """Generate presigned URL for uploading a file."""
        return cls.get_presign_client().generate_presigned_url(
            "put_object",
            Params={
                "Bucket": settings.S3_BUCKET_NAME,
                "Key": object_key,
                "ContentType": content_type,
            },
            ExpiresIn=expires_in,
        )

    @classmethod
    def get_url(cls, object_key: str) -> str:
        """Get public URL or presigned GET URL."""
        if settings.S3_PUBLIC_URL:
            return f"{settings.S3_PUBLIC_URL}/{object_key}"
        return cls.generate_presigned_get_url(object_key)

    @classmethod
    def generate_presigned_get_url(
        cls,
        object_key: str,
        expires_in: int = 3600,
    ) -> str:
        """Generate presigned URL for downloading a file."""
        return cls.get_client().generate_presigned_url(
            "get_object",
            Params={
                "Bucket": settings.S3_BUCKET_NAME,
                "Key": object_key,
            },
            ExpiresIn=expires_in,
        )

    @classmethod
    def download_file(cls, object_key: str, local_path: str):
        """Download file from S3 to local path."""
        cls.get_client().download_file(
            settings.S3_BUCKET_NAME,
            object_key,
            local_path,
        )

    @classmethod
    def upload_file(cls, local_path: str, object_key: str, content_type: str):
        """Upload local file to S3."""
        cls.get_client().upload_file(
            local_path,
            settings.S3_BUCKET_NAME,
            object_key,
            ExtraArgs={"ContentType": content_type},
        )

    @classmethod
    def delete_object(cls, object_key: str):
        """Delete object from S3."""
        cls.get_client().delete_object(
            Bucket=settings.S3_BUCKET_NAME,
            Key=object_key,
        )
