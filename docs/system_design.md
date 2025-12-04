## Archetecture

### Data Flow

1. **Client**: A static Single Page Application hosted on Amazon S3 and distributed globally via Amazon CloudFront (restricted to Canadian IPs).

2. Orchestration: The client sends metadata (filename, size, hash) to Amazon API Gateway, which triggers the initiate-upload Lambda function.

3. State Management: The Lambda validates the file and stores the transfer state (Code ↔ S3 Key mapping) in Amazon DynamoDB.

4. Data Plane: Instead of proxying heavy files through our application layer, the Lambda generates an S3 Pre-signed URL. The client uses this URL to upload/download the file directly to the private S3 bucket.

5. Lifecycle: An S3 Lifecycle Policy automatically deletes objects 30 minutes after creation, ensuring the "ephemeral" promise is enforced at the infrastructure level.

![alt text](ProjectCapstonecpsc436Architecture.drawio.png)


## API Schema Documentation:

### Endpoint: Initiate Upload
POST `/api/initiate-upload`: Generates a transfer code and a slot in the storage bucket.

**Request Body**:

| Field | Type | Description | 
| :--- | :--- | :--- | 
| filename | string | Original name of the file (for display only). | 
| filesize | integer | Size in bytes. Used for quota validation. |
| content_type | string | MIME type (e.g. image/png). | 
| file_hash | string | Idempotency Key. SHA-256 hash of the file content. |

Response (200 OK): 

| Field | Type | Description | 
| :--- | :--- | :--- |
| transfer_code | string | The human-readable code (e.g. RED-FOX-5). | 
| presigned_url | string | The AWS S3 URL to perform a PUT request against. |
 | expires_in | integer | Seconds until the code becomes invalid. |

 **Error Responses**:

413 Payload Too Large: Payload exceeds size limits set by the free tier or upload quota.



### Endpoint: Get Download URL
POST `/api/get-download-url` Exchanges a transfer code for a temporary access link to downloadable content.

Request Body: 
| Field | Type | Description | 
| :--- | :--- | :--- | 
| transfer_code | string | The code provided by the sender. |

Response (200 OK): 
| Field | Type | Description | 
| :--- | :--- | :--- |
 | download_url | string | The AWS S3 URL to perform a GET request against. | 
 | filename | string | The original filename to save as. |

**Error Responses**:

404 Not Found: Code does not exist or has expired.

429 Too Many Requests: IP address is temporarily blocked due to excessive guessing.
## Architectural Decision Records

### ADR 001: Use of S3 Pre-signed URLs for Data Transfer

**Context:**
We need to transfer files up to 1GB. AWS Lambda has a strict payload limit of 6MB and charges based on execution duration. Passing file uploads through Lambda would crash on large files and be expensive for valid files.

**Decision:**
We will use **S3 Pre-signed URLs**. The Lambda function will only handle authentication and metadata, returning a temporary, cryptographically signed URL that the frontend uses to upload/download directly to S3.

**Results:**
* **Positive:** Zero Lambda cost for the actual data transfer. Removes the 6MB file size limit.
* **Negative:** We lose the ability to inspect the file content in real-time within the request stream.

### ADR 002: Human-Readable Codes vs UUIDs

**Context:**
Users need to transcribe a code from a phone to a laptop. Standard UUIDs (e.g. `4f1a2b3c...`) are error-prone and frustrating to type.

**Decision**
We will use a **Word-Word-Number** format (e.g. `RIVER-PLANT-9`).

**Consequences:**
* **Positive:** drastically improves usability and speed of transfer.
* **Negative:** Reduces search space, making brute-force attacks easier compared to UUIDs.
* **Mitigation:** We must implement strict rate-limiting on the download endpoint to prevent dictionary attacks.

## The Trust Model

### Trust Boundaries:

**Untrusted**: The User Client and the Public Internet. We assume all inputs (File Name, File Size, Hash) sent to the API are potentially malicious.

**The Trust Boundary**: The API Gateway + Lambda Layer act as a gatekeeper. No entity can read/write to the S3 Bucket without a "Key" (Pre-signed URL) minted by this layer.

**Trusted**: S3 and DynamoDB. We secure and trust AWS IAM to prevent external access to these resources.

### Data Privacy Strategy:

**Encryption in Transit**: Enforced via TLS on CloudFront and API Gateway.

**Encryption at Rest**: S3 Server-Side Encryption.

**Opacity**: The backend stores file metadata (name, hash) but does not process the content. The content flows directly from User A to S3 to User B.

