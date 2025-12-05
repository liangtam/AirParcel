from decimal import Decimal
import mimetypes
import random
import uuid
import boto3
from boto3.dynamodb.conditions import Key, Attr
from datetime import datetime
from botocore.config import Config

VERBOSE = True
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

dynamodb = boto3.resource('dynamodb', region_name=region)

def generate_transfer_code():
    """Generates a code like RIVER-PLANT-9"""
    w1 = random.choice(WORD_LIST)
    w2 = random.choice(WORD_LIST)
    num = random.randint(1, 99)
    return f"{w1}-{w2}-{num}"



# S3 implementation
class StorageService:
    """
    Generates presigned url for upload.
    Expires in 30 minutes by default.
    """
    def generate_presigned_upload_url(self, filename: str, expiry:int=1800):
        now = datetime.now()
        curr_time_str = now.strftime("%m%d%Y%H%M%S") # to ensure no file overwrites for files with same name
        file_key = filename + "_" + curr_time_str
        url = s3_client.generate_presigned_url(
            ClientMethod ="put_object",
            Params = {
                "Bucket": "airparcel-files",
                "Key": file_key
            },
            ExpiresIn=expiry

        )
        print(f"URL: {url}")
        return url, file_key
    """
    Generates presigned url for download.
    Expires in 30 minutes by default.
    """
    def generate_presigned_download_url(self, filename:str, file_key: str, expiry:int=1800):
        url = s3_client.generate_presigned_url(
            ClientMethod ="get_object",
            Params = {
                "Bucket": "airparcel-files",
                "Key": file_key,
                # "ResponseContentType": "application/octet-stream"
                "ResponseContentDisposition": f'attachment; filename="{filename}"'
            },
            ExpiresIn=expiry
        )
        return url


# Dynamo implementation
class DatabaseService:
    def __init__(self, tableName='CodeAndFile'):
        self.table= dynamodb.Table(tableName)


    def save_metadata(self, code, metadata):
        self.table.put_item(
            Item={
                "transfer_code": code,
                "filename": metadata['filename'],
                "filesize": metadata['filesize'],
                "s3_key": metadata['s3_key'],
                "file_hash": metadata['file_hash'],
                "expires_at": metadata['expires_at']
            }
        )
        print(f"[DB] Saved: {code} -> {metadata}")

    def get_metadata(self, code):
        if (VERBOSE): print(f"get_metadata arg: {code}")
        response = self.table.query(
            KeyConditionExpression=Key('transfer_code').eq(code)
        )
        if (VERBOSE): print(f"get_metadata RESPONSE: {response}")
        items = response['Items']
        metadata = None 
        if (len(items) == 1):
            item = items[0]
            metadata = {
                "filename": item['filename'],
                "filesize": item['filesize'],
                "s3_key": item['s3_key'],
                "file_hash": item['file_hash'],
                "expires_at": item['expires_at']
            }
        print(f"[DB] Retrieved: {code} -> {metadata}")

        return metadata
        pass
    
    def find_code_by_hash(self, target_hash: str):
        """
        Scans the DB for an existing, non-expired file with this hash.
        (Inefficient for Mock, but GSI-optimized in DynamoDB).
        """
        import time
        current_time = int(time.time())

        # for code, data in self._db.items():
        #     if data.get('file_hash') == target_hash:
        #         expires_at = data.get('expires_at', 0)
        #         if expires_at > current_time:
        #             return code
        response = self.table.scan(
            FilterExpression=Attr('file_hash').eq(target_hash) & Attr('expires_at').gt(current_time)
        )
        if (VERBOSE): print(f"find_code_by_hash: found response {response}")
        items = response['Items']
        if (len(items) > 0):
            return items[0]["transfer_code"]
        pass

# Singleton instances to be used by the app
storage = StorageService()
db = DatabaseService(tableName='CodeAndFile')