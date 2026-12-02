"""Storage Service for Report Photos with MinIO S3 and Local Filesystem Fallback.

Fulfills Master Spec §13.1, §8.3 and Docker Compose storage requirements.
"""
from __future__ import annotations

import io
import logging
import os
from typing import Any, Optional, Union
import uuid

from fastapi import UploadFile
from app.core.config import settings

logger = logging.getLogger(__name__)

try:
    from minio import Minio
    from minio.error import S3Error
    MINIO_LIB_AVAILABLE = True
except ImportError:
    Minio = None
    S3Error = Exception
    MINIO_LIB_AVAILABLE = False


class StorageService:
    """Manages file uploads to MinIO/S3 with automatic fallback to local directory."""

    def __init__(self):
        self.local_dir = os.path.abspath("uploads")
        os.makedirs(os.path.join(self.local_dir, "reports"), exist_ok=True)
        os.makedirs(os.path.join(self.local_dir, "resolutions"), exist_ok=True)

        self.minio_client: Optional[Any] = None
        self.use_minio = False

        if MINIO_LIB_AVAILABLE and getattr(settings, "MINIO_ENDPOINT", None):
            try:
                self.minio_client = Minio(
                    endpoint=settings.MINIO_ENDPOINT,
                    access_key=settings.MINIO_ACCESS_KEY,
                    secret_key=settings.MINIO_SECRET_KEY,
                    secure=getattr(settings, "MINIO_SECURE", False),
                )
                bucket = getattr(settings, "MINIO_BUCKET", "ain-el-minya")
                if not self.minio_client.bucket_exists(bucket):
                    self.minio_client.make_bucket(bucket)
                    policy = {
                        "Version": "2012-10-17",
                        "Statement": [{
                            "Effect": "Allow",
                            "Principal": "*",
                            "Action": ["s3:GetObject"],
                            "Resource": [f"arn:aws:s3:::{bucket}/*"]
                        }]
                    }
                    import json
                    self.minio_client.set_bucket_policy(bucket, json.dumps(policy))
                self.use_minio = True
                logger.info("StorageService connected to MinIO bucket '%s'", bucket)
            except Exception as e:
                logger.warning("MinIO unavailable (%s). Falling back to local storage at '%s'.", e, self.local_dir)
                self.use_minio = False

    async def upload_file(
        self,
        file_bytes: bytes,
        filename: str,
        content_type: str = "image/jpeg",
        folder: str = "reports",
    ) -> str:
        """Upload raw bytes to MinIO or local storage, returning public URL."""
        object_name = f"{folder}/{filename}"

        if self.use_minio and self.minio_client is not None:
            try:
                bucket = getattr(settings, "MINIO_BUCKET", "ain-el-minya")
                data_stream = io.BytesIO(file_bytes)
                self.minio_client.put_object(
                    bucket_name=bucket,
                    object_name=object_name,
                    data=data_stream,
                    length=len(file_bytes),
                    content_type=content_type,
                )
                public_host = getattr(settings, "MINIO_PUBLIC_ENDPOINT", None) or settings.MINIO_ENDPOINT
                secure = getattr(settings, "MINIO_SECURE", False)
                scheme = "https" if secure else "http"
                return f"{scheme}://{public_host}/{bucket}/{object_name}"
            except Exception as exc:
                logger.warning("MinIO put_object failed (%s). Storing to local disk.", exc)

        # Local storage fallback
        dest_folder = os.path.join(self.local_dir, folder)
        os.makedirs(dest_folder, exist_ok=True)
        dest_path = os.path.join(dest_folder, filename)
        with open(dest_path, "wb") as f:
            f.write(file_bytes)

        return f"/uploads/{folder}/{filename}"

    async def upload_report_photo(
        self,
        photo: UploadFile,
        user_id: Union[str, uuid.UUID],
        report_id: Optional[Union[str, uuid.UUID]] = None,
    ) -> str:
        """Upload report photo from FastAPI UploadFile."""
        content = await photo.read()
        await photo.seek(0)
        ext = os.path.splitext(photo.filename or ".jpg")[1] or ".jpg"
        unique_name = f"{report_id or uuid.uuid4().hex}{ext}"
        content_type = photo.content_type or "image/jpeg"
        return await self.upload_file(
            file_bytes=content,
            filename=unique_name,
            content_type=content_type,
            folder="reports",
        )

    async def get_file_bytes(self, file_path_or_url: str) -> bytes:
        """Fetch file bytes from local disk or MinIO."""
        if file_path_or_url.startswith("/uploads/"):
            rel_path = file_path_or_url[len("/uploads/"):]
            full_path = os.path.join(self.local_dir, rel_path)
            with open(full_path, "rb") as f:
                return f.read()

        bucket = getattr(settings, "MINIO_BUCKET", "ain-el-minya")
        if self.use_minio and self.minio_client is not None and bucket in file_path_or_url:
            object_name = file_path_or_url.split(f"/{bucket}/")[-1]
            response = self.minio_client.get_object(bucket, object_name)
            try:
                return response.read()
            finally:
                response.close()
                response.release_conn()

        raise FileNotFoundError(f"File not found: {file_path_or_url}")

    async def delete_file(self, file_path_or_url: str) -> bool:
        """Delete file from local disk or MinIO."""
        try:
            if file_path_or_url.startswith("/uploads/"):
                rel_path = file_path_or_url[len("/uploads/"):]
                full_path = os.path.join(self.local_dir, rel_path)
                if os.path.exists(full_path):
                    os.remove(full_path)
                    return True
            bucket = getattr(settings, "MINIO_BUCKET", "ain-el-minya")
            if self.use_minio and self.minio_client is not None and bucket in file_path_or_url:
                object_name = file_path_or_url.split(f"/{bucket}/")[-1]
                self.minio_client.remove_object(bucket, object_name)
                return True
        except Exception as e:
            logger.warning("Error deleting file %s: %s", file_path_or_url, e)
        return False


_storage_service: Optional[StorageService] = None


def get_storage_service() -> StorageService:
    """Singleton getter for StorageService."""
    global _storage_service
    if _storage_service is None:
        _storage_service = StorageService()
    return _storage_service
