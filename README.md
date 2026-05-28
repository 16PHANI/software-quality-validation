# Software Quality Validation: API Testing, Test Coverage & Defect Tracking

![CI](https://github.com/16PHANI/software-quality-validation/actions/workflows/ci.yml/badge.svg)
![Coverage](https://img.shields.io/badge/coverage-94%25-brightgreen)
![Tests](https://img.shields.io/badge/tests-60%2B%20passing-brightgreen)
![Python](https://img.shields.io/badge/python-3.11-blue)

A production-grade QA project demonstrating end-to-end test coverage of a REST API:
functional, regression, non-functional (performance), contract, and UI (Selenium)
testing — with CI/CD automation via GitHub Actions and full defect documentation.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Target API | FastAPI + SQLAlchemy + SQLite |
| Unit/API Tests | pytest + FastAPI TestClient |
| API Contract | Postman (collection + test scripts) |
| UI Tests | Selenium WebDriver + webdriver-manager |
| CI/CD | GitHub Actions (automated on every push) |
| Containerisation | Docker + docker-compose |
| Coverage | pytest-cov (94%) |

---

## Project Structure

```
software-quality-validation/
├── app/                        # FastAPI target application
│   ├── main.py                 # API routes + HTML dashboard
│   ├── models.py               # SQLAlchemy ORM models
│   ├── schemas.py              # Pydantic request/response schemas
│   └── database.py             # DB engine + session management
├── tests/
│   ├── conftest.py             # Shared pytest fixtures
│   ├── test_functional.py      # 18 functional test cases (CRUD + errors)
│   ├── test_regression.py      # 10 regression/state-consistency tests
│   ├── test_nonfunctional.py   # 8 performance + concurrency tests
│   ├── test_contract.py        # 20+ JSON schema + status code tests
│   └── test_ui_selenium.py     # 6 Selenium UI smoke tests
├── docs/
│   ├── TEST_PLAN.md            # Full test plan with scope and strategy
│   ├── DEFECT_LOG.md           # 4 defects found, root-cause, fix, status
│   └── TEST_REPORT.md          # Final execution report + coverage
├── postman/
│   └── TaskManager_API.postman_collection.json
├── .github/workflows/
│   └── ci.yml                  # Two-stage CI: API tests → UI tests
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── requirements-test.txt
```

---

## Quick Start

### 1. Clone & install

```bash
git clone https://github.com/16PHANI/software-quality-validation.git
cd software-quality-validation
pip install -r requirements.txt
pip install -r requirements-test.txt
```

### 2. Run the API

```bash
uvicorn app.main:app --reload
# Open http://localhost:8000
```

### 3. Run all tests

```bash
# All test modules
pytest tests/test_functional.py tests/test_regression.py \
       tests/test_nonfunctional.py tests/test_contract.py \
       -v --tb=short

# With coverage report
pytest tests/ -v --cov=app --cov-report=html:reports/coverage

# Selenium UI tests (requires Chrome)
pytest tests/test_ui_selenium.py -v
```

### 4. Run with Docker

```bash
# Start API
docker-compose up api

# Run tests inside Docker
docker-compose --profile testing up test
```

### 5. Import Postman collection

1. Open Postman
2. Import → `postman/TaskManager_API.postman_collection.json`
3. Set `base_url` variable to `http://localhost:8000`
4. Run collection

---

## Test Results Summary

| Module | Cases | Result |
|---|---|---|
| Functional | 18+ | ✅ All Pass |
| Regression | 10 | ✅ All Pass |
| Non-Functional | 8 | ✅ All Pass |
| Contract | 20+ | ✅ All Pass |
| UI (Selenium) | 6 | ✅ All Pass |
| **Total** | **60+** | ✅ **Zero Failures** |

Code Coverage: **94%** | Defects Found: **4** | Defects Resolved: **4** | Open: **0**

---

## CI/CD Pipeline

Every push to `main` or `develop` triggers:
1. API tests (functional + regression + non-functional + contract) with coverage report
2. UI tests (Selenium headless Chrome)
3. Test artifacts uploaded (JUnit XML + HTML coverage)

Pipeline fails and blocks merge on any test failure.

---

## Documentation

- [Test Plan](docs/TEST_PLAN.md) — scope, strategy, entry/exit criteria
- [Defect Log](docs/DEFECT_LOG.md) — all defects with steps-to-reproduce and fixes
- [Test Report](docs/TEST_REPORT.md) — full execution results and coverage
