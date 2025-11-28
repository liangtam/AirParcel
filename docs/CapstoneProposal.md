# Capstone Pitch Report Template (2 Pages)

## 1. Core Pitch Idea

**Problem:** Transferring files between my personal devices (e.g. phone to laptop) is often a head-ache inducing process. Typically, I use email or messaging apps like Discord which is often slow, multi-stepped, impose restrictive file size limits, and often result in unwanted compression. Existing ecosystem-locked solutions like Apple's Airdrop work well, but do not generalize to users across platforms. 

**Solution:** A cross-platform web-based service for easy and instant file transfer. The service will allow users to upload a file from one device and receive a simple easy to type, short-lived code to instantly download that same uncompressed file on another device. All files are automatically deleted after a short period of time, to maintain privacy and reducing storage costs. 

**Monetization:** The service operates on a freemium model. A free tier with file transfer limits, advertisements, and a fixed quota. Offer paid tiers that increase file transfer limits, wider file support types, no advertisements, and offer larger quotas with storage options. 

## 2. Problem & Stakeholders
- **Scenario Summary:** Alex is a freelance graphic designer who often needs to move mockups and assets between their Windows desktop, MacBook Pro, and Android phone. To get a photo from their phone to their PC, Alex's current workflow involves opening Gmail, attaching the file, sending it to themself, then opening their PC, logging into Gmail, and downloading the attachment. The process is slow and cluttered. For a video file, they use Discord (Nitro) to share and store mockups to share with clients, but notice the quality is visibly degraded due to compression. This daily friction slows down their creative process. As Alex is a resident of Canada, their data is subject to PIPEDA (Personal Information Protection and Electronic Documents Act), creating a jurisdictional constraint where data residency and privacy are key concerns.
- **Primary Stakeholders:** 
    - Users: Individuals like students, designers, developers, and general users who want to share files across devices with different operating systems. 

- **The Empty Chair:**
    - Enterprises who may have strict data policies that forbid the use of third-party transfer tools. Perhaps creating a service dedicated to business use could help address this concern. 
    - Government and Regulators who may be concerned about data use and file contents being transferred via this service. Ensure compliance with data laws and content sharing rules. 
- **Pain Points:**
    - Inconvenient: Current transfer methods are multi-stepped and take a lot of time to upload and locate the files to download. 
    - Low Quality: Automatic compression reduces file quality. 
    - Incompatibilities: Existing tools often have platform incompatibilities or Network Limitations. 

- **Goals:**
    - Convenience: Provide a clean and simple user interface where people can upload then download their file quickly and intuitively. 
    - Quick: File transfer is quick and near-instant from the perspective of the user. 
    - Perfect Transfer: Preserve the original file quality and integrity. 
    - Cross Compatibility: Web app that works across all modern platforms.
    - Secure: Ensure user privacy through end-to-end encryption and temporary storage. 

## 3. Architecture Snapshot
We will use a serverless approach to ensure scalability and low operation overheads. 

- **Front End:** The user accesses a static website hosted in an S3 bucket and delivered globally via Amazon CloudFront for quicker response times and HTTPS security.
- **Upon Upload Request:** The frontend makes a request to Amazon API Gateway, which routes to an `initiate-upload` AWS Lambda function.
- **Backend Logic:** The Lambda function generates a unique transfer code (e.g., BLUE-SHOE-4), writes metadata (filename, code, expiration time) to a DynamoDB table, and generates a secure, short-lived S3 pre-signed URL for uploading.
- **Direct File Upload:** The pre-signed URL is returned to the browser, which then uploads the file directly to a private S3 bucket. This is a major trust boundary, since the file does not pass through our Lambda functions to be more efficient and save on costs, we must ensure that the pre-signed URL is used as intended. 
- **Download:** On a second device, the user enters the transfer code. This calls a `get-download-url` Lambda function via API Gateway, which validates the code against DynamoDB and generates a pre-signed URL for the download, which the browser uses to initiate a download.
- **Automatic Deletion:** The S3 bucket is configured with a Lifecycle Policy to automatically and permanently delete objects 30 minutes after creation, ensuring ephemeral storage which promotes security and saves on storage costs. 
- **Trade-offs:**
    - **Cost:** Our serverless model means we only pay for usage that we need, cutting down on overhead costs of containerized approaches. Data egress during retrieval from S3 will be a primary cost driver and so selecting the correct S3 bucket type and balancing costs against retrieval speed is an important decision. S3 item lifetimes are a trade-off between data availability and costs/security. Longer storage lifetimes offer flexibility for the user at increased storage costs.
    - **Security** A direct file upload approach where users are granted pre-signed keys to upload files to our S3 containers directly allows us to bypass sending large files through our Lambda layer, which is slow and expensive. However it increases the need for strong security to protect our S3 containers, which requires strict permissions to prevent malicious users from abusing these pre-signed keys. 
    - **Ethics vs. Feasibility:** Preventing the transfer of illegal or malicious content is a major ethical concern. Robust scanning of file content is out of scope for this project, and so we will implement file-type validation as a trade-off.
    - **Reliability:** Our service is entirely dependent on the reliability of AWS. A regional outage in our deployment region (e.g., ca-central-1) would result in downtime for our users.
## 4. Clause -> Control -> Test
| Clause (Promise) | Control (Implementation) | Test (Red Bar) |
| --- | --- | --- |
| Files are temporary and automatically deleted after 30 minutes. | An S3 Lifecycle Policy is configured on the storage bucket to expire all objects after 30 minutes. | Write an integration test that uploads a file, waits 31 minutes, and then asserts that an attempt to retrieve the object's metadata returns a `404 Not Found error`. |
| A user's file can only be accessed with its unique transfer code. | The S3 storage bucket is set to private. All access is brokered by a Lambda function that generates short-lived, single-use S3 pre-signed URLs only after validating a correct transfer code. | Write a test that attempts to access an object's URL directly without a valid signature that has been pre-signed, and assert that it receives a `403 Forbidden error`. |
| The service is cost effective by implementing strict controls on user tiers. | Validate metadata like file size and daily quota consumed. | Write a test that attempts to upload a file that exceeds the file size limit for a tier. Write another test that uploads data until the daily quota is exceeded. Both tests should return `403 Forbidden error`.|

## 5. AI / Automation Usage Plan
- I plan to use AI as a reference tool to double check my architectural decisions and for code scaffolding. AI knows much more about me than deploying code to production, and so it's knowledge will be invaluable to build real world scalable and deployable  architecture.  Automation can be used to enforce a CI/CD pipeline to automatically run our tests and deploy code to AWS. 
- Failure Mode: Service Outage. Whether its an outage due to a cost spike, an outage in S3 or Lambda in our primary region, or an outage due to a bug.
    - Mitigation: For the capstone project, our primary mitigation is monitoring and transparency. We will use CloudWatch Alarms to detect service failures and would communicate downtime to users via a simple status page or a message on our main site.
- External User Facing Documentation:
    - FAQ Page: A simple page on the website answering questions like "Is this secure?", "How long are files stored?", and "What is the max file size?".    
    - Privacy Policy & Acceptable Use Policy: A clear and concise Privacy Policy on data usage and storage and Acceptable Use Policy to build trust and set legal boundaries.

## 6. Risks & Failures & Mitigations
- Risk 1 (Security): Unauthorized access to S3 Bucket
    - Mitigation: Because we allow the front end to upload directly to our S3 bucket to save on costs, it will be configured to block all public access. All interactions will be brokered via Lambda functions with narrowly defined IAM roles (Principle of Least Privilege). Access to files is granted exclusively through short lived pre-signed URLs.
    - Evidence: We must verify successful completion of the security test outlined in the Clause → Control → Test table such as verifying a 403 Forbidden on direct access, or if the signed URL is attempted to be used for other purposes.
- Risk 2 (Ethical/Legal): Service used for illegal or malicious activity (e.g. piracy, malware distribution)
    - Mitigation: While full content scanning is out of scope, the backend should reject high-risk extensions.  A clear "Acceptable Use Policy" will be displayed to the user before they can use the tool. 
    - Evidence: A test that attempts to upload some disallowed file type and asserts that the API returns a 400 Bad Request error with a clear response.
- Risk 3 (Operational): Cost spikes due to high data egress
    - We will implement strict daily limitations on the free tier. File sizes can be checked by the Lambda before generating the upload URL. AWS Budgets will be configured with alerts to notify us when spending approaches a predefined threshold. API Gateway throttling will prevent resource exhausting attacks.
    - Evidence: Successful completion of the file size and quota size tests outlined in the Clause → Control → Test table.
