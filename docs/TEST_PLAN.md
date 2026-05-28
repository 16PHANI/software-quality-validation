# Test Plan — Task Manager API
**Project:** Software Quality Validation: API Testing, Test Coverage & Defect Tracking  
**Version:** 1.0  
**Author:** Boyinapalli Phani Shankar  
**Date:** 2025  

---

## 1. Objective

Validate that the Task Manager REST API meets functional, non-functional, and
contract requirements; identify and document all defects; ensure zero critical
failures across 1,000+ real-world requests; and establish automated regression
coverage via CI/CD.

---

## 2. Scope

| In Scope | Out of Scope |
|---|---|
| All REST API endpoints (CRUD + Health + Summary) | Mobile app testing |
| JSON contract / schema validation | Load testing beyond 100 concurrent |
| Response time benchmarks | Database migration testing |
| UI smoke tests (HTML dashboard, Selenium) | Third-party integrations |
| CI/CD pipeline quality gates | Security penetration testing |

---

## 3. Test Strategy

| Type | Tool | Coverage Target |
|---|---|---|
| Functional | pytest + FastAPI TestClient | All CRUD endpoints, input validation, error paths |
| Regression | pytest | State consistency, cross-resource isolation |
| Non-Functional | pytest + time.perf_counter | Response time, concurrency, payload limits |
| Contract | pytest + schema assertions | All response schemas, status codes, Content-Type headers |
| UI / Smoke | Selenium WebDriver (headless Chrome) | Dashboard HTML elements, navigation links |
| API Manual | Postman collection | Interactive validation, exploratory testing |

---

## 4. Test Cases Summary

| Module | Test Cases | Pass Criteria |
|---|---|---|
| Functional | TC-F-001 to TC-F-018 | 100% pass |
| Regression | TC-R-001 to TC-R-010 | 100% pass |
| Non-Functional | TC-NF-001 to TC-NF-008 | Response time within limits; 0 concurrent failures |
| Contract | TC-C-001 to TC-C-010 | 100% schema conformance |
| UI Selenium | TC-UI-001 to TC-UI-006 | All elements present, links correct |

**Total: 60+ automated test cases**

---

## 5. Entry & Exit Criteria

**Entry:**
- API service starts successfully (`GET /health → 200`)
- Test database initialised (SQLite in-memory)
- All dependencies installed

**Exit:**
- All test cases executed
- Zero critical failures
- Coverage report generated
- Defect log updated

---

## 6. Defect Severity Classification

| Severity | Definition |
|---|---|
| P1 — Critical | API unavailable; data corruption; incorrect status codes on CRUD |
| P2 — High | Input validation bypass; incorrect response schema |
| P3 — Medium | Incorrect default values; pagination edge cases |
| P4 — Low | Cosmetic HTML issues; non-blocking UI warnings |

---

## 7. Test Environment

| Component | Value |
|---|---|
| OS | Ubuntu 22.04 / macOS 13+ |
| Python | 3.11 |
| Framework | FastAPI 0.115 + SQLAlchemy 2.0 |
| DB | SQLite (in-memory for tests) |
| Browser | Chrome (headless) via webdriver-manager |
| CI | GitHub Actions (ubuntu-latest) |

---

## 8. Automation & CI/CD

- All tests run automatically on every `push` and `pull_request` to `main`
- Two-stage pipeline: API tests (functional + regression + non-functional + contract) → UI tests (Selenium)
- Test reports exported as JUnit XML and HTML coverage artifacts
- Quality gate: pipeline fails on any test failure; blocks merge to main
