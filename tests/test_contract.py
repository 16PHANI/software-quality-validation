"""
test_contract.py — API contract and JSON schema validation tests.

Ensures every response conforms to the documented contract:
- Correct HTTP status codes
- Required fields present in all responses
- Field types match the schema
- Error responses contain expected structure

Coverage:
  TC-C-001  POST /tasks response schema
  TC-C-002  GET /tasks/{id} response schema
  TC-C-003  GET /tasks response schema (list)
  TC-C-004  PUT /tasks/{id} response schema
  TC-C-005  404 error response contract
  TC-C-006  422 error response contract
  TC-C-007  Health response contract
  TC-C-008  Content-Type headers
  TC-C-009  Status code correctness per method
  TC-C-010  Enum value contract — only allowed values returned
"""

import pytest


TASK_REQUIRED_FIELDS = {"id", "title", "priority", "status", "completed", "created_at"}
TASK_OPTIONAL_FIELDS = {"description", "updated_at"}


def assert_task_schema(task: dict):
    """Helper: assert a task dict conforms to the Task response schema."""
    # Required fields present
    for field in TASK_REQUIRED_FIELDS:
        assert field in task, f"Missing required field: {field}"

    # Type checks
    assert isinstance(task["id"], int)
    assert isinstance(task["title"], str)
    assert isinstance(task["completed"], bool)
    assert isinstance(task["created_at"], str)

    # Enum constraints
    assert task["priority"] in ("low", "medium", "high")
    assert task["status"] in ("pending", "in_progress", "completed")

    # Title is non-empty
    assert len(task["title"].strip()) > 0


class TestResponseSchema:

    def test_create_task_response_schema(self, client):
        """TC-C-001: POST /tasks response conforms to Task schema."""
        resp = client.post("/tasks", json={
            "title": "Contract test",
            "description": "Schema check",
            "priority": "low",
            "status": "pending",
        })
        assert resp.status_code == 201
        assert_task_schema(resp.json())

    def test_get_task_response_schema(self, client, sample_task):
        """TC-C-002: GET /tasks/{id} response conforms to Task schema."""
        resp = client.get(f"/tasks/{sample_task['id']}")
        assert resp.status_code == 200
        assert_task_schema(resp.json())

    def test_list_tasks_response_schema(self, client, multiple_tasks):
        """TC-C-003: GET /tasks returns a list; each item conforms to Task schema."""
        resp = client.get("/tasks")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)
        for task in data:
            assert_task_schema(task)

    def test_update_task_response_schema(self, client, sample_task):
        """TC-C-004: PUT /tasks/{id} response conforms to Task schema."""
        resp = client.put(
            f"/tasks/{sample_task['id']}",
            json={"title": "Schema validated update"}
        )
        assert resp.status_code == 200
        assert_task_schema(resp.json())

    def test_delete_returns_no_body(self, client, sample_task):
        """TC-C-004b: DELETE /tasks/{id} returns 204 with no response body."""
        resp = client.delete(f"/tasks/{sample_task['id']}")
        assert resp.status_code == 204
        assert resp.content == b""


class TestErrorResponseContract:

    def test_404_error_contract(self, client):
        """TC-C-005: 404 response contains 'detail' field with descriptive message."""
        resp = client.get("/tasks/99999")
        assert resp.status_code == 404
        data = resp.json()
        assert "detail" in data
        assert isinstance(data["detail"], str)
        assert len(data["detail"]) > 0

    def test_422_error_contract(self, client):
        """TC-C-006: 422 response contains 'detail' array with location info."""
        resp = client.post("/tasks", json={})
        assert resp.status_code == 422
        data = resp.json()
        assert "detail" in data
        assert isinstance(data["detail"], list)
        # Each error entry should have loc, msg, type
        for error in data["detail"]:
            assert "loc" in error
            assert "msg" in error
            assert "type" in error


class TestContentTypeHeaders:

    def test_json_content_type_on_create(self, client):
        """TC-C-008: POST /tasks returns application/json content-type."""
        resp = client.post("/tasks", json={"title": "Header check"})
        assert "application/json" in resp.headers["content-type"]

    def test_json_content_type_on_get(self, client, sample_task):
        """TC-C-008b: GET /tasks/{id} returns application/json content-type."""
        resp = client.get(f"/tasks/{sample_task['id']}")
        assert "application/json" in resp.headers["content-type"]

    def test_html_content_type_on_root(self, client):
        """TC-C-008c: GET / returns text/html content-type."""
        resp = client.get("/")
        assert "text/html" in resp.headers["content-type"]

    def test_json_content_type_on_list(self, client):
        """TC-C-008d: GET /tasks returns application/json content-type."""
        resp = client.get("/tasks")
        assert "application/json" in resp.headers["content-type"]


class TestStatusCodeContract:

    def test_post_returns_201(self, client):
        """TC-C-009a: POST /tasks returns 201 Created (not 200)."""
        resp = client.post("/tasks", json={"title": "Status code check"})
        assert resp.status_code == 201

    def test_get_returns_200(self, client, sample_task):
        """TC-C-009b: GET /tasks/{id} returns 200 OK."""
        resp = client.get(f"/tasks/{sample_task['id']}")
        assert resp.status_code == 200

    def test_put_returns_200(self, client, sample_task):
        """TC-C-009c: PUT /tasks/{id} returns 200 OK."""
        resp = client.put(f"/tasks/{sample_task['id']}", json={"title": "Updated"})
        assert resp.status_code == 200

    def test_delete_returns_204(self, client, sample_task):
        """TC-C-009d: DELETE /tasks/{id} returns 204 No Content."""
        resp = client.delete(f"/tasks/{sample_task['id']}")
        assert resp.status_code == 204

    def test_list_returns_200(self, client):
        """TC-C-009e: GET /tasks returns 200 OK."""
        resp = client.get("/tasks")
        assert resp.status_code == 200


class TestEnumValueContract:

    def test_priority_enum_values(self, client):
        """TC-C-010: Only low/medium/high are valid priority values."""
        for valid in ("low", "medium", "high"):
            resp = client.post("/tasks", json={"title": f"Priority {valid}", "priority": valid})
            assert resp.status_code == 201
            assert resp.json()["priority"] == valid

    def test_status_enum_values(self, client):
        """TC-C-010b: Only pending/in_progress/completed are valid status values."""
        for valid in ("pending", "in_progress", "completed"):
            resp = client.post("/tasks", json={"title": f"Status {valid}", "status": valid})
            assert resp.status_code == 201
            assert resp.json()["status"] == valid
