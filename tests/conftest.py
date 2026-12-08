"""Shared fixtures: environment settings, API clients, logged-in pages, run summary."""
from __future__ import annotations

import time
from pathlib import Path

import pytest

from framework.api_client import ApiClient
from framework.config import load_settings
from framework.notifier import build_summary, publish
from framework.pages import LoginPage

REPORT_DIR = Path(__file__).resolve().parents[1] / "reports"
_RUN = {"start": time.time(), "stats": {}, "failed": [], "settings": None}


def pytest_addoption(parser):
    parser.addoption("--env", action="store", default=None,
                     help="environment name from config/environments (default: TEST_ENV or 'local')")


# ----------------------------------------------------------------- settings
@pytest.fixture(scope="session")
def settings(pytestconfig):
    s = load_settings(pytestconfig.getoption("--env"))
    _RUN["settings"] = s
    return s


@pytest.fixture(scope="session")
def base_url(settings):
    """Overrides pytest-playwright's base_url so page.goto('/path') works."""
    return settings.base_url


# ---------------------------------------------------------------------- api
@pytest.fixture(scope="session")
def api(settings) -> ApiClient:
    """API client logged in as admin. Resets demo data once per session."""
    client = ApiClient(settings.api_url).login(settings.admin_email, settings.admin_password)
    client.reset()
    return client


@pytest.fixture(scope="session")
def viewer_api(settings) -> ApiClient:
    return ApiClient(settings.api_url).login(settings.viewer_email, settings.viewer_password)


@pytest.fixture
def anon_api(settings) -> ApiClient:
    return ApiClient(settings.api_url)


# ----------------------------------------------------------------------- ui
@pytest.fixture
def ui(page, settings):
    page.set_default_timeout(settings.timeout_ms)
    return page


@pytest.fixture
def admin_page(ui, settings, api):
    """A browser page already signed in as admin."""
    LoginPage(ui, settings.base_url).open().login(settings.admin_email, settings.admin_password)
    ui.wait_for_url("**/dashboard")
    return ui


@pytest.fixture
def viewer_page(ui, settings, api):
    LoginPage(ui, settings.base_url).open().login(settings.viewer_email, settings.viewer_password)
    ui.wait_for_url("**/dashboard")
    return ui


# --------------------------------------------------------------- reporting
def pytest_html_report_title(report):
    report.title = "QA Automation Showcase — Test Report"


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    env = config.getoption("--env") or "local"
    meta = getattr(config, "stash", None)
    try:
        from pytest_metadata.plugin import metadata_key
        config.stash[metadata_key]["Environment"] = env
    except Exception:
        pass


def pytest_runtest_logreport(report):
    if report.when == "call" or (report.when == "setup" and report.outcome != "passed"):
        outcome = "error" if report.when == "setup" and report.failed else report.outcome
        _RUN["stats"][outcome] = _RUN["stats"].get(outcome, 0) + 1
        if report.failed:
            _RUN["failed"].append(report.nodeid)


def pytest_sessionfinish(session, exitstatus):
    if not _RUN["stats"]:
        return
    s = _RUN["settings"]
    summary = build_summary(s.name if s else "unknown", _RUN["stats"], time.time() - _RUN["start"], _RUN["failed"])
    try:
        publish(summary, s, REPORT_DIR)
    except Exception as exc:  # never fail the run because email failed
        print(f"[notifier] could not send summary: {exc}")
