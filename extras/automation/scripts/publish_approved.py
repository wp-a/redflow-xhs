#!/usr/bin/env python3

import argparse
import json
import os
from pathlib import Path
from urllib import error, request

from common import (
    APPROVED_DIR,
    FAILED_DIR,
    MANUAL_READY_DIR,
    OUTBOX_DIR,
    PUBLISHED_DIR,
    ensure_dirs,
    iso_now,
    list_json_files,
    read_json,
    write_json,
)


def build_manual_package(path: Path, payload: dict) -> Path:
    md_path = path / f"{payload['id']}.md"
    lines = [
        f"# {payload.get('title', '')}",
        "",
        f"封面文案：{payload.get('cover_text', '')}",
        "",
        payload.get("body", ""),
        "",
        " ".join(payload.get("hashtags", [])),
        "",
        "发布后回填命令：",
        f"python3 extras/automation/scripts/mark_manual_published.py --id {payload['id']} --note-url <小红书笔记链接>",
    ]
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return md_path


def publish_via_webhook(url: str, payload: dict, timeout: int):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = request.Request(
        url,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    with request.urlopen(req, timeout=timeout) as resp:
        response_text = resp.read().decode("utf-8", errors="replace")
        return resp.status, response_text


def main():
    parser = argparse.ArgumentParser(description="Dispatch approved drafts.")
    parser.add_argument(
        "--mode",
        choices=["manual", "webhook"],
        default=os.getenv("XHS_PUBLISH_MODE", "manual"),
        help="Publish mode. Defaults to XHS_PUBLISH_MODE env.",
    )
    parser.add_argument(
        "--webhook-url",
        default=os.getenv("XHS_PUBLISH_WEBHOOK_URL", ""),
        help="Webhook URL for automated publishing.",
    )
    parser.add_argument(
        "--timeout-seconds",
        type=int,
        default=int(os.getenv("XHS_PUBLISH_TIMEOUT_SECONDS", "12")),
        help="Webhook timeout seconds.",
    )
    args = parser.parse_args()

    ensure_dirs()
    approved_files = list_json_files(APPROVED_DIR)
    if not approved_files:
        print("approved=0")
        print("dispatched=0")
        return

    dispatched = 0
    failed = 0
    manual_ready = 0

    for src in approved_files:
        payload = read_json(src)
        payload["dispatch_started_at"] = iso_now()

        if args.mode == "manual":
            payload["status"] = "manual_ready"
            payload["manual_ready_at"] = iso_now()
            target = MANUAL_READY_DIR / src.name
            write_json(target, payload)
            build_manual_package(OUTBOX_DIR, payload)
            src.unlink()
            dispatched += 1
            manual_ready += 1
            continue

        if not args.webhook_url:
            payload["status"] = "dispatch_failed"
            payload["dispatch_error"] = "XHS_PUBLISH_WEBHOOK_URL is empty"
            write_json(FAILED_DIR / src.name, payload)
            src.unlink()
            failed += 1
            continue

        try:
            status, response_text = publish_via_webhook(
                args.webhook_url, payload, args.timeout_seconds
            )
            payload["webhook_status"] = status
            payload["webhook_response"] = response_text[:1200]
            if 200 <= status < 300:
                payload["status"] = "published"
                payload["published_at"] = iso_now()
                write_json(PUBLISHED_DIR / src.name, payload)
                src.unlink()
                dispatched += 1
            else:
                payload["status"] = "dispatch_failed"
                payload["dispatch_error"] = f"webhook status={status}"
                write_json(FAILED_DIR / src.name, payload)
                src.unlink()
                failed += 1
        except (error.URLError, TimeoutError, ValueError) as exc:
            payload["status"] = "dispatch_failed"
            payload["dispatch_error"] = str(exc)
            write_json(FAILED_DIR / src.name, payload)
            src.unlink()
            failed += 1

    print(f"approved={len(approved_files)}")
    print(f"dispatched={dispatched}")
    print(f"manual_ready={manual_ready}")
    print(f"failed={failed}")
    print(f"mode={args.mode}")


if __name__ == "__main__":
    main()
