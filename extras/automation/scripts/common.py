#!/usr/bin/env python3

import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
PENDING_DIR = DATA_DIR / "pending"
APPROVED_DIR = DATA_DIR / "approved"
REJECTED_DIR = DATA_DIR / "rejected"
MANUAL_READY_DIR = DATA_DIR / "manual_ready"
PUBLISHED_DIR = DATA_DIR / "published"
FAILED_DIR = DATA_DIR / "failed"
OUTBOX_DIR = DATA_DIR / "outbox"
LOGS_DIR = BASE_DIR / "logs"
TEMP_RENDER_DIR = BASE_DIR / "temp_render"
PROFILE_PATH = BASE_DIR / "profile.json"
PROFILE_EXAMPLE_PATH = BASE_DIR / "profile.example.json"


def now_shanghai() -> datetime:
    return datetime.now(ZoneInfo("Asia/Shanghai"))


def iso_now() -> str:
    return now_shanghai().isoformat(timespec="seconds")


def ensure_dirs() -> None:
    for path in [
        PENDING_DIR,
        APPROVED_DIR,
        REJECTED_DIR,
        MANUAL_READY_DIR,
        PUBLISHED_DIR,
        FAILED_DIR,
        OUTBOX_DIR,
        LOGS_DIR,
        TEMP_RENDER_DIR,
    ]:
        path.mkdir(parents=True, exist_ok=True)


def read_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")


def load_profile() -> dict:
    path = PROFILE_PATH if PROFILE_PATH.exists() else PROFILE_EXAMPLE_PATH
    return read_json(path)


def list_json_files(path: Path):
    return sorted(path.glob("*.json"))
