from __future__ import annotations

from playwright.sync_api import Locator

from .base_page import BasePage


class DevicesPage(BasePage):
    path = "/devices"

    def status_of(self, serial: str) -> Locator:
        return self.page.locator(f'[data-testid="device-row"][data-serial="{serial}"] [data-testid="device-status"]')
