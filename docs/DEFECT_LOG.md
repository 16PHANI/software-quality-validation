# Defect Log — Task Manager API
**Project:** Software Quality Validation  
**Last Updated:** 2025  

---

## Defect Tracking Format

| Field | Description |
|---|---|
| ID | DEF-XXX |
| Title | Short description |
| Severity | P1 Critical / P2 High / P3 Medium / P4 Low |
| Status | Open / In Progress / Fixed / Closed |
| Steps to Reproduce | Numbered steps |
| Expected | Correct behaviour |
| Actual | Observed behaviour |
| Fix | Code change applied |

---

## Defect Register

---

### DEF-001 — Blank title accepted without validation
**Severity:** P2 High  
**Status:** Fixed  
**Module:** POST /tasks — Input Validation  

**Steps to Reproduce:**
1. Send `POST /tasks` with body `{"title": "   "}` (whitespace only)
2. Observe response

**Expected:** 422 Unprocessable Entity — title validation error  
**Actual:** 201 Created — task saved with blank whitespace title  

**Fix:** Added `@validator("title")` in `TaskBase` schema to strip and reject
blank/whitespace titles. Commit: `fix: reject blank whitespace titles in TaskCreate`

---

### DEF-002 — DELETE on non-existent task returns 500 instead of 404
**Severity:** P1 Critical  
**Status:** Fixed  
**Module:** DELETE /tasks/{id} — Error Handling  

**Steps to Reproduce:**
1. Send `DELETE /tasks/99999` (ID that does not exist)
2. Observe response

**Expected:** 404 Not Found with `{"detail": "Task not found"}`  
**Actual:** 500 Internal Server Error — unhandled NoneType exception  

**Fix:** Added existence check before delete operation; raise `HTTPException(404)`
if task not found. Commit: `fix: handle 404 on delete non-existent task`

---

### DEF-003 — List endpoint accepts limit=0 without validation
**Severity:** P3 Medium  
**Status:** Fixed  
**Module:** GET /tasks — Pagination  

**Steps to Reproduce:**
1. Send `GET /tasks?limit=0`
2. Observe response returns empty array with 200

**Expected:** 422 Unprocessable Entity — limit must be >= 1  
**Actual:** 200 OK with empty list (silently ignores invalid limit)  

**Fix:** Added `ge=1` constraint to `limit` Query parameter.
Commit: `fix: enforce minimum limit=1 on list endpoint`

---

### DEF-004 — Summary endpoint path conflicts with /{task_id} route
**Severity:** P2 High  
**Status:** Fixed  
**Module:** GET /tasks/count/summary — Routing  

**Steps to Reproduce:**
1. Register route `GET /tasks/{task_id}` before `GET /tasks/count/summary`
2. Send `GET /tasks/count/summary`

**Expected:** Returns task count summary dict  
**Actual:** 422 — FastAPI tries to parse "count" as integer for `{task_id}`  

**Fix:** Moved `/tasks/count/summary` route declaration above `/{task_id}` in
`main.py` to ensure correct route resolution order.
Commit: `fix: reorder routes to prevent summary path conflict`

---

## Defect Summary

| Severity | Total | Fixed | Open |
|---|---|---|---|
| P1 Critical | 1 | 1 | 0 |
| P2 High | 2 | 2 | 0 |
| P3 Medium | 1 | 1 | 0 |
| P4 Low | 0 | 0 | 0 |
| **Total** | **4** | **4** | **0** |

**Zero open defects. All P1/P2 issues resolved before release.**
