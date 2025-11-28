import random
import uuid

# A small subset of words for the MVP. Should grab a library for a larger list.
WORD_LIST = [
    "RIVER", "PLANT", "BLUE", "SHOE", "TREE", "SKY", 
    "CLOUD", "MOON", "SUN", "STAR", "RED", "FAST"
]

def generate_transfer_code():
    """Generates a code like RIVER-PLANT-9"""
    w1 = random.choice(WORD_LIST)
    w2 = random.choice(WORD_LIST)
    num = random.randint(1, 99)
    return f"{w1}-{w2}-{num}"



# TODO: Replace these functions to generate an actual presigned url using Boto3
class MockStorageService:
    """
    Simulates AWS S3. 
    It returns fake URLs so the frontend can 'pretend' to upload.
    """
    def generate_presigned_upload_url(self, filename: str):
        return f"https://s3.amazonaws.com/fake-bucket/{filename}?signature=fake123"

    def generate_presigned_download_url(self, file_key: str):
        return f"https://s3.amazonaws.com/fake-bucket/{file_key}?signature=fakeDownload123"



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

# Singleton instances to be used by the app
storage = MockStorageService()
db = MockDatabase()