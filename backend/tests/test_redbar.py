import time
import services

def test_files_expire_after_ttl(client):
    code = "TEST-EXP-1"
    services.db.save_metadata(code, {"filename": "test.txt", "s3_key": "test_file_key", "expires_at": time.time() - 1}) # Expired 1 sec ago
    
    response = client.post("/api/get-download-url", json={"transfer_code": code})
    
    assert response.status_code == 404

def test_access_requires_valid_code(client):
    response = client.post("/api/get-download-url", json={"transfer_code": "INVALID-CODE-99"})
    
    assert response.status_code == 403


def test_rate_limit_enforcement(client):
    for _ in range(10):
        response = client.post("/api/get-download-url", json={"transfer_code": "GUESSING-1"})
    
    # The 11th request should be blocked
    last_response = client.post("/api/get-download-url", json={"transfer_code": "GUESSING-1"})
    
    assert last_response.status_code == 429