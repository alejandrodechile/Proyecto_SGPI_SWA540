
from locust import HttpUser, between, task


class SGPIUser(HttpUser):
    wait_time = between(0.1, 0.5)
    @task
    def list_incidents(self):
        self.client.get("/incidents?skip=0&limit=100", name="GET /incidents")
