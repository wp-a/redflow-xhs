#!/usr/bin/env python3

import argparse
from typing import Optional

from common import APPROVED_DIR, PENDING_DIR, REJECTED_DIR, iso_now, read_json, write_json


def move_draft(post_id: str, action: str, reason: Optional[str]):
    source = PENDING_DIR / f"{post_id}.json"
    if not source.exists():
        raise FileNotFoundError(f"Draft not found in pending queue: {source}")

    payload = read_json(source)
    payload["reviewed_at"] = iso_now()
    payload["review_action"] = action
    if reason:
        payload["review_reason"] = reason

    if action == "approve":
        payload["status"] = "approved"
        target = APPROVED_DIR / source.name
    else:
        payload["status"] = "rejected"
        target = REJECTED_DIR / source.name

    write_json(target, payload)
    source.unlink()
    return target, payload


def main():
    parser = argparse.ArgumentParser(description="Approve or reject a draft post.")
    parser.add_argument("--id", required=True, help="Draft id, e.g. xhs-20260402-001")
    parser.add_argument("--action", required=True, choices=["approve", "reject"], help="Review action.")
    parser.add_argument("--reason", default="", help="Optional review reason.")
    args = parser.parse_args()

    target, payload = move_draft(args.id, args.action, args.reason.strip() or None)
    print(f"action={args.action}")
    print(f"id={payload['id']}")
    print(f"status={payload['status']}")
    print(f"target={target}")


if __name__ == "__main__":
    main()
