"""Run summary: always written to reports/summary.md; emailed when SMTP settings exist."""
from __future__ import annotations

import smtplib
from email.message import EmailMessage
from pathlib import Path

from .config import Settings


def build_summary(env: str, stats: dict[str, int], duration: float, failed: list[str]) -> str:
    total = sum(stats.values())
    status = "PASSED" if not stats.get("failed") and not stats.get("error") else "FAILED"
    lines = [f"# Test run {status} — env: {env}", "",
             f"- Total: {total}", f"- Passed: {stats.get('passed', 0)}", f"- Failed: {stats.get('failed', 0)}",
             f"- Errors: {stats.get('error', 0)}", f"- Skipped: {stats.get('skipped', 0)}",
             f"- Duration: {duration:.1f}s"]
    if failed:
        lines += ["", "## Failed tests", *[f"- {f}" for f in failed]]
    return "\n".join(lines) + "\n"


def publish(summary: str, settings: Settings | None, report_dir: Path) -> None:
    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / "summary.md").write_text(summary)
    if not settings or not (settings.smtp_host and settings.notify_to):
        return
    msg = EmailMessage()
    msg["Subject"] = summary.splitlines()[0].lstrip("# ")
    msg["From"] = settings.smtp_user or "qa-bot@example.com"
    msg["To"] = settings.notify_to
    msg.set_content(summary)
    report = report_dir / "report.html"
    if report.exists():
        msg.add_attachment(report.read_bytes(), maintype="text", subtype="html", filename="report.html")
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=20) as s:
        s.starttls()
        if settings.smtp_user:
            s.login(settings.smtp_user, settings.smtp_password)
        s.send_message(msg)
