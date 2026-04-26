"""
Pillow-based rendering engine for RedFlow.

Renders Markdown content into Xiaohongshu-style card images (PNG).
Zero system dependencies — pure pip install.
"""

import math
import os
import re
from pathlib import Path
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .md_parser import (
    Block,
    InlineSpan,
    parse_markdown,
    parse_yaml_frontmatter,
    split_by_separator,
)
from .themes import Theme, get_theme

# ── Font management ─────────────────────────────────────────────────

# CJK-friendly font fallback order
_FONT_CANDIDATES = [
    # macOS
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    # Linux
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/google-noto-cjk/NotoSansCJK-Regular.ttc",
    # Windows
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
]

_BOLD_FONT_CANDIDATES = [
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    "C:/Windows/Fonts/msyhbd.ttc",
]

_MONO_FONT_CANDIDATES = [
    "/System/Library/Fonts/SFMono.ttf",
    "/System/Library/Fonts/Menlo.ttc",
    "/System/Library/Fonts/Monaco.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "C:/Windows/Fonts/consola.ttf",
]


def _find_font(candidates: list, fallback_index: int = 0) -> str:
    """Find first available font file from candidates."""
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def _get_font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
    """Get a font at the given size."""
    if mono:
        path = _find_font(_MONO_FONT_CANDIDATES)
    elif bold:
        path = _find_font(_BOLD_FONT_CANDIDATES)
    else:
        path = _find_font(_FONT_CANDIDATES)

    if path:
        try:
            # For .ttc files, try bold face index
            idx = 0
            if bold and path.endswith('.ttc'):
                idx = 1  # Usually bold is index 1 in TTC
            return ImageFont.truetype(path, size, index=idx)
        except Exception:
            pass

    # Ultimate fallback — Pillow's default font scaled
    return ImageFont.load_default(size=size)


def _is_cjk(ch: str) -> bool:
    """Check if a character is CJK or needs a CJK font."""
    cp = ord(ch)
    return (
        0x2E80 <= cp <= 0x9FFF      # CJK radicals, unified ideographs
        or 0xF900 <= cp <= 0xFAFF   # CJK compat ideographs
        or 0xFE30 <= cp <= 0xFE4F   # CJK compat forms
        or 0x20000 <= cp <= 0x2FA1F # CJK ext B-F
        or 0x3000 <= cp <= 0x303F   # CJK punctuation
        or 0x3040 <= cp <= 0x30FF   # Hiragana/Katakana
        or 0xFF00 <= cp <= 0xFFEF   # Fullwidth forms
        or cp > 0x1F000             # Emoji range
    )


def _draw_mixed_text(draw: ImageDraw.ImageDraw, text: str, x: float, y: float,
                     font_primary: ImageFont.FreeTypeFont,
                     font_fallback: ImageFont.FreeTypeFont,
                     fill: tuple) -> float:
    """Draw text with font fallback for CJK chars. Returns width used."""
    cx = x
    for ch in text:
        font = font_fallback if _is_cjk(ch) else font_primary
        draw.text((cx, y), ch, font=font, fill=fill)
        bbox = font.getbbox(ch)
        cx += bbox[2] - bbox[0]
    return cx - x


# ── Drawing helpers ─────────────────────────────────────────────────


def _rgba(color_tuple: tuple) -> tuple:
    """Convert theme color (r, g, b, a) to Pillow RGBA (0-255)."""
    r, g, b, a = color_tuple
    return (int(r), int(g), int(b), int(a * 255))


def _draw_rounded_rect(draw: ImageDraw.ImageDraw, xy: tuple,
                       radius: int, fill: tuple):
    """Draw a filled rounded rectangle."""
    x0, y0, x1, y1 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill)


def _draw_gradient(img: Image.Image, gradient: list, angle: int = 180):
    """Draw a linear gradient on the image."""
    w, h = img.size
    c1, c2 = gradient
    r1, g1, b1, a1 = _rgba(c1)
    r2, g2, b2, a2 = _rgba(c2)

    # Simple vertical/angular gradient via pixel rows
    # For simplicity, we decompose along the angle direction
    rad = math.radians(angle)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)
    diag = abs(w * sin_a) + abs(h * cos_a)

    pixels = img.load()
    for y in range(h):
        for x in range(w):
            # Project (x, y) onto gradient direction
            t = (x * sin_a + y * cos_a) / diag if diag else 0
            t = max(0.0, min(1.0, t))
            r = int(r1 + (r2 - r1) * t)
            g = int(g1 + (g2 - g1) * t)
            b = int(b1 + (b2 - b1) * t)
            a = int(a1 + (a2 - a1) * t)
            pixels[x, y] = (r, g, b, a)


def _draw_gradient_fast(img: Image.Image, gradient: list, angle: int = 180):
    """Fast gradient using numpy if available, falling back to row-based."""
    w, h = img.size
    c1, c2 = gradient
    r1, g1, b1, a1 = _rgba(c1)
    r2, g2, b2, a2 = _rgba(c2)

    try:
        import numpy as np
        rad = math.radians(angle)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)

        ys = np.arange(h, dtype=np.float32)
        xs = np.arange(w, dtype=np.float32)
        xv, yv = np.meshgrid(xs, ys)

        proj = xv * sin_a + yv * cos_a
        diag = abs(w * sin_a) + abs(h * cos_a)
        t = np.clip(proj / diag if diag else proj * 0, 0, 1)

        r = (r1 + (r2 - r1) * t).astype(np.uint8)
        g = (g1 + (g2 - g1) * t).astype(np.uint8)
        b = (b1 + (b2 - b1) * t).astype(np.uint8)
        a = (a1 + (a2 - a1) * t).astype(np.uint8)

        arr = np.stack([r, g, b, a], axis=-1)
        grad_img = Image.fromarray(arr, mode='RGBA')
        img.paste(grad_img, (0, 0), grad_img)
    except ImportError:
        # Fallback: row-based gradient (vertical only for speed)
        for y in range(h):
            t = y / max(h - 1, 1)
            r = int(r1 + (r2 - r1) * t)
            g = int(g1 + (g2 - g1) * t)
            b = int(b1 + (b2 - b1) * t)
            a = int(a1 + (a2 - a1) * t)
            for x in range(w):
                img.putpixel((x, y), (r, g, b, a))


# ── Text wrapping ───────────────────────────────────────────────────


def _wrap_text(text: str, font: ImageFont.FreeTypeFont,
               max_width: int) -> List[str]:
    """Word-wrap text to fit within max_width. CJK-aware."""
    if not text:
        return [""]

    lines = []
    current = ""

    for char in text:
        test = current + char
        bbox = font.getbbox(test)
        tw = bbox[2] - bbox[0]
        if tw > max_width and current:
            lines.append(current)
            current = char
        else:
            current = test

    if current:
        lines.append(current)

    return lines or [""]


def _render_spans(draw: ImageDraw.ImageDraw, spans: List[InlineSpan],
                  x: float, y: float, max_width: int, theme: Theme,
                  base_size: int) -> float:
    """Render inline spans with wrapping. Returns total height used."""
    # Build full plain text for wrapping, then render with formatting
    font_normal = _get_font(base_size)
    font_bold = _get_font(base_size, bold=True)
    font_italic = _get_font(base_size)  # Pillow doesn't have italic, use normal
    font_code = _get_font(int(base_size * 0.85), mono=True)

    # Simple approach: concatenate all text, wrap, then render line by line
    full_text = ''.join(sp.text for sp in spans)
    lines = _wrap_text(full_text, font_normal, max_width)

    line_height = int(base_size * 1.7)
    total_h = 0

    # Now render each line, applying formatting from spans
    char_idx = 0
    span_idx = 0
    span_char_idx = 0

    for line in lines:
        lx = x
        for ch in line:
            # Find which span this char belongs to
            while span_idx < len(spans) and span_char_idx >= len(spans[span_idx].text):
                span_char_idx = 0
                span_idx += 1

            if span_idx < len(spans):
                sp = spans[span_idx]
                if sp.code:
                    font = font_code
                    color = _rgba(theme["color_code_text"])
                elif sp.bold:
                    font = font_bold
                    color = _rgba(theme["color_strong"])
                elif sp.italic:
                    font = font_normal
                    color = _rgba(theme["color_em"])
                elif sp.link:
                    font = font_normal
                    color = _rgba(theme["color_link"])
                else:
                    font = font_normal
                    color = _rgba(theme["color_body"])
                span_char_idx += 1
            else:
                font = font_normal
                color = _rgba(theme["color_body"])

            draw.text((lx, y + total_h), ch, font=font, fill=color)
            bbox = font.getbbox(ch)
            lx += bbox[2] - bbox[0]

        total_h += line_height

    return total_h


def _simple_text(draw: ImageDraw.ImageDraw, text: str, x: float, y: float,
                 font: ImageFont.FreeTypeFont, fill: tuple,
                 max_width: int) -> float:
    """Render simple wrapped text. Returns height."""
    lines = _wrap_text(text, font, max_width)
    line_h = int(font.size * 1.7)
    for i, line in enumerate(lines):
        draw.text((x, y + i * line_h), line, font=font, fill=fill)
    return len(lines) * line_h


# ── Block Renderer ──────────────────────────────────────────────────


class CardRenderer:
    """Renders Block objects onto a Pillow image."""

    def __init__(self, theme: Theme, width: int = 1080, height: int = 1440,
                 dpr: int = 2):
        self.theme = theme
        self.width = width
        self.height = height
        self.dpr = dpr
        self.pad = theme["card_padding"]
        self.inner_pad = theme["inner_padding"]
        self.content_x = self.pad + self.inner_pad
        self.content_width = width - 2 * self.pad - 2 * self.inner_pad
        self.content_y_start = self.pad + self.inner_pad

    def measure_blocks(self, blocks: List[Block]) -> float:
        """Measure total height needed for blocks."""
        t = self.theme
        font_body = _get_font(t["font_size_body"])
        y = 0
        for block in blocks:
            y += self._estimate_block_height(block, font_body)
        return y

    def _estimate_block_height(self, block: Block,
                               font_body: ImageFont.FreeTypeFont) -> float:
        t = self.theme
        spacing = 35
        cw = self.content_width

        if block.kind == "hr":
            return 50 + spacing

        if block.kind.startswith("h"):
            level = int(block.kind[1])
            sizes = {1: t["font_size_h1"], 2: t["font_size_h2"],
                     3: t["font_size_h3"]}
            font_size = sizes.get(level, t["font_size_body"])
            font = _get_font(font_size, bold=True)
            text = block.raw_text
            lines = _wrap_text(text, font, cw)
            margin_top = 50 if level == 1 else (40 if level == 2 else 30)
            return len(lines) * int(font_size * 1.4) + margin_top + 20

        if block.kind in ("paragraph", "bullet", "numbered"):
            text = block.raw_text
            effective_w = cw - 50 if block.kind in ("bullet", "numbered") else cw
            lines = _wrap_text(text, font_body, effective_w)
            return len(lines) * int(t["font_size_body"] * 1.7) + spacing

        if block.kind == "blockquote":
            lines = _wrap_text(block.raw_text, font_body, cw - 80)
            return len(lines) * int(t["font_size_body"] * 1.7) + 50 + spacing

        if block.kind == "code":
            font_code = _get_font(t["font_size_code"], mono=True)
            code_lines = block.raw_text.split('\n')
            total_code_lines = 0
            for cl in code_lines:
                wrapped = _wrap_text(cl or " ", font_code, cw - 80)
                total_code_lines += len(wrapped)
            return total_code_lines * int(t["font_size_code"] * 1.5) + 80 + spacing

        if block.kind == "tags":
            return 80 + spacing

        return spacing

    def render_card(self, blocks: List[Block], page_num: int = 0,
                    total_pages: int = 0,
                    output_path: Optional[str] = None) -> Image.Image:
        """Render blocks onto a card image."""
        t = self.theme
        sw = self.width * self.dpr
        sh = self.height * self.dpr

        img = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
        # Draw at DPR scale
        scale_img = Image.new('RGBA', (self.width, self.height), (0, 0, 0, 0))

        # 1. Gradient background
        _draw_gradient_fast(scale_img, t["bg_gradient"],
                            t.get("bg_angle", 180))
        draw = ImageDraw.Draw(scale_img)

        # 2. Inner card
        inner_x = self.pad
        inner_y = self.pad
        inner_w = self.width - 2 * self.pad
        inner_h = self.height - 2 * self.pad
        radius = t["inner_radius"]

        # Shadow (simple offset + blur approximation)
        shadow_layer = Image.new('RGBA', scale_img.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow_layer)
        shadow_color = _rgba(t["inner_shadow_color"])
        sd.rounded_rectangle(
            (inner_x + 4, inner_y + 8, inner_x + inner_w + 4, inner_y + inner_h + 8),
            radius=radius, fill=shadow_color)
        shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=8))
        scale_img = Image.alpha_composite(scale_img, shadow_layer)
        draw = ImageDraw.Draw(scale_img)

        # Inner card fill
        inner_color = _rgba(t["inner_bg"])
        draw.rounded_rectangle(
            (inner_x, inner_y, inner_x + inner_w, inner_y + inner_h),
            radius=radius, fill=inner_color)

        # 3. Render blocks
        cx = self.content_x
        cy = self.content_y_start
        cw = self.content_width

        for block in blocks:
            cy = self._render_block(draw, scale_img, block, cx, cy, cw)
            if cy > self.height - self.pad - 40:
                break

        # 4. Page number
        if total_pages > 1:
            pn_text = f"{page_num}/{total_pages}"
            pn_font = _get_font(t["font_size_page"])
            pn_color = _rgba(t.get("page_number_color", (255, 255, 255, 0.8)))
            bbox = pn_font.getbbox(pn_text)
            pn_w = bbox[2] - bbox[0]
            draw.text(
                (self.width - self.pad - self.inner_pad - pn_w - 10,
                 self.height - self.pad - self.inner_pad - 10),
                pn_text, font=pn_font, fill=pn_color)

        # Scale to DPR
        if self.dpr != 1:
            img = scale_img.resize((sw, sh), Image.LANCZOS)
        else:
            img = scale_img

        if output_path:
            img.save(output_path, 'PNG')
            print(f"  -> {output_path} ({self.width}x{self.height} @{self.dpr}x)")

        return img

    def _render_block(self, draw: ImageDraw.ImageDraw, img: Image.Image,
                      block: Block, x: float, y: float,
                      content_w: float) -> float:
        """Render one block. Returns new y position."""
        t = self.theme

        if block.kind == "hr":
            hr_color = _rgba(t["color_hr"])
            draw.line([(x, y + 25), (x + content_w, y + 25)],
                      fill=hr_color, width=2)
            return y + 50 + 35

        if block.kind.startswith("h"):
            level = int(block.kind[1])
            sizes = {1: t["font_size_h1"], 2: t["font_size_h2"],
                     3: t["font_size_h3"]}
            colors = {1: t["color_heading"], 2: t["color_h2"],
                      3: t["color_h3"]}
            font_size = sizes.get(level, t["font_size_body"])
            color = _rgba(colors.get(level, t["color_heading"]))
            margin_top = 50 if level == 1 else (40 if level == 2 else 30)
            y += margin_top

            font = _get_font(font_size, bold=True)
            h = _simple_text(draw, block.raw_text, x, y, font, color, content_w)
            return y + h + 20

        if block.kind == "paragraph":
            h = _render_spans(draw, block.spans, x, y, content_w, t,
                              t["font_size_body"])
            return y + h + 35

        if block.kind == "bullet":
            indent = 50
            bullet_color = _rgba(t["color_list_marker"])
            bullet_y = y + int(t["font_size_body"] * 0.4)
            draw.ellipse(
                (x + 14, bullet_y, x + 26, bullet_y + 12),
                fill=bullet_color)
            h = _render_spans(draw, block.spans, x + indent, y,
                              content_w - indent, t, t["font_size_body"])
            return y + h + 20

        if block.kind == "numbered":
            indent = 50
            num_color = _rgba(t["color_list_marker"])
            num_font = _get_font(t["font_size_body"], bold=True)
            draw.text((x + 4, y), f"{block.level}.", font=num_font,
                      fill=num_color)
            h = _render_spans(draw, block.spans, x + indent, y,
                              content_w - indent, t, t["font_size_body"])
            return y + h + 20

        if block.kind == "blockquote":
            bq_pad = 40
            font_body = _get_font(t["font_size_body"])
            lines = _wrap_text(block.raw_text, font_body, content_w - 8 - 2 * bq_pad)
            line_h = int(t["font_size_body"] * 1.7)
            bq_h = len(lines) * line_h + 50

            # Background
            bg_color = _rgba(t["color_blockquote_bg"])
            draw.rounded_rectangle(
                (x, y, x + content_w, y + bq_h), radius=12, fill=bg_color)

            # Left border
            border_color = _rgba(t["color_blockquote_border"])
            draw.rounded_rectangle(
                (x, y, x + 8, y + bq_h), radius=4, fill=border_color)

            # Text
            text_color = _rgba(t["color_blockquote_text"])
            _simple_text(draw, block.raw_text, x + 8 + bq_pad, y + 25,
                         font_body, text_color, content_w - 8 - 2 * bq_pad)
            return y + bq_h + 35

        if block.kind == "code":
            code_pad = 40
            font_code = _get_font(t["font_size_code"], mono=True)
            font_code_cjk = _get_font(t["font_size_code"])  # CJK fallback
            code_lines = block.raw_text.split('\n')

            # Measure
            total_lines = 0
            for cl in code_lines:
                wrapped = _wrap_text(cl or " ", font_code, content_w - 2 * code_pad)
                total_lines += len(wrapped)
            code_line_h = int(t["font_size_code"] * 1.5)
            box_h = total_lines * code_line_h + 2 * code_pad

            # Background
            bg_color = _rgba(t["color_pre_bg"])
            draw.rounded_rectangle(
                (x, y, x + content_w, y + box_h), radius=16, fill=bg_color)

            # Text — with CJK fallback
            text_color = _rgba(t["color_pre_text"])
            cy = y + code_pad
            for cl in code_lines:
                wrapped = _wrap_text(cl or " ", font_code, content_w - 2 * code_pad)
                for wl in wrapped:
                    _draw_mixed_text(draw, wl, x + code_pad, cy,
                                     font_code, font_code_cjk, text_color)
                    cy += code_line_h

            return y + box_h + 35

        if block.kind == "tags":
            # Separator line
            hr_color = _rgba(t["color_hr"])
            draw.line([(x, y), (x + content_w, y)], fill=hr_color, width=2)
            tag_y = y + 30
            tag_x = x

            tag_font = _get_font(t["font_size_tag"])
            for tag in block.items:
                tag_text = f"#{tag}"
                bbox = tag_font.getbbox(tag_text)
                tw = bbox[2] - bbox[0] + 40
                th = bbox[3] - bbox[1] + 24

                if tag_x + tw > x + content_w:
                    tag_x = x
                    tag_y += th + 10

                bg_color = _rgba(t["color_tag_bg"])
                draw.rounded_rectangle(
                    (tag_x, tag_y, tag_x + tw, tag_y + th),
                    radius=th // 2, fill=bg_color)

                text_color = _rgba(t["color_tag_text"])
                draw.text((tag_x + 20, tag_y + 12), tag_text,
                          font=tag_font, fill=text_color)
                tag_x += tw + 15

            return tag_y + 60

        return y + 20


# ── Cover Renderer ──────────────────────────────────────────────────


class CoverRenderer:
    """Renders a cover card from YAML metadata."""

    def __init__(self, theme: Theme, width: int = 1080, height: int = 1440,
                 dpr: int = 2):
        self.theme = theme
        self.width = width
        self.height = height
        self.dpr = dpr

    def render(self, metadata: dict,
               output_path: Optional[str] = None) -> Image.Image:
        t = self.theme
        w, h = self.width, self.height

        img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        cover_grad = t.get("cover_bg_gradient", t["bg_gradient"])
        _draw_gradient_fast(img, cover_grad, t.get("bg_angle", 180))
        draw = ImageDraw.Draw(img)

        emoji = metadata.get('emoji', '')
        title = metadata.get('title', '')
        subtitle = metadata.get('subtitle', '')

        # Inner card
        pad = int(w * 0.06)
        inner_w = int(w * 0.88)
        inner_h = int(h * 0.91)
        inner_x = pad
        inner_y = int(h * 0.045)

        inner_color = _rgba(t.get("cover_inner_bg", (243, 243, 243, 1.0)))
        draw.rounded_rectangle(
            (inner_x, inner_y, inner_x + inner_w, inner_y + inner_h),
            radius=25, fill=inner_color)

        content_x = inner_x + int(w * 0.074)
        content_y = inner_y + int(w * 0.074)
        content_w = inner_w - 2 * int(w * 0.074)

        # Emoji
        if emoji:
            emoji_size = int(w * 0.12)
            emoji_font = _get_font(emoji_size)
            draw.text((content_x, content_y), emoji, font=emoji_font,
                      fill=(0, 0, 0, 255))
            bbox = emoji_font.getbbox(emoji)
            content_y += (bbox[3] - bbox[1]) + int(h * 0.035)

        # Title — auto-size to fit width
        if title:
            grad_colors = t.get("cover_title_gradient",
                                [(17, 24, 39, 1.0), (75, 85, 99, 1.0)])
            title_color = _rgba(grad_colors[0])

            # Start large and scale down to fit nicely
            max_lines = 1 if len(title) <= 12 else 2
            for title_size in [int(w * 0.14), int(w * 0.12), int(w * 0.09),
                               int(w * 0.07), int(w * 0.055)]:
                title_font = _get_font(title_size, bold=True)
                lines = _wrap_text(title, title_font, content_w)
                if len(lines) <= max_lines:
                    break

            title_h = _simple_text(draw, title, content_x, content_y,
                                   title_font, title_color, content_w)
            content_y += title_h + int(w * 0.03)

        # Subtitle at bottom
        if subtitle:
            sub_size = int(w * 0.055)
            sub_font = _get_font(sub_size)
            sub_color = _rgba(t.get("cover_subtitle_color", (0, 0, 0, 1.0)))
            bbox = sub_font.getbbox(subtitle)
            sub_h = bbox[3] - bbox[1]
            sub_y = inner_y + inner_h - int(w * 0.074) - sub_h
            draw.text((content_x, sub_y), subtitle, font=sub_font,
                      fill=sub_color)

        # Scale to DPR
        if self.dpr != 1:
            final = img.resize((w * self.dpr, h * self.dpr), Image.LANCZOS)
        else:
            final = img

        if output_path:
            final.save(output_path, 'PNG')
            print(f"  -> {output_path} ({w}x{h} @{self.dpr}x)")

        return final


# ── High-level API ──────────────────────────────────────────────────


def _auto_split_blocks(blocks: List[Block], renderer: CardRenderer,
                       max_height: float) -> List[List[Block]]:
    """Split blocks into pages that fit within max_height."""
    pages: List[List[Block]] = []
    current_page: List[Block] = []
    current_h = 0.0

    for block in blocks:
        block_h = renderer.measure_blocks([block])
        if current_page and current_h + block_h > max_height:
            pages.append(current_page)
            current_page = [block]
            current_h = block_h
        else:
            current_page.append(block)
            current_h += block_h

    if current_page:
        pages.append(current_page)
    return pages or [blocks]


def render_markdown_file(
    md_file: str,
    output_dir: str,
    theme_name: str = "default",
    mode: str = "separator",
    width: int = 1080,
    height: int = 1440,
    max_height: int = 4320,
    dpr: int = 2,
) -> int:
    """
    Render a Markdown file into Xiaohongshu card PNGs.

    Returns number of content cards generated (excluding cover).
    """
    print(f"\n[redflow] Rendering: {md_file}")
    print(f"  theme={theme_name}  mode={mode}  size={width}x{height}  dpr={dpr}")

    os.makedirs(output_dir, exist_ok=True)
    theme = get_theme(theme_name)

    with open(md_file, 'r', encoding='utf-8') as f:
        raw = f.read()

    metadata, body = parse_yaml_frontmatter(raw)

    # Generate cover
    if metadata.get('emoji') or metadata.get('title'):
        print("  Generating cover...")
        cover = CoverRenderer(theme, width, height, dpr)
        cover.render(metadata, os.path.join(output_dir, 'cover.png'))

    # Split content
    if mode == "separator":
        sections = split_by_separator(body)
    else:
        sections = [body]

    # Parse and paginate
    renderer = CardRenderer(theme, width, height, dpr)
    available_h = (height - 2 * theme["card_padding"]
                   - 2 * theme["inner_padding"] - 60)

    all_pages: List[List[Block]] = []
    for section in sections:
        blocks = parse_markdown(section)
        if mode == "auto-split":
            pages = _auto_split_blocks(blocks, renderer, available_h)
            all_pages.extend(pages)
        else:
            all_pages.append(blocks)

    total = len(all_pages)
    print(f"  {total} card(s) to render")

    for i, page_blocks in enumerate(all_pages, 1):
        card_path = os.path.join(output_dir, f'card_{i}.png')
        renderer.render_card(page_blocks, i, total, card_path)

    print(f"  Done! Output: {output_dir}\n")
    return total
