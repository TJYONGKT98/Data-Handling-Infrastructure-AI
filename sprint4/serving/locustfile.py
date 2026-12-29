"""Load test for the mortgage arrears forecasting API (Sprint 4)."""
import json
import os
import random
from pathlib import Path

from locust import HttpUser, constant, task

BODIES = json.loads((Path(__file__).parent / "bodies.json").read_text())
BATCH = int(os.getenv("BATCH", "1"))          # 1 = /predict; >1 = /predict/batch with that many requests


class ForecastClient(HttpUser):
    wait_time = constant(0)                   # no think time: maximum pressure

    @task
    def forecast(self):
        if BATCH == 1:
            self.client.post("/predict", json=random.choice(BODIES), name="/predict")
        else:
            self.client.post("/predict/batch", json={"requests": random.choices(BODIES, k=BATCH)},
                             name=f"/predict/batch[{BATCH}]")
