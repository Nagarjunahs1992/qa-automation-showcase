from __future__ import annotations

from playwright.sync_api import Locator

from .base_page import BasePage


class NetworksPage(BasePage):
    path = "/networks"

    @property
    def rows(self) -> Locator:
        return self.tid("network-row")

    def row(self, name: str) -> Locator:
        return self.page.locator(f'[data-testid="network-row"][data-name="{name}"]')

    def names(self) -> list[str]:
        return [n.strip() for n in self.rows.locator(".name").all_inner_texts()]

    def search(self, text: str):
        self.tid("search").fill(text)
        self.tid("search-submit").click()
        return self

    def delete(self, name: str):
        self.tid(f"delete-{name}").click()
        return self

    def add(self) -> "NetworkFormPage":
        self.tid("add-network").click()
        return NetworkFormPage(self.page, self.base_url)

    @property
    def toast(self) -> Locator:
        return self.tid("toast")


class NetworkFormPage(BasePage):
    path = "/networks/new"

    def fill(self, name: str = "", vlan: str | int = "", ssid: str = "", security: str = "wpa2", passphrase: str = ""):
        self.tid("net-name").fill(name)
        self.tid("net-vlan").fill(str(vlan))
        self.tid("net-ssid").fill(ssid)
        self.tid("net-security").select_option(security)
        self.tid("net-passphrase").fill(passphrase)
        return self

    def save(self):
        self.tid("net-save").click()
        return self

    @property
    def errors(self) -> Locator:
        return self.tid("form-error")
