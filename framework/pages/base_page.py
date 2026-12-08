"""Base page: shared navigation and locator helpers. Locators use data-testid only."""
from __future__ import annotations

from playwright.sync_api import Locator, Page, expect


class BasePage:
    path = "/"

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url.rstrip("/")

    def tid(self, test_id: str) -> Locator:
        return self.page.get_by_test_id(test_id)

    def open(self):
        self.page.goto(self.base_url + self.path)
        return self

    @property
    def title(self) -> Locator:
        return self.tid("page-title")

    def should_be_open(self, heading: str):
        expect(self.title).to_have_text(heading)
        return self

    def go_to(self, section: str):
        self.tid(f"nav-{section}").click()

    def logout(self):
        self.tid("logout").click()
