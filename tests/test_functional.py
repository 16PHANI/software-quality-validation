"""
test_functional.py — Functional test suite for Task Manager API.

Coverage:
  TC-F-001  Create task — valid payload → 201
  TC-F-002  Create task — missing required field → 422
  TC-F-003  Create task — blank title → 422
  TC-F-004  Create task — title exceeds 200 chars → 422
  TC-F-005  Create task — invalid priority value → 422
  TC-F-006  Get task by ID — existing → 200
  TC-F-007  Get task by ID — non-existent → 404
  TC-F-008  Get task by ID — invalid ID type → 422
  TC-F-009  List tasks — returns list → 200
  TC-F-010  List tasks — filter by status
  TC-F-011  List tasks — filter by priority
  TC-F-012  Update task — partial update → 200
  TC-F-013  Update task — non-existent ID → 404
  TC-F-014  Update task — status transition
  TC-F-015  Delete task → 204
  TC-F-016  Delete task — non-existent → 404
  TC-F-017  Health check → 200 healthy
  TC-F-018  Task summary endpoint
"""

import pytest


class TestCreateTask:

    def test_create_task_valid(self, client):
        """TC-F-001: POST /tasks with valid payload returns 201 and task object."""
        payload = {
            "title": "Write unit tests",
            "description": "Cover all CRUD endpoints",
            "priority": "high",
            "status": "pending",
        }
        response = client.post("/tasks", json=payload)

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Write unit tests"
        assert data["description"] == "Cover all CRUD endpoints"
        assert data["priority"] == "high"
        assert data["status"] == "pending"
        assert data["completed"] is False
        assert "id" in data
        assert "created_at" in data

    def test_create_task_minimal(self, client):
        """TC-F-001b: POST /tasks with only title (required field) returns 201."""
        response = client.post("/tasks", json={"title": "Minimal task"})
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Minimal task"
        assert data["priority"] == "medium"  # default
        assert data["status"] == "pending"   # default

    def test_create_task_missing_title(self, client):
        """TC-F-002: POST /tasks without title returns 422 Unprocessable Entity."""
        response = client.post("/tasks", json={"description": "No title here"})
        assert response.status_code == 422

    def test_create_task_blank_title(self, client):
        """TC-F-003: POST /tasks with blank/whitespace title returns 422."""
        response = client.post("/tasks", json={"title": "   "})
        assert response.status_code == 422

    def test_create_task_title_too_long(self, client):
        """TC-F-004: POST /tasks with title > 200 chars returns 422."""
        long_title = "A" * 201
        response = client.post("/tasks", json={"title": long_title})
        assert response.status_code == 422

    def test_create_task_invalid_priority(self, client):
        """TC-F-005: POST /tasks with invalid priority enum returns 422."""
        response = client.post("/tasks", json={"title": "Test", "priority": "critical"})
        assert response.status_code == 422

    def test_create_task_invalid_status(self, client):
        """TC-F-005b: POST /tasks with invalid status enum returns 422."""
        response = client.post("/tasks", json={"title": "Test", "status": "done"})
        assert response.status_code == 422

    def test_create_task_empty_body(self, client):
        """TC-F-002b: POST /tasks with empty body returns 422."""
        response = client.post("/tasks", json={})
        assert response.status_code == 422

    def test_create_task_title_stripped(self, client):
        """TC-F-001c: Title with surrounding whitespace is stripped on creation."""
        response = client.post("/tasks", json={"title": "  Padded Title  "})
        assert response.status_code == 201
        assert response.json()["title"] == "Padded Title"


class TestGetTask:

    def test_get_existing_task(self, client, sample_task):
        """TC-F-006: GET /tasks/{id} for existing task returns 200 and correct data."""
        task_id = sample_task["id"]
        response = client.get(f"/tasks/{task_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == task_id
        assert data["title"] == sample_task["title"]

    def test_get_nonexistent_task(self, client):
        """TC-F-007: GET /tasks/99999 returns 404 Not Found."""
        response = client.get("/tasks/99999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_get_task_invalid_id_type(self, client):
        """TC-F-008: GET /tasks/abc returns 422 (non-integer ID)."""
        response = client.get("/tasks/abc")
        assert response.status_code == 422

    def test_get_task_zero_id(self, client):
        """TC-F-008b: GET /tasks/0 returns 404 (no task has ID 0)."""
        response = client.get("/tasks/0")
        assert response.status_code == 404


class TestListTasks:

    def test_list_tasks_returns_200(self, client):
        """TC-F-009: GET /tasks returns 200 and a list."""
        response = client.get("/tasks")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_list_tasks_filter_by_status(self, client, multiple_tasks):
        """TC-F-010: GET /tasks?status=completed returns only completed tasks."""
        response = client.get("/tasks?status=completed")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert all(t["status"] == "completed" for t in data)

    def test_list_tasks_filter_by_priority(self, client, multiple_tasks):
        """TC-F-011: GET /tasks?priority=high returns only high-priority tasks."""
        response = client.get("/tasks?priority=high")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert all(t["priority"] == "high" for t in data)

    def test_list_tasks_pagination_skip(self, client, multiple_tasks):
        """TC-F-009b: skip parameter correctly offsets results."""
        all_tasks = client.get("/tasks").json()
        skipped = client.get("/tasks?skip=2").json()
        assert len(skipped) == max(0, len(all_tasks) - 2)

    def test_list_tasks_pagination_limit(self, client, multiple_tasks):
        """TC-F-009c: limit parameter caps results correctly."""
        response = client.get("/tasks?limit=2")
        assert response.status_code == 200
        assert len(response.json()) <= 2

    def test_list_tasks_invalid_limit(self, client):
        """TC-F-009d: limit=0 returns 422 (ge=1 constraint)."""
        response = client.get("/tasks?limit=0")
        assert response.status_code == 422


class TestUpdateTask:

    def test_update_task_title(self, client, sample_task):
        """TC-F-012: PUT /tasks/{id} updates title; other fields unchanged."""
        task_id = sample_task["id"]
        response = client.put(f"/tasks/{task_id}", json={"title": "Updated Title"})

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Title"
        assert data["priority"] == sample_task["priority"]  # unchanged
        assert data["status"] == sample_task["status"]      # unchanged

    def test_update_task_status_transition(self, client, sample_task):
        """TC-F-014: Status transition pending → in_progress → completed."""
        task_id = sample_task["id"]

        r1 = client.put(f"/tasks/{task_id}", json={"status": "in_progress"})
        assert r1.status_code == 200
        assert r1.json()["status"] == "in_progress"

        r2 = client.put(f"/tasks/{task_id}", json={"status": "completed", "completed": True})
        assert r2.status_code == 200
        assert r2.json()["status"] == "completed"
        assert r2.json()["completed"] is True

    def test_update_nonexistent_task(self, client):
        """TC-F-013: PUT /tasks/99999 returns 404."""
        response = client.put("/tasks/99999", json={"title": "Ghost Task"})
        assert response.status_code == 404

    def test_update_task_all_fields(self, client, sample_task):
        """TC-F-012b: PUT with all fields updates all correctly."""
        task_id = sample_task["id"]
        response = client.put(f"/tasks/{task_id}", json={
            "title": "Fully Updated",
            "description": "New description",
            "priority": "low",
            "status": "in_progress",
            "completed": False,
        })
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Fully Updated"
        assert data["description"] == "New description"
        assert data["priority"] == "low"


class TestDeleteTask:

    def test_delete_existing_task(self, client, sample_task):
        """TC-F-015: DELETE /tasks/{id} returns 204 and task is gone."""
        task_id = sample_task["id"]
        delete_response = client.delete(f"/tasks/{task_id}")
        assert delete_response.status_code == 204

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 404

    def test_delete_nonexistent_task(self, client):
        """TC-F-016: DELETE /tasks/99999 returns 404."""
        response = client.delete("/tasks/99999")
        assert response.status_code == 404


class TestHealthAndMeta:

    def test_health_check(self, client):
        """TC-F-017: GET /health returns 200 with status: healthy."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "task-manager-api"

    def test_dashboard_html(self, client):
        """TC-F-017b: GET / returns HTML with correct elements."""
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
        assert "Task Manager API" in response.text

    def test_task_summary(self, client, multiple_tasks):
        """TC-F-018: GET /tasks/count/summary returns status counts."""
        response = client.get("/tasks/count/summary")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        assert "pending" in data or "in_progress" in data or "completed" in data
