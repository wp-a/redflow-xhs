#!/usr/bin/env python3

import argparse

from common import (
    APPROVED_DIR,
    MANUAL_READY_DIR,
    PENDING_DIR,
    PUBLISHED_DIR,
    list_json_files,
    read_json,
)


def load_titles(path, limit):
    items = []
    for file_path in list_json_files(path)[:limit]:
        payload = read_json(file_path)
        items.append((payload.get("id", file_path.stem), payload.get("title", "")))
    return items


def main():
    parser = argparse.ArgumentParser(description="Show queue status.")
    parser.add_argument("--limit", type=int, default=10, help="Max rows per queue.")
    args = parser.parse_args()

    pending = list_json_files(PENDING_DIR)
    approved = list_json_files(APPROVED_DIR)
    manual_ready = list_json_files(MANUAL_READY_DIR)
    published = list_json_files(PUBLISHED_DIR)

    print("queue_status")
    print(f"pending={len(pending)}")
    print(f"approved={len(approved)}")
    print(f"manual_ready={len(manual_ready)}")
    print(f"published={len(published)}")

    print("\nTop pending:")
    for post_id, title in load_titles(PENDING_DIR, args.limit):
        print(f"- {post_id} | {title}")

    print("\nTop approved:")
    for post_id, title in load_titles(APPROVED_DIR, args.limit):
        print(f"- {post_id} | {title}")

    print("\nTop manual_ready:")
    for post_id, title in load_titles(MANUAL_READY_DIR, args.limit):
        print(f"- {post_id} | {title}")


if __name__ == "__main__":
    main()
