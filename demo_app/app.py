"""NetDash Demo — a small, fake network-management app used as the system under test.

It exists only so the automation framework has something realistic to test offline:
login, a dashboard, networks (VLAN / SSID / security) and edge devices with
asynchronous provisioning and AI-scenario deployment. All data is fake and in memory.

Run:  uvicorn demo_app.app:app --port 8000
"""
from __future__ import annotations

import secrets
import threading
import time
from pathlib import Path
from typing import Literal, Optional

from fastapi import Depends, FastAPI, Form, Header, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field, field_validator, model_validator

BASE = Path(__file__).parent
app = FastAPI(title="NetDash Demo API", version="1.0.0")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
templates = Jinja2Templates(directory=BASE / "templates")

# --------------------------------------------------------------------------- data
USERS = {"admin@netdash.demo": {"password": "Demo@1234", "role": "admin"},
         "viewer@netdash.demo": {"password": "View@1234", "role": "viewer"}}
TOKENS: dict[str, str] = {}          # token -> email
SESSIONS: dict[str, str] = {}        # session id -> email
LOCK = threading.Lock()
STATE: dict = {}

SCENARIO_DEPLOY_SECONDS = 1.5


def seed() -> None:
    STATE.clear()
    STATE.update(networks={}, devices={}, next_id=1)
    for name, vlan, ssid, sec in [("Corp-HQ", 10, "Corp-WiFi", "wpa3"),
                                  ("Guest", 20, "Guest-WiFi", "open")]:
        _add_network(name, vlan, ssid, sec, "Passw0rd!" if sec != "open" else None)


def _next_id() -> int:
    STATE["next_id"] += 1
    return STATE["next_id"] - 1


def _add_network(name, vlan, ssid, security, passphrase):
    nid = _next_id()
    STATE["networks"][nid] = dict(id=nid, name=name, vlan=vlan, ssid=ssid, security=security,
                                  has_passphrase=bool(passphrase))
    return STATE["networks"][nid]


seed()


# ------------------------------------------------------------------------ models
class NetworkIn(BaseModel):
    name: str = Field(min_length=3, max_length=32)
    vlan: int = Field(ge=1, le=4094)
    ssid: str = Field(min_length=1, max_length=32)
    security: Literal["open", "wpa2", "wpa3"]
    passphrase: Optional[str] = None

    @field_validator("name")
    @classmethod
    def name_chars(cls, v: str) -> str:
        if not all(c.isalnum() or c in "-_ " for c in v):
            raise ValueError("name may contain letters, digits, space, '-' and '_' only")
        return v.strip()

    @model_validator(mode="after")
    def passphrase_rules(self):
        if self.security == "open":
            if self.passphrase:
                raise ValueError("passphrase must be empty for open networks")
        elif not self.passphrase or not 8 <= len(self.passphrase) <= 63:
            raise ValueError("passphrase must be 8-63 characters for WPA2/WPA3")
        return self


class DeviceIn(BaseModel):
    serial: str = Field(pattern=r"^[A-Z0-9]{4}-[A-Z0-9]{4}$")
    type: Literal["ap", "switch", "camera"]
    name: str = Field(min_length=1, max_length=40)


class ScenarioIn(BaseModel):
    scenario: Literal["intrusion", "people_count", "ppe_detection"]
    model: Literal["detector-lite", "detector-pro"] = "detector-lite"
    confidence: float = Field(ge=0.1, le=0.99)


class LoginIn(BaseModel):
    email: str
    password: str


# ------------------------------------------------------------------------- auth
def current_user(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "missing bearer token")
    email = TOKENS.get(authorization.split(" ", 1)[1])
    if not email:
        raise HTTPException(401, "invalid token")
    return {"email": email, "role": USERS[email]["role"]}


def admin_only(user: dict = Depends(current_user)) -> dict:
    if user["role"] != "admin":
        raise HTTPException(403, "admin role required")
    return user


@app.post("/api/auth/login")
def api_login(body: LoginIn):
    user = USERS.get(body.email)
    if not user or user["password"] != body.password:
        raise HTTPException(401, "invalid credentials")
    token = secrets.token_hex(16)
    TOKENS[token] = body.email
    return {"token": token, "role": user["role"]}


# -------------------------------------------------------------------------- api
@app.get("/api/health")
def health():
    return {"status": "ok", "version": app.version}


@app.post("/api/test/reset", include_in_schema=False)
def reset():
    """Test hook: restore seed data so every run starts clean."""
    with LOCK:
        seed()
    return {"reset": True}


@app.get("/api/networks")
def list_networks(q: str = "", user: dict = Depends(current_user)):
    items = list(STATE["networks"].values())
    if q:
        items = [n for n in items if q.lower() in n["name"].lower() or q.lower() in n["ssid"].lower()]
    return {"count": len(items), "items": items}


@app.post("/api/networks", status_code=201)
def create_network(body: NetworkIn, user: dict = Depends(admin_only)):
    with LOCK:
        if any(n["name"].lower() == body.name.lower() for n in STATE["networks"].values()):
            raise HTTPException(409, "network name already exists")
        if any(n["vlan"] == body.vlan for n in STATE["networks"].values()):
            raise HTTPException(409, "VLAN already in use")
        return _add_network(body.name, body.vlan, body.ssid, body.security, body.passphrase)


@app.get("/api/networks/{nid}")
def get_network(nid: int, user: dict = Depends(current_user)):
    if nid not in STATE["networks"]:
        raise HTTPException(404, "network not found")
    return STATE["networks"][nid]


@app.delete("/api/networks/{nid}", status_code=204)
def delete_network(nid: int, user: dict = Depends(admin_only)):
    with LOCK:
        if STATE["networks"].pop(nid, None) is None:
            raise HTTPException(404, "network not found")


@app.get("/api/devices")
def list_devices(user: dict = Depends(current_user)):
    return {"count": len(STATE["devices"]), "items": list(STATE["devices"].values())}


@app.post("/api/devices", status_code=201)
def register_device(body: DeviceIn, user: dict = Depends(admin_only)):
    with LOCK:
        if any(d["serial"] == body.serial for d in STATE["devices"].values()):
            raise HTTPException(409, "serial already registered")
        did = _next_id()
        STATE["devices"][did] = dict(id=did, serial=body.serial, type=body.type, name=body.name,
                                     status="provisioning", last_seen=None, scenario=None)
        return STATE["devices"][did]


@app.post("/api/devices/{did}/heartbeat")
def heartbeat(did: int):
    """Called by the (simulated) device. Moves provisioning -> online."""
    dev = STATE["devices"].get(did)
    if not dev:
        raise HTTPException(404, "device not found")
    dev.update(status="online", last_seen=time.time())
    return dev


@app.get("/api/devices/{did}")
def get_device(did: int, user: dict = Depends(current_user)):
    dev = STATE["devices"].get(did)
    if not dev:
        raise HTTPException(404, "device not found")
    return dev


@app.post("/api/devices/{did}/scenario", status_code=202)
def deploy_scenario(did: int, body: ScenarioIn, user: dict = Depends(admin_only)):
    dev = STATE["devices"].get(did)
    if not dev:
        raise HTTPException(404, "device not found")
    if dev["type"] != "camera":
        raise HTTPException(422, "AI scenarios can only run on camera devices")
    if dev["status"] != "online":
        raise HTTPException(409, "device must be online")
    dev["scenario"] = dict(body.model_dump(), status="deploying")

    def finish():
        time.sleep(SCENARIO_DEPLOY_SECONDS)
        if dev.get("scenario"):
            dev["scenario"]["status"] = "active"

    threading.Thread(target=finish, daemon=True).start()
    return dev


# ---------------------------------------------------------------------------- ui
def ui_user(request: Request) -> Optional[str]:
    return SESSIONS.get(request.cookies.get("sid", ""))


def page(request: Request, name: str, **ctx):
    return templates.TemplateResponse(request, name, {"user": ui_user(request), **ctx})


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/dashboard")


@app.get("/login", response_class=HTMLResponse, include_in_schema=False)
def login_form(request: Request):
    return page(request, "login.html", error=None)


@app.post("/login", include_in_schema=False)
def login_submit(request: Request, email: str = Form(""), password: str = Form("")):
    user = USERS.get(email)
    if not user or user["password"] != password:
        return page(request, "login.html", error="Invalid email or password")
    sid = secrets.token_hex(16)
    SESSIONS[sid] = email
    resp = RedirectResponse("/dashboard", status_code=303)
    resp.set_cookie("sid", sid, httponly=True, samesite="lax")
    return resp


@app.get("/logout", include_in_schema=False)
def logout(request: Request):
    SESSIONS.pop(request.cookies.get("sid", ""), None)
    resp = RedirectResponse("/login", status_code=303)
    resp.delete_cookie("sid")
    return resp


def require_ui(request: Request):
    if not ui_user(request):
        raise HTTPException(307, headers={"Location": "/login"})


@app.get("/dashboard", response_class=HTMLResponse, include_in_schema=False)
def dashboard(request: Request):
    require_ui(request)
    devs = STATE["devices"].values()
    return page(request, "dashboard.html", networks=len(STATE["networks"]), devices=len(devs),
                online=sum(d["status"] == "online" for d in devs))


@app.get("/networks", response_class=HTMLResponse, include_in_schema=False)
def networks_page(request: Request, q: str = ""):
    require_ui(request)
    items = [n for n in STATE["networks"].values()
             if not q or q.lower() in n["name"].lower() or q.lower() in n["ssid"].lower()]
    return page(request, "networks.html", items=items, q=q)


@app.get("/networks/new", response_class=HTMLResponse, include_in_schema=False)
def new_network_form(request: Request):
    require_ui(request)
    return page(request, "network_form.html", errors=[], form={})


@app.post("/networks/new", include_in_schema=False)
def new_network_submit(request: Request, name: str = Form(""), vlan: str = Form(""), ssid: str = Form(""),
                       security: str = Form("wpa2"), passphrase: str = Form("")):
    require_ui(request)
    form = dict(name=name, vlan=vlan, ssid=ssid, security=security)
    if USERS[ui_user(request)]["role"] != "admin":
        return page(request, "network_form.html", errors=["Only admins can create networks"], form=form)
    try:
        body = NetworkIn(name=name, vlan=int(vlan) if vlan.strip().isdigit() else -1, ssid=ssid,
                         security=security, passphrase=passphrase or None)
    except Exception as exc:  # pydantic ValidationError
        msgs = [e["msg"].replace("Value error, ", "") + (f" ({e['loc'][0]})" if e.get("loc") else "")
                for e in getattr(exc, "errors", lambda: [{"msg": str(exc)}])()]
        return page(request, "network_form.html", errors=msgs, form=form)
    try:
        create_network(body, {"role": "admin"})
    except HTTPException as exc:
        return page(request, "network_form.html", errors=[exc.detail], form=form)
    return RedirectResponse(f"/networks?created={name}", status_code=303)


@app.post("/networks/{nid}/delete", include_in_schema=False)
def delete_network_ui(request: Request, nid: int):
    require_ui(request)
    STATE["networks"].pop(nid, None)
    return RedirectResponse("/networks", status_code=303)


@app.get("/devices", response_class=HTMLResponse, include_in_schema=False)
def devices_page(request: Request):
    require_ui(request)
    return page(request, "devices.html", items=list(STATE["devices"].values()))
