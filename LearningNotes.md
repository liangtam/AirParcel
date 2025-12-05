# AWS Infra Learning Notes
Keep in mind we had no prior knowledge on how to set up AWS at all. These notes are mainly for our own learning purposes.

Our AWS specific services: AWS Lambda, AWS API Gateway, S3, and DynamoDB.
Non-AWS specific tech: Python, FastAPI, HTML, CSS, JS

We constructed the FE and BE using the non-aws specific tech first because we were both more familiar with full-stack dev. Then, we proceeded to integrate with AWS infra.

## Quick AWS Notes
### Flow
- Create IAM role with S3, Dynamo, and Lambda permissions
    - IAM role is generally safer than IAM user because the former has no credentials associated with it.
- Deploy BE to Lambda
    - Package the code as ZIP file https://www.youtube.com/watch?v=dsH2QC6O3Gg
- Attach IAM role to the Lambda
- Create API gateway
- Deploy API gateway, FE calls the URLs API gateway gives

### S3
- Ensure your bucket has CORS configured so your frontend can make calls to the presigned urls for your S3 bucket >.<

## Deployment Options
**Deploy BE to AWS**
1. Write AWS Lambda functions, set up API Gateway, no need for FastAPI. Create IAM role for S3 access.
    - **Pros**: Fast, everything in AWS. Safe IAM policy.
    - **Cons**: Relying heavily on AWS. More risk of cost.
2. **(CHOSEN)** Write FastAPI BE, map lambda functions to the FastAPI BE, set up API Gateway. Create IAM role.
    - **Pros**: Fast. Safe IAM policy. Already completed FastAPI BE because we weren't sure at that time how lambdas worked.
    - **Cons**: Slightly slower to map lambda to FastAPI.
    - **Neither pro nor con**: Slightly more "diverse" infra.

**Deploy to Render or other free deployment sites**
3. Write FastAPI BE, deploy to render. Create IAM *user* for S3 access.
    - **Pros**: familiarty with render, free, no AWS Lambda or Gateway set up needed
    - **Cons**: Slow, no learning about AWS

We choose option 2 since our fastAPI was already written, and we get to learn how to use AWS.

# Resources
- https://repost.aws/articles/ARG-kW2qz8S8WOK6iDH7v36A/generating-secure-s3-get-presigned-urls-with-the-aws-sdk-in-python
- IAM role vs user https://docs.aws.amazon.com/IAM/latest/UserGuide/id.html
- Creating IAM policy https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraMySQL.Integrating.Authorizing.IAM.S3CreatePolicy.html