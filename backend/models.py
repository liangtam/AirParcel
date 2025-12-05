from pydantic import BaseModel
from typing import Optional

class UploadRequest(BaseModel):
    filename: str
    filesize: int
    content_type: str
    file_hash: str

class UploadResponse(BaseModel):
    transfer_code: str
    presigned_url: str
    expires_in: float
    status: str

class DownloadRequest(BaseModel):
    transfer_code: str

# class FileUploadMetadata():
#     filename: str
#     filesize: int
#     s3_key: str
#     file_hash: str
#     expires_at: int