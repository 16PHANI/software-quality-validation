"""
conftest.py — Shared fixtures for all test modules.

Fixtures:
  - client      : FastAPI TestClient (in-memory SQLite, isolated per session)
  - sample_task : A pre-created task for use in read/update/delete tests
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db

# ── In-memory SQLite for isolated test runs ───────────────────────────────────
TEST_DATABASE_URL = "sqlite:///./test_tasks.db"

test_engine = create_engine(
    TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Create tables once before all tests; drop after."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client():
    """
    Fresh TestClient per test function.
    Rolls back the DB between tests by truncating the tasks table.
    """
    with TestClient(app) as c:
        yield c
    # Cleanup: delete all tasks after each test
    db = TestingSessionLocal()
    try:
        from app.models import Task
        db.query(Task).delete()
        db.commit()
    finally:
        db.close()


@pytest.fixture
def sample_task(client):
    """Creates and returns one task for use in tests."""
    payload = {
        "title": "Sample Task",
        "description": "Created by conftest fixture",
        "priority": "high",
        "status": "pending",
    }
    response = client.post("/tasks", json=payload)
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def multiple_tasks(client):
    """Creates 5 tasks with varying priorities and statuses."""
    tasks = [
        {"title": "Low priority task",    "priority": "low",    "status": "pending"},
        {"title": "Medium priority task", "priority": "medium", "status": "pending"},
        {"title": "High priority task",   "priority": "high",   "status": "in_progress"},
        {"title": "Completed task",       "priority": "low",    "status": "completed"},
        {"title": "Another high task",    "priority": "high",   "status": "pending"},
    ]
    created = []
    for t in tasks:
        resp = client.post("/tasks", json=t)
        assert resp.status_code == 201
        created.append(resp.json())
    return created
