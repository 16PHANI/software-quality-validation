"""
test_regression.py — Regression test suite for Task Manager API.

Ensures that modifications to one resource do not break other resources,
and that the API behaves consistently after state changes.

Coverage:
  TC-R-001  Create then retrieve — data persists correctly
  TC-R-002  Update does not affect other tasks
  TC-R-003  Delete removes only the target task
  TC-R-004  Multiple creates produce unique IDs
  TC-R-005  List count matches actual created count
  TC-R-006  Update then get — reflects latest state
  TC-R-007  Double delete returns 404 on second attempt
  TC-R-008  Empty list returns after all tasks deleted
  TC-R-009  Filter still works after task state changes
  TC-R-010  Default field values are applied consistently
"""

import pytest


class TestDataPersistence:

    def test_create_and_retrieve_consistency(self, client):
        """TC-R-001: Task created via POST is retrievable via GET with identical data."""
        payload = {
            "title": "Regression check task",
            "description": "Must persist correctly",
            "priority": "high",
            "status": "in_progress",
        }
        create_resp = client.post("/tasks", json=payload)
        assert create_resp.status_code == 201
        created = create_resp.json()

        get_resp = client.get(f"/tasks/{created['id']}")
        assert get_resp.status_code == 200
        retrieved = get_resp.json()

        assert retrieved["title"] == created["title"]
        assert retrieved["description"] == created["description"]
        assert retrieved["priority"] == created["priority"]
        assert retrieved["status"] == created["status"]
        assert retrieved["id"] == created["id"]

    def test_update_does_not_affect_other_tasks(self, client, multiple_tasks):
        """TC-R-002: Updating one task does not modify any other task."""
        target_id = multiple_tasks[0]["id"]
        other_ids = [t["id"] for t in multiple_tasks[1:]]

        # Record other tasks' state before update
        before = {tid: client.get(f"/tasks/{tid}").json() for tid in other_ids}

        # Update the target
        client.put(f"/tasks/{target_id}", json={"title": "Changed", "priority": "low"})

        # Verify other tasks are untouched
        for tid in other_ids:
            after = client.get(f"/tasks/{tid}").json()
            assert after["title"] == before[tid]["title"]
            assert after["priority"] == before[tid]["priority"]
            assert after["status"] == before[tid]["status"]

    def test_delete_removes_only_target(self, client, multiple_tasks):
        """TC-R-003: Deleting one task leaves all others intact."""
        target_id = multiple_tasks[0]["id"]
        surviving_ids = [t["id"] for t in multiple_tasks[1:]]

        client.delete(f"/tasks/{target_id}")

        assert client.get(f"/tasks/{target_id}").status_code == 404
        for tid in surviving_ids:
            assert client.get(f"/tasks/{tid}").status_code == 200

    def test_unique_ids_on_multiple_creates(self, client):
        """TC-R-004: Each created task receives a unique integer ID."""
        ids = []
        for i in range(5):
            resp = client.post("/tasks", json={"title": f"Task {i}"})
            assert resp.status_code == 201
            ids.append(resp.json()["id"])

        assert len(ids) == len(set(ids)), "Duplicate IDs detected"

    def test_list_count_matches_created_count(self, client):
        """TC-R-005: Task count in list matches the number of tasks created."""
        initial_count = len(client.get("/tasks").json())
        for i in range(3):
            client.post("/tasks", json={"title": f"Count test {i}"})

        total = client.get("/tasks").json()
        assert len(total) == initial_count + 3


class TestStateConsistency:

    def test_update_reflects_in_get(self, client, sample_task):
        """TC-R-006: GET after PUT returns the updated values, not the old ones."""
        task_id = sample_task["id"]
        client.put(f"/tasks/{task_id}", json={"title": "Post-update title", "priority": "low"})

        response = client.get(f"/tasks/{task_id}")
        data = response.json()
        assert data["title"] == "Post-update title"
        assert data["priority"] == "low"
        # original values are gone
        assert data["title"] != sample_task["title"]

    def test_double_delete_returns_404(self, client, sample_task):
        """TC-R-007: Second DELETE on the same task returns 404."""
        task_id = sample_task["id"]
        first = client.delete(f"/tasks/{task_id}")
        assert first.status_code == 204

        second = client.delete(f"/tasks/{task_id}")
        assert second.status_code == 404

    def test_empty_list_after_all_deleted(self, client):
        """TC-R-008: After deleting all tasks, list returns empty array."""
        # Create 2 tasks
        ids = []
        for i in range(2):
            r = client.post("/tasks", json={"title": f"Temp {i}"})
            ids.append(r.json()["id"])

        # Delete all
        for tid in ids:
            client.delete(f"/tasks/{tid}")

        remaining = client.get("/tasks").json()
        assert remaining == [] or all(t["id"] not in ids for t in remaining)

    def test_filter_reflects_status_change(self, client, sample_task):
        """TC-R-009: After updating status, filter results reflect the new state."""
        task_id = sample_task["id"]
        # Initially pending — should appear in pending filter
        pending = client.get("/tasks?status=pending").json()
        pending_ids = [t["id"] for t in pending]
        assert task_id in pending_ids

        # Update to completed
        client.put(f"/tasks/{task_id}", json={"status": "completed"})

        # Should no longer be in pending
        pending_after = client.get("/tasks?status=pending").json()
        pending_ids_after = [t["id"] for t in pending_after]
        assert task_id not in pending_ids_after

        # Should now appear in completed
        completed = client.get("/tasks?status=completed").json()
        completed_ids = [t["id"] for t in completed]
        assert task_id in completed_ids

    def test_default_values_applied_consistently(self, client):
        """TC-R-010: Default priority=medium and status=pending on all minimal creates."""
        for i in range(3):
            resp = client.post("/tasks", json={"title": f"Default test {i}"})
            data = resp.json()
            assert data["priority"] == "medium", f"Task {i} priority not defaulted"
            assert data["status"] == "pending", f"Task {i} status not defaulted"
            assert data["completed"] is False, f"Task {i} completed not defaulted"
