from decimal import Decimal
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum
import models
import services
import os
import time
import logging
import json
import uuid
from fastapi import Request

VERBOSE = True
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

# --- LOGGING CONFIGURATION ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("airparcel")

@app.middleware("http")
async def structured_logging_middleware(request: Request, call_next):
    start_time = time.time()
    
    trace_id = request.headers.get("X-Amzn-Trace-Id") or str(uuid.uuid4())
    
    try:
        response = await call_next(request)
        status_code = response.status_code
    except Exception as e:
        status_code = 500
        logger.error(json.dumps({
            "event": "application_error",
            "trace_id": trace_id,
            "error": str(e)
        }))
        raise e

    process_time = time.time() - start_time
    latency_ms = round(process_time * 1000, 2)
    
    log_entry = {
        "level": "INFO",
        "trace_id": trace_id,           # Connects logs to X-Ray
        "path": request.url.path,       # e.g., /api/initiate-upload
        "method": request.method,       # GET, POST
        "status_code": status_code,     # 200, 404, 500
        "latency_ms": latency_ms,       # For Performance Monitoring
        "client_ip": request.client.host, # For Security/Rate Limiting
        "user_agent": request.headers.get("user-agent"),
        "performance_alert": "slow" if latency_ms > 1000 else "ok"
    }
    
    print(json.dumps(log_entry))
    
    return response

# --- ROUTES ---
@app.get("/")
def health_check():
    return {"status": "AirParcel Backend is Online"}

@app.post("/api/initiate-upload", response_model=models.UploadResponse)
def initiate_upload(request: models.UploadRequest):
    print("Calling initiate_upload")

    existing_code = services.db.find_code_by_hash(request.file_hash)
    
    if existing_code:
        print(f"[Idempotency] Duplicate upload detected. Returning existing code: {existing_code}")
        metadata = services.db.get_metadata(existing_code)
        # s3_url = services.storage.generate_presigned_upload_url(metadata['filename'])
        remaining_time = int(metadata['expires_at'] - Decimal(time.time()))
        
        return {
            "transfer_code": existing_code,
            "presigned_url": "N/A. File already uploaded to S3.",
            "expires_in": remaining_time,
            "status": "already_exists"
        }
    code = services.generate_transfer_code()
    expires_in = 1800
    expires_at = int(time.time() + expires_in)
    if (VERBOSE): print(f"EXPIRES_AT: {expires_at}")
    
    s3_url, file_key = services.storage.generate_presigned_upload_url(request.filename)
    
    metadata = {
        "filename": request.filename,
        "filesize": request.filesize,
        "s3_key": file_key,
        "file_hash": request.file_hash,
        "expires_at": expires_at
    }
    services.db.save_metadata(code, metadata)
    
    return {
        "transfer_code": code,
        "presigned_url": s3_url,
        "expires_in": expires_in,
        "status": "success"
    }

@app.post("/api/get-download-url")
def get_download_url(request: models.DownloadRequest):
    metadata = services.db.get_metadata(request.transfer_code)
    
    if not metadata:
        # This is where the rate limiter will eventually go
        raise HTTPException(status_code=404, detail="Code not found.")
    curr_time = int(time.time())
    if (curr_time > metadata["expires_at"]):
        raise HTTPException(status_code=404, detail="Code expired.")

    s3_url = services.storage.generate_presigned_download_url(filename=metadata["filename"], file_key=metadata['s3_key'])
    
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