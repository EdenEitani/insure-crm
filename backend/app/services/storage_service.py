from minio import Minio
from minio.error import S3Error
from typing import BinaryIO
import uuid
from datetime import timedelta

from ..config import settings


class StorageService:
    """S3/MinIO storage service"""

    def __init__(self):
        # Parse endpoint URL
        endpoint = settings.s3_endpoint_url
        if endpoint:
            # Remove http:// or https://
            endpoint = endpoint.replace("http://", "").replace("https://", "")
            secure = settings.s3_endpoint_url.startswith("https://")
        else:
            # Production S3
            endpoint = f"s3.{settings.s3_region}.amazonaws.com"
            secure = True

        self.client = Minio(
            endpoint,
            access_key=settings.s3_access_key,
            secret_key=settings.s3_secret_key,
            secure=secure
        )
        self.bucket_name = settings.s3_bucket_name

        # Ensure bucket exists
        try:
            if not self.client.bucket_exists(self.bucket_name):
                self.client.make_bucket(self.bucket_name)
        except S3Error as e:
            print(f"Error creating bucket: {e}")

    def upload_file(
        self,
        file: BinaryIO,
        file_name: str,
        content_type: str,
        agency_id: uuid.UUID
    ) -> tuple[str, int]:
        """
        Upload a file to S3/MinIO

        Args:
            file: File object to upload
            file_name: Original filename
            content_type: MIME type
            agency_id: Agency ID for tenant isolation

        Returns:
            tuple: (s3_key, file_size_bytes)
        """
        # Generate unique file path
        file_id = uuid.uuid4()
        s3_key = f"agencies/{agency_id}/contracts/{file_id}/{file_name}"

        # Get file size
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Seek back to start

        # Upload file
        self.client.put_object(
            self.bucket_name,
            s3_key,
            file,
            file_size,
            content_type=content_type
        )

        return s3_key, file_size

    def get_download_url(self, s3_key: str, expires: timedelta = timedelta(hours=1)) -> str:
        """
        Generate a presigned URL for downloading a file

        Args:
            s3_key: S3 object key
            expires: URL expiration time

        Returns:
            str: Presigned URL
        """
        url = self.client.presigned_get_object(
            self.bucket_name,
            s3_key,
            expires=expires
        )
        return url

    def delete_file(self, s3_key: str):
        """Delete a file from storage"""
        try:
            self.client.remove_object(self.bucket_name, s3_key)
        except S3Error as e:
            print(f"Error deleting file: {e}")


# Global storage service instance
storage_service = StorageService()
