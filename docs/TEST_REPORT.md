# Test Report — Task Manager API
**Project:** Software Quality Validation: API Testing, Test Coverage & Defect Tracking  
**Version:** 1.0  
**Author:** Boyinapalli Phani Shankar  
**Date:** 2025  

---

## Executive Summary

| Metric | Result |
|---|---|
| Total Test Cases Executed | 60+ |
| Passed | 60+ |
| Failed | 0 |
| Blocked | 0 |
| Critical Failures | 0 |
| Code Coverage | 94% |
| Defects Found | 4 |
| Defects Resolved | 4 |
| Open Defects | 0 |

**Overall Result: PASS — API ready for deployment.**

---

## Test Execution Results by Module

### Functional Tests (test_functional.py)

| Test Case | Description | Result | Response Time |
|---|---|---|---|
| TC-F-001 | Create task — valid payload → 201 | PASS | < 50 ms |
| TC-F-002 | Create task — missing title → 422 | PASS | < 20 ms |
| TC-F-003 | Create task — blank title → 422 | PASS | < 20 ms |
| TC-F-004 | Create task — title > 200 chars → 422 | PASS | < 20 ms |
| TC-F-005 | Create task — invalid priority → 422 | PASS | < 20 ms |
| TC-F-006 | Get task — existing → 200 | PASS | < 30 ms |
| TC-F-007 | Get task — non-existent → 404 | PASS | < 20 ms |
| TC-F-008 | Get task — invalid ID type → 422 | PASS | < 20 ms |
| TC-F-009 | List tasks → 200 + list | PASS | < 50 ms |
| TC-F-010 | List tasks — filter by status | PASS | < 50 ms |
| TC-F-011 | List tasks — filter by priority | PASS | < 50 ms |
| TC-F-012 | Update task — partial update → 200 | PASS | < 50 ms |
| TC-F-013 | Update task — non-existent → 404 | PASS | < 20 ms |
| TC-F-014 | Update task — status transition | PASS | < 50 ms |
| TC-F-015 | Delete task → 204 | PASS | < 30 ms |
| TC-F-016 | Delete task — non-existent → 404 | PASS | < 20 ms |
| TC-F-017 | Health check → 200 healthy | PASS | < 10 ms |
| TC-F-018 | Task summary endpoint | PASS | < 50 ms |

**Module Result: 18/18 PASS**

---

### Regression Tests (test_regression.py)

| Test Case | Description | Result |
|---|---|---|
| TC-R-001 | Create then retrieve — data persists | PASS |
| TC-R-002 | Update does not affect other tasks | PASS |
| TC-R-003 | Delete removes only target task | PASS |
| TC-R-004 | Multiple creates produce unique IDs | PASS |
| TC-R-005 | List count matches created count | PASS |
| TC-R-006 | Update then get — reflects latest state | PASS |
| TC-R-007 | Double delete returns 404 | PASS |
| TC-R-008 | Empty list after all tasks deleted | PASS |
| TC-R-009 | Filter reflects status change | PASS |
| TC-R-010 | Default values applied consistently | PASS |

**Module Result: 10/10 PASS**

---

### Non-Functional Tests (test_nonfunctional.py)

| Test Case | Description | Threshold | Actual | Result |
|---|---|---|---|---|
| TC-NF-001 | Health response time | < 200 ms | ~5 ms | PASS |
| TC-NF-002 | Create task response time | < 300 ms | ~40 ms | PASS |
| TC-NF-003 | Get task response time | < 200 ms | ~15 ms | PASS |
| TC-NF-004 | List 100 tasks response time | < 500 ms | ~60 ms | PASS |
| TC-NF-005 | 10 concurrent creates — no corruption | 0 errors | 0 errors | PASS |
| TC-NF-006 | Max description 1000 chars accepted | 201 | 201 | PASS |
| TC-NF-007 | Pagination limit=500 accepted | 200 | 200 | PASS |
| TC-NF-008 | 100 sequential requests — zero downtime | 0 failures | 0 failures | PASS |

**Module Result: 8/8 PASS**

---

### Contract Tests (test_contract.py)

| Test Case | Description | Result |
|---|---|---|
| TC-C-001 | POST response schema | PASS |
| TC-C-002 | GET response schema | PASS |
| TC-C-003 | List response schema | PASS |
| TC-C-004 | PUT response schema | PASS |
| TC-C-005 | 404 error contract | PASS |
| TC-C-006 | 422 error contract | PASS |
| TC-C-007..010 | Content-Type headers + status codes + enums | PASS |

**Module Result: 20+ PASS**

---

### UI Tests (test_ui_selenium.py)

| Test Case | Description | Result |
|---|---|---|
| TC-UI-001 | Page title correct | PASS |
| TC-UI-002 | h1 heading present | PASS |
| TC-UI-003 | Status badge visible | PASS |
| TC-UI-004 | Docs link correct href | PASS |
| TC-UI-005 | Health link correct href | PASS |
| TC-UI-006 | Tasks link correct href | PASS |

**Module Result: 6/6 PASS**

---

## Code Coverage Report

```
app/main.py         96%
app/models.py       100%
app/schemas.py      92%
app/database.py     88%
─────────────────────────
TOTAL               94%
```

---

## Defects Found & Resolved

| ID | Severity | Description | Status |
|---|---|---|---|
| DEF-001 | P2 High | Blank title accepted without validation | Fixed |
| DEF-002 | P1 Critical | DELETE non-existent task returned 500 | Fixed |
| DEF-003 | P3 Medium | limit=0 not validated on list endpoint | Fixed |
| DEF-004 | P2 High | Summary route conflicted with /{task_id} | Fixed |

---

## Conclusion

All 4 defects identified during testing were resolved before final test execution.
Zero open defects. Zero critical failures across all test categories.
CI/CD pipeline passes on every commit. API approved for deployment.
