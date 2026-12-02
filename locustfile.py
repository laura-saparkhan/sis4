"""
locustfile.py - SIS 4 workload model.

Workload (assumed - no real analytics exist for this toy shop):
    60 %  GET /items          browse the catalogue
    30 %  GET /items/[id]     open one product
    10 %  GET /search?q=...   search (the deliberately slow endpoint)
Think time: uniform 0.5-1.5 s (mean 1.0 s) between actions.

Run (interactive UI):
    locust -f locustfile.py --host http://127.0.0.1:8000
Run (headless, all load levels):
    python run_all.py
"""
import random

from locust import HttpUser, between, task

SEARCH_TERMS = ["phone", "laptop", "chair", "lamp", "book", "kettle"]


class ShopUser(HttpUser):
    wait_time = between(0.5, 1.5)

    @task(6)
    def list_items(self):
        self.client.get("/items", name="GET /items")

    @task(3)
    def view_item(self):
        item_id = random.randint(1, 1000)
        self.client.get(f"/items/{item_id}", name="GET /items/[id]")

    @task(1)
    def search(self):
        q = random.choice(SEARCH_TERMS)
        self.client.get(f"/search?q={q}", name="GET /search")
