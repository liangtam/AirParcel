from locust import HttpUser, task, between
import random
import time

class AirParcelUser(HttpUser):
    wait_time = between(1, 3) 
    
    @task(3) 
    def upload_flow(self):
        headers = {"Chaos-Fail": "false"} 
        
        # Chaos injection: 10% chance to simulate a network drop
        if random.random() < 0.1:
            headers["Chaos-Fail"] = "true" 

        with self.client.post("/api/initiate-upload", 
                              json={"filename": "loadtest.dat", "filesize": 1024, "content_type": "text/plain"},
                              headers=headers, 
                              catch_response=True) as response:
            
            if response.status_code == 200:
                data = response.json()
                time.sleep(0.5) 
            elif headers["Chaos-Fail"] == "true" and response.status_code == 500:
                 response.success()

    @task(1) 
    def attempt_download(self):
        self.client.post("/api/get-download-url", json={"transfer_code": "RIVER-PLANT-9"})