Pretty cool stuff:

Max users 100 req/sec.

![alt text](dummy_chaos_test.png)

## Idempotency Plan:

Network instability often causes clients to retry requests (a user double-clicking "Upload" or a frontend auto-retry on timeout). Without idempotency, these retries are treated as distinct requests, causing the backend to provision duplicate infrastructure: generating multiple transfer codes, writing redundant rows to DynamoDB, and granting multiple S3 upload tokens for the exact same file. This wastes storage costs and confuses the user.

We implement Idempotency using a client-side File Hash (SHA-256) as the idempotency key. Before initiating an upload, the client calculates the hash of the file and sends it with the request. The backend checks DynamoDB for an active (non-expired) transfer matching this hash. If found, the system returns the existing transfer code and pre-signed URL instead of creating new ones. This ensures that $N$ clicks result in $1$ resource allocation.

## Alert Configuration: 

The primary goal of our logging strategy is Observability to be able to calculate our Service Level Objects (SLOs) and for error analysis. 

Configuration: We implemented a Structured JSON Logging middleware where our application emits formatted JSON objects every time our lambda is called. It contains important fields defined in `main.py`: `trace_id`, `client_ip`, `latency_ms`, `http_method`, and `status_code` that can be ingested by Amazon CloudWatch Logs. Because the logs are structured JSON, we utilize CloudWatch Logs Insights to run SQL-like queries to instantly visualize if we are hitting our SLO's without needing third-party tools.

## Disaster Recovery:

**Incident A**: Cost Spikes, Denial of Wallet 

- **Trigger**: AWS Budget Alert > $10/day OR Rate Limit alarms firing continuously.

 - **Diagnosis**:

    1. Check CloudWatch Dashboard for latency_ms spikes.
    
    2. Check client_ip counts in CloudWatch Insights to identify a single attacker.

- **Mitigation**:

    1. Log into AWS Lambda Console → AirParcel-Backend.

    2. Configuration → Environment Variables.

    3. Set EMERGENCY_SHUTDOWN = true.

- **Expected Result**: API returns 503 Service Unavailable immediately. Costs drop to near-zero.

**Incident B**: Viral File, DynamoDB Throttling

- **Scenario**: A user shares a file that goes viral on Twitter. 10,000 users try to download it simultaneously.

- **Trigger**: CloudWatch Alarm: DynamoDB ReadThrottledRequests > 50. Users report `500 Internal Server Error`.

    Diagnosis: The free tier of DynamoDB is overwhelmed due to our provisioned limits.

- **Mitigation**:

    1. Scale Up and log into AWS DynamoDB Console → Tables → AirParcelMetadata.

    2. Action: Switch from "Provisioned" to Auto-scaling "On-Demand".

- **Expected Result**: AWS immediately allocates more power to Dynamo DB. Error rates drop to 0%. Cost per request increases slightly, but availability is maintained. Manually lower permissions after incident, consider swapping infrastructure permanently to demand based. 

