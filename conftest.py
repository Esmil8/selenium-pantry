import os
import re
import socket
import subprocess
import tempfile
import time
from pathlib import Path
from uuid import uuid4

import pytest
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

PROJECT_ROOT = Path(__file__).resolve().parent
CRUD_DIR = Path(
    os.getenv("CRUD_DIR", "/home/esmil/Documentos/Task/crud-gitflow-tarea")
).resolve()
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"
SCREENSHOTS_DIR = PROJECT_ROOT / "screenshots"
REPORTS_DIR = PROJECT_ROOT / "reports"
TEST_TASK_PREFIX = "T4-"

for directory in (ARTIFACTS_DIR, SCREENSHOTS_DIR, REPORTS_DIR):
    directory.mkdir(parents=True, exist_ok=True)


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_for_server(url, timeout=25):
    deadline = time.time() + timeout
    last_error = None

    while time.time() < deadline:
        try:
            response = requests.get(url, timeout=1)
            if response.status_code in (200, 401):
                return
        except requests.RequestException as error:
            last_error = error
        time.sleep(0.25)

    raise RuntimeError(f"El servidor no respondio en {url}: {last_error}")


@pytest.fixture(scope="session")
def base_url():
    external_url = os.getenv("BASE_URL")
    if external_url:
        url = external_url.rstrip("/")
        wait_for_server(f"{url}/api/auth/me")
        yield url
        return

    port = free_port()
    url = f"http://127.0.0.1:{port}"
    users_file = ARTIFACTS_DIR / f"test-users-{uuid4().hex}.json"
    log_file = ARTIFACTS_DIR / "backend.log"
    env = os.environ.copy()
    env.update(
        {
            "PORT": str(port),
            "AUTH_USERS_FILE": str(users_file),
            "AUTH_SECRET": "tarea4-selenium-test-secret",
            "NODE_ENV": "test",
        }
    )

    with log_file.open("w", encoding="utf-8") as log:
        process = subprocess.Popen(
            ["node", "src/server.js"],
            cwd=CRUD_DIR / "Backend",
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        try:
            wait_for_server(f"{url}/api/auth/me")
            yield url
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
            users_file.unlink(missing_ok=True)


@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1440,1100")
    options.add_argument("--lang=es-ES")
    options.add_experimental_option("excludeSwitches", ["enable-logging"])

    browser = webdriver.Chrome(options=options)
    browser.set_window_size(1440, 1100)

    yield browser

    browser.quit()


@pytest.fixture
def auth_page(driver, base_url):
    from tests.pages.auth_page import AuthPage

    page = AuthPage(driver, base_url)
    page.open()
    page.wait_ready()
    return page


@pytest.fixture
def tasks_page(auth_page, driver, base_url):
    from tests.pages.tasks_page import TasksPage

    auth_page.login("admin", "admin123")
    page = TasksPage(driver, base_url)
    page.wait_ready()
    return page


def _cleanup_test_tasks(base_url):
    session = requests.Session()
    try:
        login = session.post(
            f"{base_url}/api/auth/login",
            json={"username": "admin", "password": "admin123"},
            timeout=5,
        )
        if login.status_code != 200:
            return

        response = session.get(f"{base_url}/api/tasks", timeout=5)
        if response.status_code != 200:
            return

        for task in response.json():
            if task.get("title", "").startswith(TEST_TASK_PREFIX):
                session.delete(f"{base_url}/api/tasks/{task['id']}", timeout=5)
    except requests.RequestException:
        return
    finally:
        session.close()


@pytest.fixture(autouse=True)
def cleanup_tasks(base_url):
    _cleanup_test_tasks(base_url)
    yield
    _cleanup_test_tasks(base_url)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when != "call":
        return

    driver = item.funcargs.get("driver")
    if driver is None:
        return

    safe_name = re.sub(r"[^a-zA-Z0-9_.-]+", "_", item.nodeid)
    screenshot = SCREENSHOTS_DIR / f"{safe_name}_{report.outcome}.png"

    try:
        driver.save_screenshot(str(screenshot))
    except Exception:
        pass

    if report.failed:
        html_file = ARTIFACTS_DIR / f"{safe_name}_failure.html"
        try:
            html_file.write_text(driver.page_source, encoding="utf-8")
        except Exception:
            pass
