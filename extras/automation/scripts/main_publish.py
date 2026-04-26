#!/usr/bin/env python3

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional, Tuple, Union


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common import (
    FAILED_DIR,
    MANUAL_READY_DIR,
    OUTBOX_DIR,
    PENDING_DIR,
    PUBLISHED_DIR,
    TEMP_RENDER_DIR,
    ensure_dirs,
    iso_now,
    read_json,
    write_json,
)


AUTOMATION_DIR = SCRIPT_DIR.parent
ROOT_DIR = SCRIPT_DIR.parents[2]
PYTHON_EXE = sys.executable
SUPPORTED_THEMES = {
    "default",
    "editorial-tech",
    "playful-geometric",
    "neo-brutalism",
    "botanical",
    "professional",
    "retro",
    "terminal",
    "sketch",
}
SUPPORTED_RENDER_MODES = {"separator", "auto-fit", "auto-split", "dynamic"}
DEFAULT_THEME = os.getenv("XHS_RENDER_THEME", "playful-geometric")
DEFAULT_RENDER_MODE = os.getenv("XHS_RENDER_MODE", "separator")


def run_step(name: str, cmd: list[str]) -> str:
    print(f"\n[step] {name}")
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT_DIR)
    if result.stdout.strip():
        print(result.stdout.strip())
    if result.returncode != 0:
        if result.stderr.strip():
            print(result.stderr.strip())
        raise RuntimeError(f"{name} failed with exit code {result.returncode}")
    return result.stdout


def sort_card_image(path: Path) -> Tuple[int, Union[int, str]]:
    name = path.stem.lower()
    if name == "cover":
        return (0, 0)
    if name.startswith("card_"):
        try:
            return (1, int(name.split("_", 1)[1]))
        except ValueError:
            return (1, 9999)
    return (2, name)


def list_rendered_images(render_dir: Path) -> list[str]:
    images = [str(path) for path in sorted(render_dir.glob("*.png"), key=sort_card_image)]
    if not images:
        raise RuntimeError(f"no rendered images in {render_dir}")
    return images


def normalise_hashtags(raw_value) -> list[str]:
    if isinstance(raw_value, list):
        items = raw_value
    elif isinstance(raw_value, str):
        items = raw_value.split()
    else:
        items = []

    tags: list[str] = []
    for item in items:
        text = str(item).strip()
        if not text:
            continue
        if not text.startswith("#"):
            text = f"#{text}"
        tags.append(text)
    return tags


def chunk_paragraphs(text: str, max_chars: int = 260) -> list[str]:
    cleaned = text.replace("\r\n", "\n").strip()
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", cleaned) if part.strip()]
    if not paragraphs:
        paragraphs = [cleaned] if cleaned else []

    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for paragraph in paragraphs:
        paragraph_len = len(paragraph)
        if current and current_len + paragraph_len + 2 > max_chars:
            chunks.append("\n\n".join(current))
            current = [paragraph]
            current_len = paragraph_len
            continue
        current.append(paragraph)
        current_len += paragraph_len + (2 if current_len else 0)

    if current:
        chunks.append("\n\n".join(current))

    return chunks or ["暂无正文"]


def normalise_json_draft(path: Path, payload: dict) -> dict:
    title = str(payload.get("title") or "").strip()
    body = str(payload.get("body") or payload.get("content") or payload.get("desc") or "").strip()
    if not title or not body:
        raise ValueError("draft requires title and body/content")

    cover_text = str(payload.get("cover_text") or payload.get("subtitle") or title[:18]).strip()
    hashtags = normalise_hashtags(payload.get("hashtags"))
    draft_id = str(payload.get("id") or path.stem).strip() or path.stem

    normalised = dict(payload)
    normalised.update(
        {
            "id": draft_id,
            "title": title,
            "body": body,
            "cover_text": cover_text,
            "hashtags": hashtags,
        }
    )
    return normalised


def pick_render_theme(raw_theme: Optional[str], fallback: str) -> str:
    theme = str(raw_theme or "").strip()
    if theme in SUPPORTED_THEMES:
        return theme

    alias_map = {
        "noir-tech": "terminal",
        "noir": "terminal",
        "magazine": "editorial-tech",
        "editorial": "editorial-tech",
    }
    if theme in alias_map:
        return alias_map[theme]
    return fallback


def pick_render_mode(raw_mode: Optional[str], fallback: str) -> str:
    mode = str(raw_mode or "").strip()
    if mode in SUPPORTED_RENDER_MODES:
        return mode

    alias_map = {
        "fullpage_cards": "separator",
        "fullpage": "separator",
        "cards": "separator",
    }
    if mode in alias_map:
        return alias_map[mode]
    return fallback


def format_card_section(card: object) -> str:
    if isinstance(card, dict):
        title = str(card.get("title") or "").strip()
        content = str(card.get("content") or "").strip()
        cta = str(card.get("cta") or "").strip()

        parts: list[str] = []
        if title:
            parts.append(f"# {title}")
        if content:
            parts.append(content)
        if cta:
            parts.append(f"> {cta}")
        text = "\n\n".join(parts).strip()
        if text:
            return text
        return str(card).strip()

    return str(card).strip()


def build_render_markdown(draft: dict) -> str:
    metadata = [
        "---",
        f"title: {json.dumps(draft['title'], ensure_ascii=False)}",
        f"subtitle: {json.dumps(draft.get('cover_text', ''), ensure_ascii=False)}",
        f"emoji: {json.dumps(draft.get('cover_emoji', '✨'), ensure_ascii=False)}",
    ]

    optional_cover_fields = [
        ("kicker", "cover_kicker"),
        ("deck", "cover_deck"),
        ("fact_label", "cover_fact_label"),
        ("fact_value", "cover_fact_value"),
        ("hero_image_url", "cover_image_url"),
    ]
    for metadata_key, draft_key in optional_cover_fields:
        value = str(draft.get(draft_key) or "").strip()
        if value:
            metadata.append(f"{metadata_key}: {json.dumps(value, ensure_ascii=False)}")

    metadata.extend(["---", ""])

    raw_cards = draft.get("cards")
    if isinstance(raw_cards, list):
        sections = []
        for item in raw_cards:
            rendered = format_card_section(item)
            if rendered:
                sections.append(rendered)
    else:
        sections = []

    if not sections:
        sections = chunk_paragraphs(draft["body"])

    hashtags = draft.get("hashtags", [])
    if hashtags:
        sections[-1] = f"{sections[-1]}\n\n{' '.join(hashtags)}"

    parts: list[str] = []
    for index, section in enumerate(sections):
        if index:
            parts.extend(["", "---", ""])
        parts.append(section)

    return "\n".join(metadata + parts).strip() + "\n"


def build_publish_desc(draft: dict) -> str:
    body = str(draft.get("publish_desc") or draft["body"]).strip()
    body = body.replace("\\n", "\n")
    replacements = [
        (r"\*\*(.*?)\*\*", r"\1"),
        (r"__(.*?)__", r"\1"),
        (r"`([^`]+)`", r"\1"),
        (r"!\[[^\]]*\]\(([^)]+)\)", r"\1"),
        (r"\[([^\]]+)\]\(([^)]+)\)", r"\1: \2"),
    ]
    for pattern, replacement in replacements:
        body = re.sub(pattern, replacement, body, flags=re.DOTALL)
    body = re.sub(r"(?m)^\s{0,3}#{1,6}\s+", "", body)
    body = re.sub(r"(?m)^\s*>\s?", "", body)
    body = re.sub(r"(?m)^\s*[-*]\s+", "• ", body)
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    tags = " ".join(draft.get("hashtags", []))
    if tags:
        return f"{body}\n\n{tags}"
    return body


def render_json_draft(draft: dict, theme: str, render_mode: str) -> tuple[Path, list[str]]:
    render_dir = TEMP_RENDER_DIR / draft["id"]
    if render_dir.exists():
        shutil.rmtree(render_dir)
    render_dir.mkdir(parents=True, exist_ok=True)

    markdown_path = render_dir / f"{draft['id']}.md"
    markdown_path.write_text(build_render_markdown(draft), encoding="utf-8")

    resolved_theme = pick_render_theme(draft.get("render_theme"), theme)
    resolved_mode = pick_render_mode(draft.get("render_mode"), render_mode)

    run_step(
        f"render {draft['id']}",
        [
            PYTHON_EXE,
            "-m",
            "redflow.cli",
            "render",
            str(markdown_path),
            "--output-dir",
            str(render_dir),
            "--theme",
            resolved_theme,
            "--mode",
            resolved_mode,
        ],
    )
    return render_dir, list_rendered_images(render_dir)


def write_manual_package(draft: dict, render_dir: Path, images: list[str]) -> Path:
    md_path = OUTBOX_DIR / f"{draft['id']}.md"
    lines = [
        f"# {draft['title']}",
        "",
        f"封面文案：{draft.get('cover_text', '')}",
        "",
        draft["body"],
        "",
        " ".join(draft.get("hashtags", [])),
        "",
        f"渲染目录：{render_dir}",
        "渲染图片：",
    ]
    lines.extend(f"- {image}" for image in images)
    lines.extend(
        [
            "",
            "发布后回填命令：",
            f"python3 extras/automation/scripts/mark_manual_published.py --id {draft['id']} --note-url <小红书笔记链接>",
        ]
    )
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return md_path


def stage_manual_draft(source_path: Path, draft: dict, render_dir: Path, images: list[str]) -> Path:
    payload = dict(draft)
    payload["status"] = "manual_ready"
    payload["manual_ready_at"] = iso_now()
    payload["render_dir"] = str(render_dir)
    payload["rendered_images"] = images
    target = MANUAL_READY_DIR / source_path.name
    write_json(target, payload)
    write_manual_package(payload, render_dir, images)
    source_path.unlink()
    return target


def mark_published_draft(
    source_path: Path,
    draft: dict,
    render_dir: Path,
    images: list[str],
    publish_mode: str,
) -> Path:
    payload = dict(draft)
    payload["status"] = "published"
    payload["published_at"] = iso_now()
    payload["publish_mode"] = publish_mode
    payload["render_dir"] = str(render_dir)
    payload["rendered_images"] = images
    target = PUBLISHED_DIR / source_path.name
    write_json(target, payload)
    source_path.unlink()
    return target


def mark_failed_draft(source_path: Path, draft: dict, error_message: str) -> Path:
    payload = dict(draft)
    payload["status"] = "failed"
    payload["failed_at"] = iso_now()
    payload["error"] = error_message
    target = FAILED_DIR / source_path.name
    write_json(target, payload)
    source_path.unlink()
    return target


def publish_rendered_images(
    draft: dict,
    images: list[str],
    publish_mode: str,
    dry_run: bool,
) -> None:
    cmd = [
        PYTHON_EXE,
        "-m",
        "redflow.publish",
        "--title",
        draft["title"],
        "--desc",
        build_publish_desc(draft),
        "--images",
        *images,
    ]
    hashtags = draft.get("hashtags", [])
    if hashtags:
        cmd.extend(["--hashtags", *hashtags])
    if publish_mode == "api":
        cmd.append("--api-mode")
    if dry_run:
        cmd.append("--dry-run")
    run_step(f"publish {draft['id']}", cmd)


def process_json_draft(
    source_path: Path,
    publish_mode: str,
    theme: str,
    render_mode: str,
    dry_run: bool,
) -> None:
    raw_payload = read_json(source_path)
    draft = normalise_json_draft(source_path, raw_payload)
    print(f"\n[draft] {draft['id']} -> {draft['title']}")

    render_dir, images = render_json_draft(draft, theme=theme, render_mode=render_mode)

    if dry_run:
        print(f"[dry-run] rendered images at {render_dir}")
        return

    if publish_mode == "manual":
        target = stage_manual_draft(source_path, draft, render_dir, images)
        print(f"[ok] staged for manual publish -> {target}")
        return

    publish_rendered_images(draft, images, publish_mode=publish_mode, dry_run=False)
    target = mark_published_draft(source_path, draft, render_dir, images, publish_mode)
    print(f"[ok] published -> {target}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render and publish Xiaohongshu drafts from the automation queue."
    )
    parser.add_argument(
        "--publish-mode",
        choices=["manual", "local", "api"],
        default=os.getenv("XHS_MAIN_PUBLISH_MODE", "manual"),
        help="manual only stages assets; local/api invoke the RedFlow publish helper.",
    )
    parser.add_argument("--theme", default=DEFAULT_THEME, help="RedFlow theme name.")
    parser.add_argument(
        "--render-mode",
        choices=["separator", "auto-fit", "auto-split", "dynamic"],
        default=DEFAULT_RENDER_MODE,
        help="RedFlow pagination mode.",
    )
    parser.add_argument("--limit", type=int, default=0, help="max drafts to process (0 means all).")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="render and validate without moving queue files or posting.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    ensure_dirs()

    json_files = sorted(PENDING_DIR.glob("*.json"))
    if args.limit > 0:
        json_files = json_files[: args.limit]

    if not json_files:
        print("[idle] no pending drafts")
        return

    processed = 0
    failed = 0

    for source_path in json_files:
        try:
            process_json_draft(
                source_path,
                publish_mode=args.publish_mode,
                theme=args.theme,
                render_mode=args.render_mode,
                dry_run=args.dry_run,
            )
            processed += 1
        except Exception as exc:
            failed += 1
            message = str(exc)
            print(f"[error] {source_path.name}: {message}")
            if not args.dry_run and source_path.exists():
                try:
                    payload = read_json(source_path)
                    target = mark_failed_draft(source_path, payload, message)
                    print(f"[moved] failed draft -> {target}")
                except Exception as move_exc:
                    print(f"[error] unable to move failed draft: {move_exc}")

    print(f"\n[done] processed={processed} failed={failed} mode={args.publish_mode}")


if __name__ == "__main__":
    main()
