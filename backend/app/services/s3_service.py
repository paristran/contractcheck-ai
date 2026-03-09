"""
AWS S3 Service for file storage
"""
import hashlib
from typing import BinaryIO, Optional
from datetime import timedelta
import boto3
from botocore.exceptions import ClientError
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class S3Service:
    """Service for interacting with AWS S3"""
    
    def __init__(self):
        self.client = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION,
        )
        self.bucket = settings.AWS_S3_BUCKET
    
    def _generate_key(self, user_id: str, file_name: str) -> str:
        """Generate S3 key for file"""
        import uuid
        return f"contracts/{user_id}/{uuid.uuid4()}_{file_name}"
    
    async def upload_file(
        self,
        file: BinaryIO,
        user_id: str,
        file_name: str,
        content_type: str = "application/pdf",
    ) -> tuple[str, str]:
        """
        Upload a file to S3.
        Returns tuple of (file_url, file_hash)
        """
        key = self._generate_key(user_id, file_name)
        
        # Read file content and compute hash
        content = file.read()
        file_hash = hashlib.sha256(content).hexdigest()
        file.seek(0)  # Reset file pointer
        
        try:
            self.client.put_object(
                Bucket=self.bucket,
                Key=key,
                Body=content,
                ContentType=content_type,
                Metadata={
                    "user_id": user_id,
                    "original_filename": file_name,
                },
            )
            
            file_url = f"https://{self.bucket}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"
            
            logger.info(
                "file_uploaded_to_s3",
                key=key,
                file_hash=file_hash,
                user_id=user_id,
            )
            
            return file_url, file_hash
            
        except ClientError as e:
            logger.error("s3_upload_failed", error=str(e))
            raise Exception(f"Failed to upload file to S3: {e}")
    
    async def download_file(self, file_url: str) -> bytes:
        """Download a file from S3"""
        # Extract key from URL
        key = file_url.split(f"{self.bucket}.s3.{settings.AWS_REGION}.amazonaws.com/")[-1]
        
        try:
            response = self.client.get_object(Bucket=self.bucket, Key=key)
            return response["Body"].read()
        except ClientError as e:
            logger.error("s3_download_failed", key=key, error=str(e))
            raise Exception(f"Failed to download file from S3: {e}")
    
    def generate_presigned_url(
        self,
        key: str,
        expiration: int = 3600,
    ) -> str:
        """Generate a presigned URL for downloading"""
        try:
            url = self.client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket, "Key": key},
                ExpiresIn=expiration,
            )
            return url
        except ClientError as e:
            logger.error("presigned_url_failed", key=key, error=str(e))
            raise Exception(f"Failed to generate presigned URL: {e}")
    
    async def delete_file(self, file_url: str) -> bool:
        """Delete a file from S3"""
        key = file_url.split(f"{self.bucket}.s3.{settings.AWS_REGION}.amazonaws.com/")[-1]
        
        try:
            self.client.delete_object(Bucket=self.bucket, Key=key)
            logger.info("file_deleted_from_s3", key=key)
            return True
        except ClientError as e:
            logger.error("s3_delete_failed", key=key, error=str(e))
            return False


# Singleton instance
s3_service = S3Service()
