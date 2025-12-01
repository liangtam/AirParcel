from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum
import models
import services
import os
import time
from fastapi import Request

app = FastAPI()

# --- CORS SETUP ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # TODO: In prod, lock this down to a CloudFront URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def kill_switch_middleware(request: Request, call_next):
    if os.environ.get("EMERGENCY_SHUTDOWN") == "true":
        if "/api/" in request.url.path:
            return {
                "status_code": 503, 
                "content": {"detail": "Service is temporarily paused for maintenance."}
            }
    
    response = await call_next(request)
    return response

# --- ROUTES ---
@app.get("/")
def health_check():
    return {"status": "AirParcel Backend is Online"}

@app.post("/api/initiate-upload", response_model=models.UploadResponse)
def initiate_upload(request: models.UploadRequest):

    existing_code = services.db.find_code_by_hash(request.file_hash)
    
    if existing_code:
        print(f"[Idempotency] Duplicate upload detected. Returning existing code: {existing_code}")
        metadata = services.db.get_metadata(existing_code)
        s3_url = services.storage.generate_presigned_upload_url(metadata['filename'])
        remaining_time = int(metadata['expires_at'] - time.time())
        
        return {
            "transfer_code": existing_code,
            "presigned_url": s3_url,
            "expires_in": remaining_time
        }
    code = services.generate_transfer_code()
    expires_in = 1800
    expires_at = time.time() + expires_in
    
    s3_url = services.storage.generate_presigned_upload_url(request.filename)
    
    metadata = {
        "filename": request.filename,
        "filesize": request.filesize,
        "s3_key": request.filename,
        "file_hash": request.file_hash,
        "expires_at": expires_at
    }
    services.db.save_metadata(code, metadata)
    
    return {
        "transfer_code": code,
        "presigned_url": s3_url,
        "expires_in": expires_in
    }

@app.post("/api/get-download-url")
def get_download_url(request: models.DownloadRequest):
    metadata = services.db.get_metadata(request.transfer_code)
    
    if not metadata:
        # This is where the rate limiter will eventually go
        raise HTTPException(status_code=404, detail="Code not found or expired")
        
    s3_url = services.storage.generate_presigned_download_url(metadata['s3_key'])
    
    return {
        "download_url": s3_url,
        "filename": metadata['filename']
    }

# --- AWS Mangum ADAPTER ---
handler = Mangum(app)

# --- LOCAL DEV START ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)