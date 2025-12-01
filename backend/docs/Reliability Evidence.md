Pretty cool stuff:

Max users 100 req/sec.

![alt text](dummy_chaos_test.png)

Idempotency Plan:

Network instability often causes clients to retry requests (a user double-clicking "Upload" or a frontend auto-retry on timeout). Without idempotency, these retries are treated as distinct requests, causing the backend to provision duplicate infrastructure: generating multiple transfer codes, writing redundant rows to DynamoDB, and granting multiple S3 upload tokens for the exact same file. This wastes storage costs and confuses the user.

We implement Idempotency using a client-side File Hash (SHA-256) as the idempotency key. Before initiating an upload, the client calculates the hash of the file and sends it with the request. The backend checks DynamoDB for an active (non-expired) transfer matching this hash. If found, the system returns the existing transfer code and pre-signed URL instead of creating new ones. This ensures that $N$ clicks result in $1$ resource allocation.