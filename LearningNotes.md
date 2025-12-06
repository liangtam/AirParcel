# AWS Infra Learning Notes
Keep in mind we had no prior knowledge on how to set up AWS at all. These notes are mainly for our own learning purposes.

Our AWS specific services: AWS Lambda, AWS API Gateway, S3, and DynamoDB.
Non-AWS specific tech: Python, FastAPI, HTML, CSS, JS

We constructed the FE and BE using the non-aws specific tech first because we were both more familiar with full-stack dev. Then, we proceeded to integrate with AWS infra.

## Quick AWS Notes
### Flow
- Create IAM role with S3, Dynamo, and Lambda permissions
    - **IAM role is generally safer** than IAM user because the former has no credentials associated with it.
- Deploy BE to Lambda
    - Package the code as ZIP file https://www.youtube.com/watch?v=dsH2QC6O3Gg
- Attach IAM role to the Lambda
- Create API gateway
- Deploy API gateway, FE calls the URLs API gateway gives

### Setting up Services
- Do it via the AWS console. AWS has pretty good documentation on quick set up tutorials :)

### Testing Your AWS Setup
To test your actual AWS infra
- Need to create an IAM user (don't use root user) and generate access key and secret key
- Do aws configure, enter those keys as prompted
- Then, your application should know to look at the config that'd be created, and hooray!

To simulate realistic AWS infra, but not necessarily your own
- Use LocalStack

We did not simulate and instead actually tested our infra.

### Best Practices
- Do NOT use root user for authentication!!! Create IAM users instead, e.g. for `aws configure`
- Use IAM roles over IAM users since it's safer and provides temporary access rather than long-term credentials

### S3 Gotchas
- Ensure your bucket has CORS configured so your frontend can make calls to the presigned urls for your S3 bucket >.<
- Ensure your expiry time for presigned-urls isn't set too high!
- S3 uses seconds, not milliseconds, for expiry

### DynamoDB Notes
- Create an index for attributes you frequently query on!
- You can set TTL based on an attribute in your table (e.g. in our case, `expires_at` table)

### Misc notes
- It is normal for your presigned url to have access key in it. Secret key is the risky thing

## Deployment Options
**Deploy BE to AWS**
1. Write AWS Lambda functions, set up API Gateway, no need for FastAPI. Create IAM role for S3 access.
    - **Pros**: Fast, everything in AWS. Safe IAM policy.
    - **Cons**: Relying heavily on AWS. More risk of cost.
2. **(CHOSEN)** Write FastAPI BE, map lambda functions to the FastAPI BE, set up API Gateway. Create IAM role.
    - **Pros**: Fast. Safe IAM policy. Already completed FastAPI BE because we weren't sure at that time how lambdas worked.
    - **Cons**: Slightly slower to map lambda to FastAPI (we map by using `magnum` in this case, which was super easy)
    - **Neither pro nor con**: Slightly more "diverse" infra.

**Deploy to Render or other free deployment sites**
3. Write FastAPI BE, deploy to render. Create IAM *user* for S3 access.
    - **Pros**: familiarty with render, free, no AWS Lambda or Gateway set up needed
    - **Cons**: Slow, no learning about AWS

We choose option 2 since our fastAPI was already written, and we get to learn how to use AWS.

We will deploy our frontend on S3 using static website hosting as well!

## Deployment Gotchas
- Make sure the main files are at root of zip
- ensure zip files include dependencies by **using docker**. Dont just download dependencies manually on your own on your machine and put it in zip. Docker must use lambda image to download the dependencies for it to work
- API gateway stagename appends the stage name to the API! e.g. if stage is dev, the path will be https://amazonmumojumo.com**/dev**/you-actual-defined-paths.
    - FastAPI reads the path as /dev/your-actual-defined-path, so it will say not found. In the deployed lambda function on aws, add `root_path="/dev"` to the fast api routing code!!

## Resources
- Get and Put S3 Boto3 guide https://jimbobbennett.dev/blogs/get-put-s3-boto/
- S3 Boto3 guide https://repost.aws/articles/ARG-kW2qz8S8WOK6iDH7v36A/generating-secure-s3-get-presigned-urls-with-the-aws-sdk-in-python
- IAM role vs user https://docs.aws.amazon.com/IAM/latest/UserGuide/id.html
- Creating IAM policy https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraMySQL.Integrating.Authorizing.IAM.S3CreatePolicy.html
- DynamoDB and Boto3 guide https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/programming-with-python.html
- https://www.programiz.com/python-programming/datetime/strftime
- Enable DynamoDB TTL https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/time-to-live-ttl-how-to.html 
- Change lambda handler https://docs.aws.amazon.com/lambda/latest/dg/python-handler.html
