# Cost and Reliability
AirParcel is serverless, using Lambda, API Gateway, S3, and DynamoDB.

We implemented a middleware Kill Switch. By setting the Lambda Environment Variable `EMERGENCY_SHUTDOWN` to true, the API immediately returns `503 Service Unavailable` without invoking backend logic or database costs. This serves as our ultimate cost-control circuit breaker.

## 1. Cost Model

Costs scale with usage, so understanding idle vs surge is key.

| Component       | Cost Drivers                     | Idle                               | Surge                                      | Notes                                                                 |
|-----------------|---------------------------------|-----------------------------------|-------------------------------------------|----------------------------------------------------------------------|
| **Lambda**      | Invocations, duration, memory    | $0 (almost free under free tier)  | Scales automatically; billed per 100ms   | Cold starts minimal for <128MB; concurrent invocations limited by quota |
| **API Gateway** | Requests, data transfer          | Low                               | Scales linearly with requests             | Can use throttling to cap max requests                                |
| **DynamoDB**    | Read/Write capacity, storage     | Minimal                           | High if many concurrent users             | Use **On-Demand Mode** for automatic scaling                           |
| **S3**          | Storage, GET/PUT requests        | Low                               | Moderate                                  | Pre-signed URLs limit direct public access, avoid unnecessary retrievals |

**Key Principles:**

- **Idle Costs:** Mostly storage (S3, DynamoDB). Lambda/API Gateway costs are near zero without traffic.  
- **Surge Costs:** Spikes in uploads/downloads can temporarily increase Lambda, DynamoDB, and S3 charges.  
- **Mitigation:** Auto-scaling DynamoDB (On-Demand), Lambda concurrency limits, and S3 lifecycle policies.


## 2. Back-Pressure & Kill Switches

To protect the system during traffic spikes or unexpected events:

### 2.1 Kill Switch
- **Trigger:** Environment variable `EMERGENCY_SHUTDOWN=true`  
- **Effect:** All `/api/` routes return **503 Service Unavailable**.  
- **Use Case:** Major cost spike, viral file events, or malicious traffic.  

### 2.2 Rate Limiting / Back-Pressure
- API Gateway throttling can cap requests per second (e.g., 100 req/sec).  
- Clients retry automatically using **idempotent file hash**, preventing duplicate uploads.  
- DynamoDB On-Demand mode handles sudden read/write spikes.  

### 2.3 Observability
- Latency (`latency_ms`) and request counts monitored via **CloudWatch Logs** and **Insights**.  
- **Performance alert** flag indicates slow requests (>1000ms).  


## 3. Incident Response Playbook

| Incident                          | Trigger                                      | Diagnosis Steps                                                                 | Mitigation                                                                                  | Expected Outcome                                               |
|----------------------------------|---------------------------------------------|-------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------|---------------------------------------------------------------|
| **Cost Spike / Budget Breach**    | AWS Budget alert > $10/day OR CloudWatch alarms firing continuously | 1. Check CloudWatch dashboard for high `latency_ms` spikes<br>2. Identify top `client_ip` counts for potential abuse | 1. Set `EMERGENCY_SHUTDOWN=true` in Lambda environment<br>2. Cap API Gateway requests if needed | API returns 503 immediately, costs drop to near zero          |
| **Viral File / DynamoDB Throttling** | CloudWatch: `ReadThrottledRequests > 50`  | 1. Check CloudWatch Insights for transfer codes causing high reads            | 1. Switch DynamoDB table to **On-Demand Mode**<br>2. Consider temporary caching for popular files | System scales automatically; 500 errors drop to 0%           |
| **Lambda Errors / API Failures**   | CloudWatch Lambda error rate > threshold   | 1. Inspect Lambda logs for exception stack traces<br>2. Check API Gateway integration logs | 1. Roll back to last known working Lambda deployment<br>2. Update code/fix bug and redeploy | System returns to healthy state; error rate returns to normal|
| **File Upload/Download Issues**   | User reports failed upload/download        | 1. Verify S3 bucket permissions and pre-signed URLs<br>2. Check client logs for hash mismatch | 1. Regenerate pre-signed URL<br>2. Fix bucket policy if necessary                         | Successful upload/download resumes                            |

**Notes:**
- All incidents are logged in **structured JSON logs** with `trace_id` to correlate events.  
- Post-incident, a **root cause analysis (RCA)** is recorded to improve system resiliency.  
- CloudWatch alarms and dashboards provide early warning for potential system failures.  


## 4. Summary (assisted with GPT)

- **Cost-efficient:** Idle cost is minimal; surge cost is managed via scaling and throttling.  
- **Safe & controllable:** Kill switches and rate limiting protect against runaway costs or viral traffic.  
- **Operable & observable:** Structured logging, CloudWatch dashboards, and incident playbooks ensure rapid detection, mitigation, and postmortem analysis.

