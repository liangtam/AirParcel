import boto3
from botocore.client import Config

# Not used yet
class S3Client:
    def __init__(self, region = "ca-central-1"):
        self.s3_client = boto3.client(
            "s3",
            region_name = region,
            config=Config(signature_version="s3v4")
        )