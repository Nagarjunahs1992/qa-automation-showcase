# QA Automation Showcase

[![tests](https://github.com/Nagarjunahs1992/qa-automation-showcase/actions/workflows/tests.yml/badge.svg)](https://github.com/Nagarjunahs1992/qa-automation-showcase/actions/workflows/tests.yml)

A Python + Playwright + pytest framework for **UI, API and edge-device testing**, built the way I build
frameworks for real teams: page objects, environment-driven config, data-driven tests, folder-based suites,
CI/CD with published reports, plus security (OWASP ZAP), performance (k6) and AI-assisted test design.

It runs completely offline against **NetDash Demo**, a small fake network-management app included in this repo,
so anyone can clone it and see it work in two minutes.

**Live test report:** https://nagarjunahs1992.github.io/qa-automation-showcase/
**Companion repo:** [qa-runner-showcase](https://github.com/Nagarjunahs1992/qa-runner-showcase), a web UI that lets anyone on a team run this suite.

> Everything here was written from scratch for this public showcase. The demo app, data and feature are fictional.
> No employer or customer code, data or systems are included.

---

## What it covers

| Suite | Folder | What it shows |
|---|---|---|
| Smoke | `tests/smoke` | App up, login works, invalid login handled |
| API | `tests/api` | Auth, RBAC (admin vs viewer), CRUD, boundary values, conflicts |
| Network creation | `tests/network_creation` | Data-driven UI tests from JSON (valid + invalid cases) |
| Regression | `tests/regression` | Search, delete, empty state, UI-vs-API consistency, session |
| Edge devices & AI | `tests/edge` | Device lifecycle, async AI-scenario deployment polled with timeouts, boundaries |

**50 tests**, all passing in about 10 seconds locally.

## Architecture

```mermaid
flowchart LR
  T[tests/<br>smoke · api · network_creation<br>regression · edge] --> F
  subgraph F[framework/]
    C[config.py<br>env files] --- A[api_client.py<br>REST + wait_until]
    A --- P[pages/<br>page objects]
    P --- D[data/<br>JSON test data]
  end
  F --> SUT[(NetDash Demo<br>UI + REST API)]
  T --> R[reports/<br>HTML · JUnit · screenshots · summary.md]
  R --> E[Email summary<br>optional SMTP]
  CI[GitHub Actions] --> T
  R --> GP[GitHub Pages<br>live report]
```

## Run it

```bash
git clone https://github.com/Nagarjunahs1992/qa-automation-showcase.git
cd qa-automation-showcase
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium

./scripts/run_demo_app.sh            # terminal 1: app on http://127.0.0.1:8000
pytest                               # terminal 2: full suite
```

Useful variations:

```bash
pytest -m smoke                       # by marker
pytest tests/edge                     # by folder
pytest --env ci                       # another environment file
pytest --headed --slowmo 300          # watch the browser
ENV_FILE=/path/to/any.env pytest      # any env file (used by the runner UI)
```

Reports land in `reports/`: `report.html`, `junit.xml`, `summary.md` and screenshots of any failures.

## Project layout

```
demo_app/                 NetDash Demo (FastAPI + Jinja) — the system under test
framework/
  config.py               environment loading (config/environments/*.env or ENV_FILE)
  api_client.py           REST client + wait_until() for async states
  pages/                  page objects (data-testid locators only)
  data/                   JSON test data
  notifier.py             run summary → reports/summary.md (+ email if SMTP set)
tests/                    smoke · api · network_creation · regression · edge
config/environments/      local.env · ci.env · staging.env.example
perf/networks_load.js     k6 load test with thresholds
ai-test-design/           PRD → prompt → AI draft → review notes → final suite
.github/workflows/        tests + Pages report · ZAP baseline + k6 (weekly)
```

## Design decisions

- **Folder = suite, marker = intent.** Folders keep large suites navigable (and let the runner UI show counts per folder); markers allow cross-cutting runs like `-m "api and edge"`.
- **`data-testid` locators only.** UI tests don't break when text or layout changes.
- **Set up through the API, assert through the UI.** UI tests create their data via the API, which is faster and less flaky, then verify what the user sees.
- **Poll, never sleep.** Async device and AI states use `wait_until()` with a timeout and a clear failure message.
- **Every test has a one-line docstring.** It doubles as the test description in reports and in the runner UI.
- **Environments are files, secrets are not committed.** Shared environment files are git-ignored. CI can override any value with environment variables.
- **Reporting is for people.** HTML for detail, JUnit for CI, and a short `summary.md` for email and the GitHub job page.
- **AI drafts, humans decide.** See [`ai-test-design/`](ai-test-design/) for a worked example of what a review catches.

## Security & performance

- `security-and-perf.yml` runs an **OWASP ZAP baseline scan** and a **k6 load test** (p95 < 300 ms, < 1 % errors) weekly or on demand.
- Run k6 locally: `k6 run perf/networks_load.js`

---

Built by **Nagarjuna H S**, QA Manager · [Portfolio](https://nagarjunahs1992.github.io/portfolio) · [LinkedIn](https://www.linkedin.com/in/nagarjuna-hs/)
