"""Test data helpers: JSON data files plus unique values so tests never collide."""
from __future__ import annotations

import json
import random
import string
import uuid
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"


def load(name: str):
    return json.loads((DATA_DIR / name).read_text())


def unique_name(prefix: str = "QA") -> str:
    return f"{prefix}-{uuid.uuid4().hex[:6]}"


def unique_vlan() -> int:
    return random.randint(100, 4000)


def unique_serial() -> str:
    pick = lambda: "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"{pick()}-{pick()}"
