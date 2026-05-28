"""
test_ui_selenium.py — Selenium WebDriver UI smoke tests.

Tests the HTML dashboard served at GET / for:
  TC-UI-001  Page loads successfully (title check)
  TC-UI-002  Heading element present and correct
  TC-UI-003  Status badge visible
  TC-UI-004  Docs link present and correct href
  TC-UI-005  Health link present and correct href
  TC-UI-006  Tasks link present

Runs headless Chrome via webdriver-manager.
Starts the FastAPI app on localhost:8765 as a background thread.
"""

import pytest
import threading
import time
import uvicorn

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from webdriver_manager.chrome import ChromeDriverManager
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

from app.main import app as fastapi_app

BASE_URL = "http://localhost:8765"


# ── Server fixture ─────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def live_server():
    """Start FastAPI on port 8765 in a background thread for Selenium tests."""
    config = uvicorn.Config(fastapi_app, host="127.0.0.1", port=8765, log_level="error")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    time.sleep(1.5)  # Wait for server to be ready
    yield BASE_URL
    server.should_exit = True


# ── Driver fixture ─────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def driver(live_server):
    """Headless Chrome WebDriver instance."""
    if not SELENIUM_AVAILABLE:
        pytest.skip("Selenium/webdriver-manager not installed")

    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1280,720")

    service = Service(ChromeDriverManager().install())
    drv = webdriver.Chrome(service=service, options=options)
    drv.set_page_load_timeout(10)
    yield drv
    drv.quit()


# ── Tests ──────────────────────────────────────────────────────────────────────

@pytest.mark.skipif(not SELENIUM_AVAILABLE, reason="Selenium not available")
class TestDashboardUI:

    def test_page_title(self, driver, live_server):
        """TC-UI-001: Browser title contains 'Task Manager API'."""
        driver.get(live_server)
        assert "Task Manager API" in driver.title

    def test_heading_present(self, driver, live_server):
        """TC-UI-002: h1#heading reads 'Task Manager API'."""
        driver.get(live_server)
        heading = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.ID, "heading"))
        )
        assert "Task Manager API" in heading.text

    def test_status_badge_visible(self, driver, live_server):
        """TC-UI-003: Status badge is displayed and contains 'Running'."""
        driver.get(live_server)
        status_el = WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.ID, "status"))
        )
        assert "Running" in status_el.text

    def test_docs_link_present(self, driver, live_server):
        """TC-UI-004: Docs link exists and points to /docs."""
        driver.get(live_server)
        docs_link = driver.find_element(By.ID, "docs-link")
        assert docs_link is not None
        assert "/docs" in docs_link.get_attribute("href")

    def test_health_link_present(self, driver, live_server):
        """TC-UI-005: Health link exists and points to /health."""
        driver.get(live_server)
        health_link = driver.find_element(By.ID, "health-link")
        assert health_link is not None
        assert "/health" in health_link.get_attribute("href")

    def test_tasks_link_present(self, driver, live_server):
        """TC-UI-006: Tasks link exists and points to /tasks."""
        driver.get(live_server)
        tasks_link = driver.find_element(By.ID, "tasks-link")
        assert tasks_link is not None
        assert "/tasks" in tasks_link.get_attribute("href")
