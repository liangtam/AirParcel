# Running Locally
You will need to first run the backend, then the frontend.

## Download dependencies
You will need `Python` and `Node.js`.
Then, further install dependencies from `backend/requirements.txt`.

## Running the Backend
- First request for AWS IAM user credentials by dming @tingting33 on Discord. Things will not work without AWS authentication.
- Open command prompt. Run `aws configure`. Enter the credentials provided.
- `cd` into the `backend` folder
- run `python main.py `

## Running the frontend
On windows
- `cd` into the `frontend` folder
- run `.\run_local.ps1`

## Test data
Feel free to use the dummy text file in `test_data` folder to test upload and download!

## Testing Only the APIs Locally
- First request for AWS IAM user credentials by dming @tingting33 on Discord. The APIs will always fail without AWS authentication.
- Use Postman or Hoppscotch to try the APIs!
![image](https://github.students.cs.ubc.ca/user-attachments/assets/a3f78118-d962-41d8-a666-a371875aaf18)
---
# Dev deployment
## Testing the Dev Deployed APIs
- Use Postman or Hoppscotch! :)
- https://cbve0dgmh8.execute-api.ca-central-1.amazonaws.com/dev/
- https://cbve0dgmh8.execute-api.ca-central-1.amazonaws.com/dev/api/initiate-upload
- https://cbve0dgmh8.execute-api.ca-central-1.amazonaws.com/dev/api/get-download-url
![image](https://github.students.cs.ubc.ca/user-attachments/assets/78f33f78-a3c2-434d-9f8f-9ba355094289)

You can also, on the frontend code, change the api to either the local api or dev api.
```const LOCAL_API_URL = "http://127.0.0.1:8001/api";
const DEPLOYED_DEV_API_URL = "https://cbve0dgmh8.execute-api.ca-central-1.amazonaws.com/dev/api";

// CHANGE THIS TO BE DEV OR LOCAL :)
const API_URL = LOCAL_API_URL
```




