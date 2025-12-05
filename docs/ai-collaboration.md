# AI Collaboration Notes
**Deployment options**
wip

**Decision**: Identity Management (Auth)

Prompt: "Should I implement AWS Cognito to force users to create accounts so I can enforce upload quotas?"

AI Output: The AI argued that forced login contradicts the "frictionless" value proposition of the app (as even AirDrop doesn't require a login). It proposed an Accountless model, using IP-based tracking for quotas and file hashes for abuse prevention.

Decision: DISCARD the accounts.

Reasoning: We completely discarded the User Account requirement to avoid the need to set up Cognito. The operational overhead of managing PII and the friction of a sign-up wall would have killed the product's core tenant of Instant Transfer.

**The Human-Readable Code** 

Prompt: "UUIDs are too hard for users to type on mobile. What is a secure but readable alternative?"

AI Output: Suggested the "Diceware" method (e.g. RIVER-PLANT-9), using easy to remember words and numbers to comprise the code. However, the AI flagged a critical risk: reducing the character set drastically lowers entropy, making the codes vulnerable to brute-force dictionary attacks.

Decision: MODIFY. Complete list of words found in `backend/services.py`

Reasoning: We accepted the Diceware format for the UX benefit but modified the architecture to include strict Rate Limiting. We traded Statistical Security for Architectural Security by blocking the attacker.


**Code Scaffolding**

Prompt: "Generate a Python Lambda function to connect to DynamoDB."

AI Output: Provided a standard boto3 script using the client interface. Found in `backend/main.py`

Decision: MODIFY.

Reasoning: The generated code lacked error handling and hard-coded the table name. We modified the code to use the resource interface, injected table names via Environment Variables, and wrapped interactions in try/except blocks for structured JSON logging.

