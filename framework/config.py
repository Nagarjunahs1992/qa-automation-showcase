"""Environment-driven configuration.

Pick an environment with `pytest --env local` (reads config/environments/local.env)
or point at any file with the ENV_FILE variable (this is how the test runner UI
passes a decrypted environment file to a run).
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
ENV_DIR = ROOT / "config" / "environments"


@dataclass(frozen=True)
class Settings:
    name: str
    base_url: str
    admin_email: str
    admin_password: str
    viewer_email: str
    viewer_password: str
    timeout_ms: int = 10_000
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    notify_to: str = ""

    @property
    def api_url(self) -> str:
        return self.base_url.rstrip("/") + "/api"


def load_settings(env_name: str | None = None) -> Settings:
    env_file = os.getenv("ENV_FILE")
    if env_file:
        path = Path(env_file)
        name = os.getenv("ENV_NAME", path.stem)
    else:
        name = env_name or os.getenv("TEST_ENV", "local")
        path = ENV_DIR / f"{name}.env"
    if not path.exists():
        available = ", ".join(p.stem for p in ENV_DIR.glob("*.env"))
        raise FileNotFoundError(f"Environment file not found: {path}. Available: {available}")
    raw = {k: v for k, v in dotenv_values(path).items() if v is not None}
    # real environment variables override the file (useful for secrets in CI)
    raw.update({k: v for k, v in os.environ.items() if k in raw})
    return Settings(
        name=name,
        base_url=raw["BASE_URL"],
        admin_email=raw["ADMIN_EMAIL"],
        admin_password=raw["ADMIN_PASSWORD"],
        viewer_email=raw.get("VIEWER_EMAIL", ""),
        viewer_password=raw.get("VIEWER_PASSWORD", ""),
        timeout_ms=int(raw.get("TIMEOUT_MS", 10_000)),
        smtp_host=raw.get("SMTP_HOST", ""),
        smtp_port=int(raw.get("SMTP_PORT", 587)),
        smtp_user=raw.get("SMTP_USER", ""),
        smtp_password=raw.get("SMTP_PASSWORD", ""),
        notify_to=raw.get("NOTIFY_TO", ""),
    )
