<p align="center">
  <h1 align="center">RedFlow-XHS</h1>
  <p align="center">
    A Markdown-first content workflow for Xiaohongshu (Little Red Book)
    <br />
    Markdown &rarr; Beautiful card images &rarr; Optional publishing helpers
    <br /><br />
    <a href="README.zh-CN.md">中文文档</a> &middot;
    <a href="#quick-start">Quick Start</a> &middot;
    <a href="#themes">Themes</a>
  </p>
</p>

---

**RedFlow-XHS** turns Markdown into stunning Xiaohongshu card images — and includes optional publishing helpers.

Unlike render-only tools, RedFlow focuses on a practical **content workflow**: structured Markdown input, native rendering, reusable themes, queue-based review, publishing helpers, and status tracking.

## Features

- **9 built-in themes** — Default, Playful Geometric, Neo-Brutalism, Botanical, Professional, Retro, Terminal, Sketch, Editorial Tech
- **4 pagination modes** — `separator` (manual `---` splits), `auto-fit`, `auto-split`, `dynamic`
- **Native rendering** — Pure Pillow (PIL), zero browser or system dependency. `pip install` and go
- **CJK-first** — Full Chinese/Japanese/Korean text support with smart font fallback
- **Cover generation** — Auto-generates a cover card from YAML front-matter
- **CLI + Python API** — Use from the terminal or import in your scripts
- **Automation layer** (optional) — Draft queue, review flow, manual staging, publishing helpers

## Quick Start

```bash
pip install "redflow-xhs @ git+https://github.com/wp-a/redflow-xhs.git"

# Render Markdown to card images
redflow render content.md -o output/ -t terminal

# List all themes
redflow themes
```

Or use the Python API:

```python
from redflow.render import render_markdown_file

render_markdown_file(
    "content.md",
    output_dir="output/",
    theme_name="playful-geometric",
    mode="separator",
)
```

## Markdown Format

```markdown
---
emoji: "🚀"
title: "Your Title Here"
subtitle: "A short subtitle"
---

# Section 1

Your content here. Supports **bold**, *italic*, `code`,
[links](url), and more.

- Bullet lists
- With emoji support

> Blockquotes look great too

---

# Section 2

Use `---` to split into separate cards.
```

## Themes

| Theme | Style |
|-------|-------|
| `default` | Clean, minimal, light |
| `playful-geometric` | Purple-pink gradient, fun |
| `neo-brutalism` | Bold red-yellow, high contrast |
| `botanical` | Green, nature-inspired |
| `professional` | Blue, business-ready |
| `retro` | Orange-amber, vintage |
| `terminal` | Dark, green-on-black, hacker |
| `sketch` | Grayscale, hand-drawn feel |
| `editorial-tech` | Dark blue, editorial magazine |

```bash
# Try different themes
redflow render content.md -t terminal
redflow render content.md -t neo-brutalism
redflow render content.md -t botanical
```

## Pagination Modes

| Mode | Description |
|------|-------------|
| `separator` | Split by `---` in Markdown (default) |
| `auto-fit` | One card per section, content fills the card |
| `auto-split` | Automatically split long content across cards |
| `dynamic` | Auto-split with variable card height |

## CLI Reference

```
redflow render <file> [options]
  -o, --output-dir DIR    Output directory (default: .)
  -t, --theme THEME       Visual theme (default: default)
  -m, --mode MODE         Pagination mode (default: separator)
  -w, --width PX          Card width (default: 1080)
  --height PX             Card height (default: 1440)
  --max-height PX         Max height for dynamic mode (default: 4320)
  --dpr N                 Device pixel ratio (default: 2)

redflow themes              List available themes
redflow version             Show version
```

## Architecture

```
redflow-xhs/
├── redflow/              # Core package (pip install)
│   ├── render.py         # Pillow-based card renderer
│   ├── md_parser.py      # Markdown → Block AST
│   ├── themes.py         # 9 theme definitions
│   ├── publish.py        # Xiaohongshu publisher
│   └── cli.py            # CLI entry point
├── extras/               # Optional automation
│   └── automation/       # Draft queue, review flow, manual publish helpers
├── demos/                # Example content & output
└── pyproject.toml        # Package config
```

**Core**: rendering plus optional publishing helpers. Zero browser dependency.

**Extras** (clone the repo): queue-oriented automation around the core renderer and publisher.

## How It Differs

Most Xiaohongshu card tools stop at rendering HTML screenshots. RedFlow-XHS is different:

| | Render-only tools | RedFlow-XHS |
|---|---|---|
| Rendering engine | Browser (Playwright) | Native (Pillow) |
| Install | npm + browser binary | `pip install` |
| Content creation | Manual | Structured Markdown workflow |
| Publishing | Manual | Optional publish helper |
| Draft review | None | Queue + approval |
| Status tracking | None | Full lifecycle |

## Publishing

RedFlow includes an optional publisher for Xiaohongshu:

```bash
pip install "redflow-xhs[publish] @ git+https://github.com/wp-a/redflow-xhs.git"

# Set your cookie in .env
echo 'XHS_COOKIE=your_cookie_here' > .env

# Publish
python -m redflow.publish --title "My Post" --desc "Description" \
  --images output/cover.png output/card_1.png
```

## Development

```bash
git clone https://github.com/wp-a/redflow-xhs.git
cd redflow-xhs
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,fast,publish]"

# Run tests
pytest

# Render demo content
redflow render demos/content.md -o /tmp/demo-output -t terminal
```

## License

MIT
