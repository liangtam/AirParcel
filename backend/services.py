import random
import uuid
import boto3
from botocore.config import Config


# A small subset of words for the MVP. Should grab a library for a larger list.
WORD_LIST = [
    "RIVER", "PLANT", "BLUE", "SHOE", "TREE", "SKY", 
    "CLOUD", "MOON", "SUN", "STAR", "RED", "FAST"
]

region = 'ca-central-1'
s3_client = boto3.client(
            "s3",
            region_name = region,
            config=Config(signature_version="s3v4")
        )

def generate_transfer_code():
    """Generates a code like RIVER-PLANT-9"""
    w1 = random.choice(WORD_LIST)
    w2 = random.choice(WORD_LIST)
    num = random.randint(1, 99)
    return f"{w1}-{w2}-{num}"



# TODO: Replace these functions to generate an actual presigned url using Boto3
class StorageService:
    """
    Generates presigned url for upload.
    Expires in 30 minutes by default.
    """
    def generate_presigned_upload_url(self, filename: str, expiry:int =1800000):
        url = s3_client.generate_presigned_url(
            ClientMethod ="put_object",
            Params = {
                "Bucket": "airparcel-files",
                "Key": filename
            },
            ExpiresIn=expiry

        )
        print(f"URL: {url}")
        return url
    """
    Generates presigned url for download.
    Expires in 30 minutes by default.
    """
    def generate_presigned_download_url(self, filename: str, expiry:int =1800000):
        url = s3_client.generate_presigned_url(
            ClientMethod ="get_object",
            Params = {
                "Bucket": "airparcel-files",
                "Key": filename
            },
            ExpiresIn=expiry

        )
        return url



# TODO: Replace these functions to actually interface with DynamoDB
class MockDatabase:
    """
    Simulates DynamoDB using a simple in-memory dictionary.
    WARNING: Data is lost when the server restarts.
    """
    def __init__(self):
        self._db = {}

    def save_metadata(self, code, metadata):
        self._db[code] = metadata
        print(f"[DB] Saved: {code} -> {metadata}")

    def get_metadata(self, code):
        data = self._db.get(code)
        print(f"[DB] Retrieved: {code} -> {data}")
        return data
    
    def find_code_by_hash(self, target_hash: str):
        """
        Scans the DB for an existing, non-expired file with this hash.
        (Inefficient for Mock, but GSI-optimized in DynamoDB).
        """
        import time
        current_time = time.time()

        for code, data in self._db.items():
            if data.get('file_hash') == target_hash:
                expires_at = data.get('expires_at', 0)
                if expires_at > current_time:
                    return code
        return None

# Singleton instances to be used by the app
storage = StorageService()
db = MockDatabase()