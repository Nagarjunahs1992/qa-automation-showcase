"""Thin, typed-ish wrapper around the REST API used by API tests and for test setup."""
from __future__ import annotations

import time
from typing import Any, Callable

import requests


class ApiClient:
    def __init__(self, api_url: str, timeout: float = 10):
        self.api_url = api_url.rstrip("/")
        self.session = requests.Session()
        self.timeout = timeout

    # -- low level -----------------------------------------------------------
    def request(self, method: str, path: str, **kw) -> requests.Response:
        return self.session.request(method, f"{self.api_url}{path}", timeout=self.timeout, **kw)

    def login(self, email: str, password: str) -> "ApiClient":
        r = self.request("POST", "/auth/login", json={"email": email, "password": password})
        r.raise_for_status()
        self.session.headers["Authorization"] = f"Bearer {r.json()['token']}"
        return self

    # -- domain helpers --------------------------------------------------------
    def reset(self) -> None:
        self.request("POST", "/test/reset").raise_for_status()

    def create_network(self, **payload: Any) -> requests.Response:
        return self.request("POST", "/networks", json=payload)

    def list_networks(self, q: str = "") -> list[dict]:
        r = self.request("GET", "/networks", params={"q": q} if q else None)
        r.raise_for_status()
        return r.json()["items"]

    def delete_network(self, nid: int) -> requests.Response:
        return self.request("DELETE", f"/networks/{nid}")

    def register_device(self, **payload: Any) -> requests.Response:
        return self.request("POST", "/devices", json=payload)

    def heartbeat(self, did: int) -> requests.Response:
        return self.request("POST", f"/devices/{did}/heartbeat")

    def get_device(self, did: int) -> dict:
        r = self.request("GET", f"/devices/{did}")
        r.raise_for_status()
        return r.json()

    def deploy_scenario(self, did: int, **payload: Any) -> requests.Response:
        return self.request("POST", f"/devices/{did}/scenario", json=payload)


def wait_until(check: Callable[[], Any], timeout: float = 10, interval: float = 0.25, message: str = "condition"):
    """Poll until `check()` returns a truthy value. Used for async device/AI states."""
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        last = check()
        if last:
            return last
        time.sleep(interval)
    raise TimeoutError(f"Timed out after {timeout}s waiting for {message}; last value: {last!r}")
