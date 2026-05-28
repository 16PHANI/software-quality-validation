from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from typing import List, Optional

from . import models, schemas
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Task Manager API",
    description="REST API for managing tasks — Software Quality Validation project",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Task Manager API</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 800px; margin: 40px auto; padding: 0 20px; }
    h1 { color: #2c3e50; }
    .status-badge { display:inline-block; padding:4px 12px; border-radius:12px;
                    background:#27ae60; color:#fff; font-weight:bold; }
    a { color: #2980b9; text-decoration: none; }
    a:hover { text-decoration: underline; }
    ul { line-height: 2; }
  </style>
</head>
<body>
  <h1 id="heading">Task Manager API</h1>
  <p id="status"><span class="status-badge">Status: Running</span></p>
  <p>A production-grade REST API for task management with full QA test coverage.</p>
  <h2>Endpoints</h2>
  <ul>
    <li><a href="/docs" id="docs-link">Swagger UI — Interactive Docs</a></li>
    <li><a href="/redoc" id="redoc-link">ReDoc — API Reference</a></li>
    <li><a href="/health" id="health-link">Health Check</a></li>
    <li><a href="/tasks" id="tasks-link">GET /tasks — List all tasks</a></li>
  </ul>
  <h2>Test Coverage</h2>
  <ul>
    <li>Functional Testing: CRUD operations, input validation, error handling</li>
    <li>Regression Testing: State consistency after modifications</li>
    <li>Non-Functional Testing: Response time, concurrent requests</li>
    <li>Contract Testing: JSON schema validation, status codes</li>
    <li>UI Testing: Selenium WebDriver smoke tests</li>
  </ul>
</body>
</html>
"""


# ── Root ──────────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse, tags=["Health"])
def root():
    """HTML dashboard for the Task Manager API."""
    return DASHBOARD_HTML


@app.get("/health", tags=["Health"])
def health_check():
    """Liveness probe endpoint."""
    return {"status": "healthy", "service": "task-manager-api", "version": "1.0.0"}


# ── Tasks ─────────────────────────────────────────────────────────────────────

@app.post("/tasks", response_model=schemas.Task, status_code=201, tags=["Tasks"])
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db)):
    """Create a new task."""
    db_task = models.Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@app.get("/tasks", response_model=List[schemas.Task], tags=["Tasks"])
def list_tasks(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    status: Optional[models.StatusEnum] = None,
    priority: Optional[models.PriorityEnum] = None,
    db: Session = Depends(get_db),
):
    """List all tasks with optional filters."""
    query = db.query(models.Task)
    if status:
        query = query.filter(models.Task.status == status)
    if priority:
        query = query.filter(models.Task.priority == priority)
    return query.offset(skip).limit(limit).all()


@app.get("/tasks/{task_id}", response_model=schemas.Task, tags=["Tasks"])
def get_task(task_id: int, db: Session = Depends(get_db)):
    """Get a specific task by ID."""
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.put("/tasks/{task_id}", response_model=schemas.Task, tags=["Tasks"])
def update_task(
    task_id: int, task_update: schemas.TaskUpdate, db: Session = Depends(get_db)
):
    """Update an existing task (partial update supported)."""
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    for field, value in task_update.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


@app.delete("/tasks/{task_id}", status_code=204, tags=["Tasks"])
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Delete a task by ID."""
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()


@app.get("/tasks/count/summary", tags=["Tasks"])
def task_summary(db: Session = Depends(get_db)):
    """Return count of tasks grouped by status."""
    from sqlalchemy import func
    rows = db.query(models.Task.status, func.count(models.Task.id)).group_by(
        models.Task.status
    ).all()
    return {str(row[0].value): row[1] for row in rows}
