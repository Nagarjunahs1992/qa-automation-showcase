"""Smoke suite: is the application up, reachable and usable at all?"""
import pytest
from playwright.sync_api import expect

from framework.pages import DashboardPage, LoginPage

pytestmark = pytest.mark.smoke


@pytest.mark.api
def test_health_endpoint(anon_api):
    """Health endpoint returns status ok and a version number."""
    r = anon_api.request("GET", "/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
    assert r.json()["version"]


@pytest.mark.ui
def test_admin_can_log_in_and_see_dashboard(ui, settings, api):
    """Admin signs in with valid credentials and lands on the dashboard with tiles."""
    LoginPage(ui, settings.base_url).open().login(settings.admin_email, settings.admin_password)
    dash = DashboardPage(ui, settings.base_url).should_be_open("Dashboard")
    assert dash.tile("networks") >= 0
    expect(ui.get_by_test_id("current-user")).to_have_text(settings.admin_email)


@pytest.mark.ui
def test_invalid_login_shows_error(ui, settings):
    """Wrong password shows a clear error and keeps the user on the login page."""
    login = LoginPage(ui, settings.base_url).open().login(settings.admin_email, "wrong-password")
    expect(login.error).to_have_text("Invalid email or password")
    expect(ui).to_have_url(f"{settings.base_url}/login")
