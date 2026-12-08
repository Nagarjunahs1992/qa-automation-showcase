from __future__ import annotations

from .base_page import BasePage


class LoginPage(BasePage):
    path = "/login"

    def login(self, email: str, password: str):
        self.tid("email").fill(email)
        self.tid("password").fill(password)
        self.tid("login-submit").click()
        return self

    @property
    def error(self):
        return self.tid("login-error")
