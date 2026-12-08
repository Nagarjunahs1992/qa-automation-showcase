"""Networks list regression: search, delete, empty state, UI/API consistency, session."""
import pytest
from playwright.sync_api import expect

from framework.data import unique_name, unique_vlan
from framework.pages import DashboardPage, LoginPage, NetworksPage

pytestmark = [pytest.mark.regression, pytest.mark.ui, pytest.mark.network]


@pytest.fixture
def seeded_network(api):
    """Create a network through the API so the UI test starts from a known state."""
    name = unique_name("REG")
    net = api.create_network(name=name, vlan=unique_vlan(), ssid=f"{name}-ssid", security="open").json()
    yield net
    api.delete_network(net["id"])


def test_search_filters_the_list(admin_page, settings, seeded_network):
    """Searching by name shows only matching rows."""
    page = NetworksPage(admin_page, settings.base_url).open().search(seeded_network["name"])
    expect(page.rows).to_have_count(1)
    expect(page.row(seeded_network["name"])).to_be_visible()


def test_search_with_no_match_shows_empty_state(admin_page, settings):
    """A search with no results shows a friendly empty state."""
    page = NetworksPage(admin_page, settings.base_url).open().search("zz-no-such-network")
    expect(admin_page.get_by_test_id("empty-state")).to_have_text("No networks found")
    expect(page.rows).to_have_count(0)


def test_delete_network_from_ui(admin_page, settings, api, seeded_network):
    """Deleting a network in the UI removes it from the list and from the API."""
    page = NetworksPage(admin_page, settings.base_url).open().delete(seeded_network["name"])
    expect(page.row(seeded_network["name"])).to_have_count(0)
    assert seeded_network["name"] not in [n["name"] for n in api.list_networks()]


def test_dashboard_count_matches_api(admin_page, settings, api):
    """The dashboard 'Networks' tile matches the count returned by the API."""
    dash = DashboardPage(admin_page, settings.base_url).open()
    assert dash.tile("networks") == len(api.list_networks())


def test_logout_protects_pages(admin_page, settings):
    """After logout, opening a protected page redirects to login."""
    NetworksPage(admin_page, settings.base_url).open().logout()
    admin_page.goto(settings.base_url + "/networks")
    expect(admin_page).to_have_url(f"{settings.base_url}/login")
