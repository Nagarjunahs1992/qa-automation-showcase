"""Network creation through the UI — data-driven from framework/data/networks.json."""
import pytest
from playwright.sync_api import expect

from framework.data import load, unique_name, unique_vlan
from framework.pages import NetworkFormPage, NetworksPage

DATA = load("networks.json")
pytestmark = [pytest.mark.ui, pytest.mark.network]


@pytest.mark.regression
@pytest.mark.parametrize("case", DATA["valid"], ids=[c["id"] for c in DATA["valid"]])
def test_create_valid_network(admin_page, settings, case):
    """Admin creates a network with valid data; it appears in the list with a success message."""
    name = f'{case["name"]}-{unique_name("")[1:]}'
    form = NetworksPage(admin_page, settings.base_url).open().add()
    form.fill(name=name, vlan=unique_vlan(), ssid=case["ssid"], security=case["security"],
              passphrase=case["passphrase"]).save()
    networks = NetworksPage(admin_page, settings.base_url)
    expect(networks.toast).to_contain_text(name)
    expect(networks.row(name)).to_be_visible()
    expect(networks.row(name)).to_contain_text(case["security"].upper())


@pytest.mark.regression
@pytest.mark.parametrize("case", DATA["invalid"], ids=[c["id"] for c in DATA["invalid"]])
def test_invalid_network_shows_validation_error(admin_page, settings, case):
    """Invalid input is rejected with a specific validation message and nothing is saved."""
    form = NetworkFormPage(admin_page, settings.base_url).open()
    form.fill(name=case["name"], vlan=case["vlan"], ssid=case["ssid"], security=case["security"],
              passphrase=case["passphrase"]).save()
    expect(form.errors.first).to_contain_text(case["error"])
    assert case["name"] not in NetworksPage(admin_page, settings.base_url).open().names()


def test_viewer_cannot_create_network_in_ui(viewer_page, settings):
    """A viewer opening the form gets a permission error on save."""
    form = NetworkFormPage(viewer_page, settings.base_url).open()
    form.fill(name="Viewer-UI", vlan=unique_vlan(), ssid="v", security="open").save()
    expect(form.errors.first).to_have_text("Only admins can create networks")
