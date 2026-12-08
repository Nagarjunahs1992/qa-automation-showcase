"""Edge devices & AI scenarios: lifecycle with asynchronous states (poll, don't sleep)."""
import pytest
from playwright.sync_api import expect

from framework.api_client import wait_until
from framework.data import unique_serial
from framework.pages import DevicesPage

pytestmark = [pytest.mark.edge, pytest.mark.regression]


@pytest.fixture
def camera(api):
    """A registered, online camera device."""
    dev = api.register_device(serial=unique_serial(), type="camera", name="Lobby Cam").json()
    api.heartbeat(dev["id"])
    return api.get_device(dev["id"])


@pytest.mark.api
def test_device_moves_from_provisioning_to_online(api):
    """A new device starts 'provisioning' and becomes 'online' after its first heartbeat."""
    dev = api.register_device(serial=unique_serial(), type="ap", name="AP-1").json()
    assert dev["status"] == "provisioning"
    api.heartbeat(dev["id"])
    assert api.get_device(dev["id"])["status"] == "online"


@pytest.mark.api
def test_duplicate_serial_is_rejected(api):
    """The same serial number cannot be registered twice."""
    serial = unique_serial()
    assert api.register_device(serial=serial, type="switch", name="SW-1").status_code == 201
    assert api.register_device(serial=serial, type="switch", name="SW-2").status_code == 409


@pytest.mark.api
@pytest.mark.parametrize("serial", ["abcd-1234", "ABCD1234", "ABC-12345", ""], ids=["lowercase", "no-dash", "wrong-split", "empty"])
def test_serial_format_is_validated(api, serial):
    """Serial must match XXXX-XXXX (uppercase letters/digits)."""
    assert api.register_device(serial=serial, type="ap", name="bad").status_code == 422


@pytest.mark.api
def test_ai_scenario_deploys_and_becomes_active(api, camera):
    """Deploying an AI scenario returns 'deploying', then becomes 'active' (polled with timeout)."""
    r = api.deploy_scenario(camera["id"], scenario="people_count", model="detector-lite", confidence=0.6)
    assert r.status_code == 202 and r.json()["scenario"]["status"] == "deploying"
    final = wait_until(lambda: api.get_device(camera["id"])["scenario"]["status"] == "active" and
                       api.get_device(camera["id"]), timeout=10, message="scenario to become active")
    assert final["scenario"]["scenario"] == "people_count"


@pytest.mark.api
def test_ai_scenario_rejected_on_non_camera(api):
    """AI scenarios are only allowed on camera devices."""
    ap = api.register_device(serial=unique_serial(), type="ap", name="AP-2").json()
    api.heartbeat(ap["id"])
    r = api.deploy_scenario(ap["id"], scenario="intrusion", confidence=0.5)
    assert r.status_code == 422


@pytest.mark.api
def test_ai_scenario_requires_online_device(api):
    """A camera that has not checked in yet cannot receive a scenario."""
    cam = api.register_device(serial=unique_serial(), type="camera", name="Offline Cam").json()
    assert api.deploy_scenario(cam["id"], scenario="intrusion", confidence=0.5).status_code == 409


@pytest.mark.api
@pytest.mark.parametrize("confidence,expected", [(0.09, 422), (0.1, 202), (0.99, 202), (1.0, 422)],
                         ids=["below-min", "min", "max", "above-max"])
def test_confidence_threshold_boundaries(api, camera, confidence, expected):
    """Model confidence threshold accepts 0.1–0.99."""
    assert api.deploy_scenario(camera["id"], scenario="intrusion", confidence=confidence).status_code == expected


@pytest.mark.ui
def test_device_status_visible_in_ui(admin_page, settings, camera):
    """The devices page shows the online status reported by the API."""
    page = DevicesPage(admin_page, settings.base_url).open()
    expect(page.status_of(camera["serial"])).to_have_text("online")
