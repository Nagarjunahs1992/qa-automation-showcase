"""Networks REST API: CRUD, validation boundaries and conflicts."""
import pytest

from framework.data import unique_name, unique_vlan

pytestmark = [pytest.mark.api, pytest.mark.network, pytest.mark.regression]


def payload(**over):
    base = dict(name=unique_name("API"), vlan=unique_vlan(), ssid="API-SSID", security="wpa2", passphrase="Passw0rd!")
    base.update(over)
    return base


def test_create_get_delete_network(api):
    """A created network can be fetched by id and then deleted (404 afterwards)."""
    r = api.create_network(**payload())
    assert r.status_code == 201
    net = r.json()
    assert net["has_passphrase"] is True and "passphrase" not in net
    assert api.request("GET", f"/networks/{net['id']}").json()["name"] == net["name"]
    assert api.delete_network(net["id"]).status_code == 204
    assert api.request("GET", f"/networks/{net['id']}").status_code == 404


@pytest.mark.parametrize("vlan,expected", [(0, 422), (1, 201), (4094, 201), (4095, 422)],
                         ids=["vlan-0", "vlan-min", "vlan-max", "vlan-4095"])
def test_vlan_boundaries(api, vlan, expected):
    """VLAN accepts 1–4094 only (boundary value analysis)."""
    existing = {n["vlan"]: n["id"] for n in api.list_networks()}
    if vlan in existing:
        api.delete_network(existing[vlan])
    assert api.create_network(**payload(vlan=vlan)).status_code == expected


@pytest.mark.parametrize("length,expected", [(7, 422), (8, 201), (63, 201), (64, 422)],
                         ids=["pass-7", "pass-8", "pass-63", "pass-64"])
def test_wpa_passphrase_length(api, length, expected):
    """WPA2/WPA3 passphrase must be 8–63 characters."""
    assert api.create_network(**payload(passphrase="p" * length)).status_code == expected


def test_duplicate_name_is_rejected(api):
    """Network names are unique (case-insensitive) — duplicates return 409."""
    p = payload()
    assert api.create_network(**p).status_code == 201
    r = api.create_network(**payload(name=p["name"].upper()))
    assert r.status_code == 409 and "already exists" in r.json()["detail"]


def test_duplicate_vlan_is_rejected(api):
    """Two networks cannot share a VLAN — the second returns 409."""
    p = payload()
    assert api.create_network(**p).status_code == 201
    assert api.create_network(**payload(vlan=p["vlan"])).status_code == 409


def test_search_matches_name_or_ssid(api):
    """Search is case-insensitive and matches both name and SSID."""
    p = payload(ssid="Searchable-Ssid")
    api.create_network(**p)
    assert any(n["name"] == p["name"] for n in api.list_networks(q="searchable-ssid"))
    assert any(n["name"] == p["name"] for n in api.list_networks(q=p["name"].lower()))
