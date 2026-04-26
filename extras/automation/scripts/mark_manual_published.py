#!/usr/bin/env python3

import argparse

from common import MANUAL_READY_DIR, PUBLISHED_DIR, iso_now, read_json, write_json


def main():
    parser = argparse.ArgumentParser(description="Mark manual post as published.")
    parser.add_argument("--id", required=True, help="Draft id.")
    parser.add_argument("--note-url", required=True, help="Published note URL.")
    args = parser.parse_args()

    source = MANUAL_READY_DIR / f"{args.id}.json"
    if not source.exists():
        raise FileNotFoundError(f"Draft not found in manual_ready queue: {source}")

    payload = read_json(source)
    payload["status"] = "published"
    payload["published_at"] = iso_now()
    payload["publish_mode"] = "manual"
    payload["note_url"] = args.note_url.strip()

    target = PUBLISHED_DIR / source.name
    write_json(target, payload)
    source.unlink()

    print(f"id={payload['id']}")
    print("status=published")
    print(f"target={target}")


if __name__ == "__main__":
    main()
