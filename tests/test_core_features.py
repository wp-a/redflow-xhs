"""Tests for the redflow core package."""

import os
import tempfile
import unittest
from pathlib import Path

from redflow.md_parser import (
    Block,
    InlineSpan,
    parse_inline,
    parse_markdown,
    parse_yaml_frontmatter,
    split_by_separator,
)
from redflow.themes import THEMES, get_theme, list_themes
from redflow.render import render_markdown_file


class TestMarkdownParser(unittest.TestCase):

    def test_parse_yaml_frontmatter(self):
        text = '---\nemoji: "🚀"\ntitle: "Hello"\n---\n\n# Body'
        meta, body = parse_yaml_frontmatter(text)
        self.assertEqual(meta["emoji"], "🚀")
        self.assertEqual(meta["title"], "Hello")
        self.assertIn("# Body", body)

    def test_parse_yaml_frontmatter_missing(self):
        text = "# No frontmatter\nJust text."
        meta, body = parse_yaml_frontmatter(text)
        self.assertEqual(meta, {})
        self.assertIn("# No frontmatter", body)

    def test_parse_inline_bold(self):
        spans = parse_inline("Hello **world**!")
        bold_spans = [s for s in spans if s.bold]
        self.assertEqual(len(bold_spans), 1)
        self.assertEqual(bold_spans[0].text, "world")

    def test_parse_inline_code(self):
        spans = parse_inline("Use `pip install`")
        code_spans = [s for s in spans if s.code]
        self.assertEqual(len(code_spans), 1)
        self.assertEqual(code_spans[0].text, "pip install")

    def test_parse_inline_link(self):
        spans = parse_inline("See [docs](https://example.com)")
        link_spans = [s for s in spans if s.link]
        self.assertEqual(len(link_spans), 1)
        self.assertEqual(link_spans[0].text, "docs")
        self.assertEqual(link_spans[0].link, "https://example.com")

    def test_parse_markdown_heading(self):
        blocks = parse_markdown("# Title\n\nParagraph text.")
        self.assertEqual(blocks[0].kind, "h1")
        self.assertEqual(blocks[0].raw_text, "Title")
        self.assertEqual(blocks[1].kind, "paragraph")

    def test_parse_markdown_bullets(self):
        blocks = parse_markdown("- Item 1\n- Item 2\n- Item 3")
        bullet_blocks = [b for b in blocks if b.kind == "bullet"]
        self.assertEqual(len(bullet_blocks), 3)

    def test_parse_markdown_numbered_list(self):
        blocks = parse_markdown("1. First\n2. Second")
        numbered = [b for b in blocks if b.kind == "numbered"]
        self.assertEqual(len(numbered), 2)

    def test_parse_markdown_blockquote(self):
        blocks = parse_markdown("> This is a quote")
        self.assertEqual(blocks[0].kind, "blockquote")
        self.assertIn("This is a quote", blocks[0].raw_text)

    def test_parse_markdown_code_block(self):
        blocks = parse_markdown("```python\nprint('hi')\n```")
        self.assertEqual(blocks[0].kind, "code")
        self.assertEqual(blocks[0].language, "python")
        self.assertIn("print('hi')", blocks[0].raw_text)

    def test_parse_markdown_hr(self):
        blocks = parse_markdown("Text\n\n---\n\nMore text")
        hr_blocks = [b for b in blocks if b.kind == "hr"]
        self.assertEqual(len(hr_blocks), 1)

    def test_parse_markdown_tags(self):
        blocks = parse_markdown("#AI #科技 #OpenAI")
        self.assertEqual(blocks[0].kind, "tags")
        self.assertEqual(blocks[0].items, ["AI", "科技", "OpenAI"])

    def test_split_by_separator(self):
        text = "Section 1\n\n---\n\nSection 2\n\n---\n\nSection 3"
        parts = split_by_separator(text)
        self.assertEqual(len(parts), 3)


class TestThemes(unittest.TestCase):

    def test_all_themes_present(self):
        expected = [
            "default", "playful-geometric", "neo-brutalism", "botanical",
            "professional", "retro", "terminal", "sketch", "editorial-tech",
        ]
        for name in expected:
            self.assertIn(name, THEMES)

    def test_get_theme_fallback(self):
        theme = get_theme("nonexistent")
        self.assertEqual(theme["name"], "default")

    def test_list_themes_sorted(self):
        names = list_themes()
        self.assertEqual(names, sorted(names))

    def test_theme_has_required_keys(self):
        required = [
            "bg_gradient", "inner_bg", "color_body", "color_heading",
            "font_size_body", "font_size_h1", "card_padding",
        ]
        for name, theme in THEMES.items():
            for key in required:
                self.assertIn(key, theme, f"Theme '{name}' missing key '{key}'")


class TestRenderer(unittest.TestCase):

    def test_render_markdown_file(self):
        demo = Path(__file__).resolve().parents[1] / "demos" / "content.md"
        if not demo.exists():
            self.skipTest("Demo file not found")

        with tempfile.TemporaryDirectory() as tmpdir:
            count = render_markdown_file(
                str(demo), tmpdir, "default", "separator",
                width=540, height=720, dpr=1,
            )
            self.assertGreater(count, 0)
            self.assertTrue(os.path.exists(os.path.join(tmpdir, "cover.png")))
            self.assertTrue(os.path.exists(os.path.join(tmpdir, "card_1.png")))


if __name__ == "__main__":
    unittest.main()
