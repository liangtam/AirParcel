from pydantic import BaseModel
from typing import Optional

class UploadRequest(BaseModel):
    filename: str
    filesize: int
    content_type: str

class UploadResponse(BaseModel):
    transfer_code: str
    presigned_url: str
    expires_in: int

class DownloadRequest(BaseModel):
    transfer_code: str