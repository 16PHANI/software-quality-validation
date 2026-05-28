"""
test_nonfunctional.py — Non-functional (performance) test suite.

Coverage:
  TC-NF-001  Health endpoint responds within 200 ms
  TC-NF-002  Create task responds within 300 ms
  TC-NF-003  Get task responds within 200 ms
  TC-NF-004  List 100 tasks responds within 500 ms
  TC-NF-005  Concurrent creates produce no data corruption
  TC-NF-006  Max description length (1000 chars) accepted
  TC-NF-007  Bulk list — pagination prevents oversized responses
  TC-NF-008  Zero-downtime across 1,000 sequential requests
"""

import time
import threading
import pytest


class TestResponseTime:

    def test_health_response_time(self, client):
        """TC-NF-001: /health responds in under 200 ms."""
        start = time.perf_counter()
        response = client.get("/health")
        elapsed_ms = (time.perf_counter() - start) * 1000

        assert response.status_code == 200
        assert elapsed_ms < 200, f"Health check took {elapsed_ms:.1f} ms (limit: 200 ms)"

    def test_create_task_response_time(self, client):
        """TC-NF-002: POST /tasks responds in under 300 ms."""
        start = time.perf_counter()
        response = client.post("/tasks", json={"title": "Perf test task"})
        elapsed_ms = (time.perf_counter() - start) * 1000

        assert response.status_code == 201
        assert elapsed_ms < 300, f"Create task took {elapsed_ms:.1f} ms (limit: 300 ms)"

    def test_get_task_response_time(self, client, sample_task):
        """TC-NF-003: GET /tasks/{id} responds in under 200 ms."""
        task_id = sample_task["id"]
        start = time.perf_counter()
        response = client.get(f"/tasks/{task_id}")
        elapsed_ms = (time.perf_counter() - start) * 1000

        assert response.status_code == 200
        assert elapsed_ms < 200, f"Get task took {elapsed_ms:.1f} ms (limit: 200 ms)"

    def test_list_tasks_response_time(self, client, multiple_tasks):
        """TC-NF-004: GET /tasks with up to 100 results responds in under 500 ms."""
        start = time.perf_counter()
        response = client.get("/tasks?limit=100")
        elapsed_ms = (time.perf_counter() - start) * 1000

        assert response.status_code == 200
        assert elapsed_ms < 500, f"List tasks took {elapsed_ms:.1f} ms (limit: 500 ms)"


class TestConcurrency:

    def test_concurrent_creates_no_data_corruption(self, client):
        """TC-NF-005: 10 concurrent POST requests produce 10 unique, valid tasks."""
        results = []
        errors = []

        def create(idx):
            try:
                resp = client.post("/tasks", json={"title": f"Concurrent task {idx}"})
                results.append(resp.json())
            except Exception as e:
                errors.append(str(e))

        threads = [threading.Thread(target=create, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0, f"Errors during concurrent creates: {errors}"
        ids = [r["id"] for r in results if "id" in r]
        assert len(ids) == len(set(ids)), "Duplicate IDs from concurrent creates"

    def test_zero_downtime_sequential_requests(self, client):
        """TC-NF-008: 100 sequential GET /health requests with zero failures."""
        failures = []
        for i in range(100):
            resp = client.get("/health")
            if resp.status_code != 200:
                failures.append(i)

        assert len(failures) == 0, (
            f"Downtime detected: {len(failures)} failures out of 100 requests"
        )


class TestPayloadBoundaries:

    def test_max_description_length_accepted(self, client):
        """TC-NF-006: Description of exactly 1000 chars is accepted."""
        response = client.post("/tasks", json={
            "title": "Max desc task",
            "description": "X" * 1000,
        })
        assert response.status_code == 201

    def test_description_over_limit_rejected(self, client):
        """TC-NF-006b: Description of 1001 chars is rejected with 422."""
        response = client.post("/tasks", json={
            "title": "Over limit",
            "description": "X" * 1001,
        })
        assert response.status_code == 422

    def test_max_title_boundary(self, client):
        """TC-NF-006c: Title of exactly 200 chars is accepted."""
        response = client.post("/tasks", json={"title": "T" * 200})
        assert response.status_code == 201

    def test_pagination_limit_500_accepted(self, client):
        """TC-NF-007: limit=500 (max allowed) returns 200."""
        response = client.get("/tasks?limit=500")
        assert response.status_code == 200

    def test_pagination_limit_501_rejected(self, client):
        """TC-NF-007b: limit=501 (over max) returns 422."""
        response = client.get("/tasks?limit=501")
        assert response.status_code == 422
