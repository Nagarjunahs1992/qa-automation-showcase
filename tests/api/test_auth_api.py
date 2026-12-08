"""API authentication and authorization (RBAC) checks."""
import pytest

pytestmark = [pytest.mark.api, pytest.mark.regression]


def test_login_returns_token(anon_api, settings):
    """Valid credentials return a token and the user's role."""
    r = anon_api.request("POST", "/auth/login", json={"email": settings.admin_email, "password": settings.admin_password})
    assert r.status_code == 200
    assert len(r.json()["token"]) == 32
    assert r.json()["role"] == "admin"


@pytest.mark.parametrize("email,password", [
    ("admin@netdash.demo", "bad"), ("nobody@netdash.demo", "Demo@1234"), ("", "")],
    ids=["wrong-password", "unknown-user", "empty"])
def test_login_rejects_bad_credentials(anon_api, email, password):
    """Wrong, unknown or empty credentials are rejected with 401."""
    r = anon_api.request("POST", "/auth/login", json={"email": email, "password": password})
    assert r.status_code == 401


def test_requests_without_token_are_rejected(anon_api):
    """Protected endpoints return 401 when no bearer token is sent."""
    assert anon_api.request("GET", "/networks").status_code == 401


def test_viewer_cannot_create_network(viewer_api):
    """A read-only viewer gets 403 when trying to create a network."""
    r = viewer_api.create_network(name="Viewer-Net", vlan=999, ssid="x", security="open")
    assert r.status_code == 403


def test_viewer_can_read_networks(viewer_api):
    """A read-only viewer can still list networks."""
    r = viewer_api.request("GET", "/networks")
    assert r.status_code == 200 and r.json()["count"] >= 1
