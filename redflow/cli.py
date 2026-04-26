"""
Command-line interface for RedFlow-XHS.

Usage:
    redflow render <markdown_file> [options]
    redflow themes
    redflow version
"""

import argparse
import sys

from . import __version__
from .render import render_markdown_file
from .themes import THEMES, list_themes


def cmd_render(args):
    """Handle the render subcommand."""
    render_markdown_file(
        md_file=args.markdown_file,
        output_dir=args.output_dir,
        theme_name=args.theme,
        mode=args.mode,
        width=args.width,
        height=args.height,
        max_height=args.max_height,
        dpr=args.dpr,
    )


def cmd_themes(args):
    """List available themes."""
    print(f"\nRedFlow-XHS v{__version__} — Available themes:\n")
    for name in list_themes():
        display = THEMES[name].get("display_name", name)
        print(f"  {name:<22} {display}")
    print()


def cmd_version(args):
    """Print version."""
    print(f"redflow-xhs {__version__}")


def main():
    parser = argparse.ArgumentParser(
        prog="redflow",
        description="RedFlow-XHS: AI-powered content pipeline for Xiaohongshu",
    )
    parser.add_argument("--version", "-V", action="store_true",
                        help="Show version")
    subparsers = parser.add_subparsers(dest="command")

    # ── render ──
    render_parser = subparsers.add_parser(
        "render",
        help="Render Markdown to Xiaohongshu card images",
    )
    render_parser.add_argument("markdown_file", help="Path to Markdown file")
    render_parser.add_argument(
        "--output-dir", "-o", default=".",
        help="Output directory (default: current directory)")
    render_parser.add_argument(
        "--theme", "-t", default="default",
        choices=list_themes(),
        help="Visual theme (default: default)")
    render_parser.add_argument(
        "--mode", "-m", default="separator",
        choices=["separator", "auto-fit", "auto-split", "dynamic"],
        help="Pagination mode (default: separator)")
    render_parser.add_argument(
        "--width", "-w", type=int, default=1080,
        help="Card width in pixels (default: 1080)")
    render_parser.add_argument(
        "--height", type=int, default=1440,
        help="Card height in pixels (default: 1440)")
    render_parser.add_argument(
        "--max-height", type=int, default=4320,
        help="Max height for dynamic mode (default: 4320)")
    render_parser.add_argument(
        "--dpr", type=int, default=2,
        help="Device pixel ratio (default: 2)")
    render_parser.set_defaults(func=cmd_render)

    # ── themes ──
    themes_parser = subparsers.add_parser(
        "themes", help="List available themes")
    themes_parser.set_defaults(func=cmd_themes)

    # ── version ──
    version_parser = subparsers.add_parser(
        "version", help="Show version")
    version_parser.set_defaults(func=cmd_version)

    args = parser.parse_args()

    if args.version:
        cmd_version(args)
        return

    if not args.command:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
