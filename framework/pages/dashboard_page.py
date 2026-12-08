from __future__ import annotations

from .base_page import BasePage


class DashboardPage(BasePage):
    path = "/dashboard"

    def tile(self, name: str) -> int:
        return int(self.tid(f"tile-{name}").inner_text())
