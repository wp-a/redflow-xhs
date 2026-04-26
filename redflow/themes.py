"""
Theme definitions for RedFlow card rendering.

Each theme is a dict controlling colors, gradients, fonts, and spacing.
To add a custom theme, copy an existing one and modify the values.
"""

from typing import Any, Dict

# Type alias
Theme = Dict[str, Any]

# ── Shared constants ────────────────────────────────────────────────
FONT_SANS = "Noto Sans CJK SC, Noto Sans SC, PingFang SC, Microsoft YaHei, sans-serif"
FONT_SERIF = "Noto Serif CJK SC, Songti SC, SimSun, serif"
FONT_MONO = "Noto Sans Mono, SF Mono, Consolas, Menlo, monospace"

_BASE: Theme = {
    # card layout
    "card_width": 1080,
    "card_height": 1440,
    "card_padding": 50,
    "inner_padding": 60,
    "inner_radius": 20,

    # fonts
    "font_body": FONT_SANS,
    "font_heading": FONT_SANS,
    "font_mono": FONT_MONO,

    # font sizes (px at 1080 width, scaled proportionally)
    "font_size_h1": 72,
    "font_size_h2": 56,
    "font_size_h3": 48,
    "font_size_body": 42,
    "font_size_code": 36,
    "font_size_tag": 28,
    "font_size_page": 36,
    "line_height": 1.7,

    # cover
    "cover_emoji_size": 180,
    "cover_title_font": FONT_SANS,
    "cover_subtitle_font": FONT_SANS,

    # page number
    "page_number_color": (255, 255, 255, 0.8),
}


def _merge(base: Theme, overrides: Theme) -> Theme:
    merged = dict(base)
    merged.update(overrides)
    return merged


# ── Theme: default ──────────────────────────────────────────────────
DEFAULT: Theme = _merge(_BASE, {
    "name": "default",
    "display_name": "Default",
    # outer container gradient (top-left RGBA, bottom-right RGBA)
    "bg_gradient": [(243, 243, 243, 1.0), (249, 249, 249, 1.0)],
    "bg_angle": 180,
    # inner card
    "inner_bg": (255, 255, 255, 0.95),
    "inner_shadow_color": (0, 0, 0, 0.1),
    # text colors
    "color_body": (71, 85, 105, 1.0),
    "color_heading": (30, 41, 59, 1.0),
    "color_h2": (51, 65, 85, 1.0),
    "color_h3": (71, 85, 105, 1.0),
    "color_strong": (30, 41, 59, 1.0),
    "color_em": (99, 102, 241, 1.0),
    "color_link": (99, 102, 241, 1.0),
    "color_code_bg": (241, 245, 249, 1.0),
    "color_code_text": (99, 102, 241, 1.0),
    "color_pre_bg": (30, 41, 59, 1.0),
    "color_pre_text": (226, 232, 240, 1.0),
    "color_blockquote_bg": (241, 245, 249, 1.0),
    "color_blockquote_border": (99, 102, 241, 1.0),
    "color_blockquote_text": (100, 116, 139, 1.0),
    "color_hr": (226, 232, 240, 1.0),
    "color_tag_bg": (99, 102, 241, 1.0),
    "color_tag_text": (255, 255, 255, 1.0),
    "color_list_marker": (99, 102, 241, 1.0),
    # cover
    "cover_bg_gradient": [(243, 243, 243, 1.0), (249, 249, 249, 1.0)],
    "cover_inner_bg": (243, 243, 243, 1.0),
    "cover_title_gradient": [(17, 24, 39, 1.0), (75, 85, 99, 1.0)],
    "cover_subtitle_color": (0, 0, 0, 1.0),
})

# ── Theme: playful-geometric ───────────────────────────────────────
PLAYFUL_GEOMETRIC: Theme = _merge(_BASE, {
    "name": "playful-geometric",
    "display_name": "Playful Geometric",
    "bg_gradient": [(139, 92, 246, 1.0), (244, 114, 182, 1.0)],
    "bg_angle": 135,
    "inner_bg": (255, 255, 255, 0.95),
    "inner_shadow_color": (0, 0, 0, 0.1),
    "color_body": (71, 85, 105, 1.0),
    "color_heading": (30, 41, 59, 1.0),
    "color_h2": (51, 65, 85, 1.0),
    "color_h3": (71, 85, 105, 1.0),
    "color_strong": (30, 41, 59, 1.0),
    "color_em": (139, 92, 246, 1.0),
    "color_link": (139, 92, 246, 1.0),
    "color_code_bg": (241, 245, 249, 1.0),
    "color_code_text": (139, 92, 246, 1.0),
    "color_pre_bg": (30, 41, 59, 1.0),
    "color_pre_text": (226, 232, 240, 1.0),
    "color_blockquote_bg": (241, 245, 249, 1.0),
    "color_blockquote_border": (139, 92, 246, 1.0),
    "color_blockquote_text": (100, 116, 139, 1.0),
    "color_hr": (226, 232, 240, 1.0),
    "color_tag_bg": (139, 92, 246, 1.0),
    "color_tag_text": (255, 255, 255, 1.0),
    "color_list_marker": (139, 92, 246, 1.0),
    "cover_bg_gradient": [(139, 92, 246, 1.0), (244, 114, 182, 1.0)],
    "cover_inner_bg": (243, 243, 243, 1.0),
    "cover_title_gradient": [(124, 58, 237, 1.0), (244, 114, 182, 1.0)],
    "cover_subtitle_color": (0, 0, 0, 1.0),
})

# ── Theme: neo-brutalism ───────────────────────────────────────────
NEO_BRUTALISM: Theme = _merge(_BASE, {
    "name": "neo-brutalism",
    "display_name": "Neo-Brutalism",
    "bg_gradient": [(255, 71, 87, 1.0), (254, 202, 87, 1.0)],
    "bg_angle": 135,
    "inner_bg": (255, 255, 255, 0.95),
    "inner_shadow_color": (0, 0, 0, 0.1),
    "color_body": (71, 85, 105, 1.0),
    "color_heading": (30, 41, 59, 1.0),
    "color_h2": (51, 65, 85, 1.0),
    "color_h3": (71, 85, 105, 1.0),
    "color_strong": (30, 41, 59, 1.0),
    "color_em": (255, 71, 87, 1.0),
    "color_link": (255, 71, 87, 1.0),
    "color_code_bg": (241, 245, 249, 1.0),
    "color_code_text": (255, 71, 87, 1.0),
    "color_pre_bg": (30, 41, 59, 1.0),
    "color_pre_text": (226, 232, 240, 1.0),
    "color_blockquote_bg": (241, 245, 249, 1.0),
    "color_blockquote_border": (255, 71, 87, 1.0),
    "color_blockquote_text": (100, 116, 139, 1.0),
    "color_hr": (226, 232, 240, 1.0),
    "color_tag_bg": (255, 71, 87, 1.0),
    "color_tag_text": (255, 255, 255, 1.0),
    "color_list_marker": (255, 71, 87, 1.0),
    "cover_bg_gradient": [(255, 71, 87, 1.0), (254, 202, 87, 1.0)],
    "cover_inner_bg": (243, 243, 243, 1.0),
    "cover_title_gradient": [(0, 0, 0, 1.0), (255, 71, 87, 1.0)],
    "cover_subtitle_color": (0, 0, 0, 1.0),
})

# ── Theme: botanical ───────────────────────────────────────────────
BOTANICAL: Theme = _merge(_BASE, {
    "name": "botanical",
    "display_name": "Botanical",
    "bg_gradient": [(74, 124, 89, 1.0), (143, 188, 143, 1.0)],
    "bg_angle": 135,
    "inner_bg": (255, 255, 255, 0.95),
    "inner_shadow_color": (0, 0, 0, 0.1),
    "color_body": (71, 85, 105, 1.0),
    "color_heading": (31, 41, 55, 1.0),
    "color_h2": (51, 65, 85, 1.0),
    "color_h3": (71, 85, 105, 1.0),
    "color_strong": (31, 41, 55, 1.0),
    "color_em": (74, 124, 89, 1.0),
    "color_link": (74, 124, 89, 1.0),
    "color_code_bg": (241, 245, 249, 1.0),
    "color_code_text": (74, 124, 89, 1.0),
    "color_pre_bg": (30, 41, 59, 1.0),
    "color_pre_text": (226, 232, 240, 1.0),
    "color_blockquote_bg": (241, 245, 249, 1.0),
    "color_blockquote_border": (74, 124, 89, 1.0),
    "color_blockquote_text": (100, 116, 139, 1.0),
    "color_hr": (226, 232, 240, 1.0),
    "color_tag_bg": (74, 124, 89, 1.0),
    "color_tag_text": (255, 255, 255, 1.0),
    "color_list_marker": (74, 124, 89, 1.0),
    "cover_bg_gradient": [(74, 124, 89, 1.0), (143, 188, 143, 1.0)],
    "cover_inner_bg": (243, 243, 243, 1.0),
    "cover_title_gradient": [(31, 41, 55, 1.0), (74, 124, 89, 1.0)],
    "cover_subtitle_color": (0, 0, 0, 1.0),
})

# ── Theme: professional ────────────────────────────────────────────
PROFESSIONAL: Theme = _merge(_BASE, {
    "name": "professional",
    "display_name": "Professional",
    "bg_gradient": [(37, 99, 235, 1.0), (59, 130, 246, 1.0)],
    "bg_angle": 135,
    "inner_bg": (255, 255, 255, 0.95),
    "inner_shadow_color": (0, 0, 0, 0.1),
    "color_body": (71, 85, 105, 1.0),
    "color_heading": (30, 41, 59, 1.0),
    "color_h2": (51, 65, 85, 1.0),
    "color_h3": (71, 85, 105, 1.0),
    "color_strong": (30, 41, 59, 1.0),
    "color_em": (37, 99, 235, 1.0),
    "color_link": (37, 99, 235, 1.0),
    "color_code_bg": (241, 245, 249, 1.0),
    "color_code_text": (37, 99, 235, 1.0),
    "color_pre_bg": (30, 41, 59, 1.0),
    "color_pre_text": (226, 232, 240, 1.0),
    "color_blockquote_bg": (241, 245, 249, 1.0),
    "color_blockquote_border": (37, 99, 235, 1.0),
    "color_blockquote_text": (100, 116, 139, 1.0),
    "color_hr": (226, 232, 240, 1.0),
    "color_tag_bg": (37, 99, 235, 1.0),
    "color_tag_text": (255, 255, 255, 1.0),
    "color_list_marker": (37, 99, 235, 1.0),
    "cover_bg_gradient": [(37, 99, 235, 1.0), (59, 130, 246, 1.0)],
    "cover_inner_bg": (243, 243, 243, 1.0),
    "cover_title_gradient": [(30, 58, 138, 1.0), (37, 99, 235, 1.0)],
    "cover_subtitle_color": (0, 0, 0, 1.0),
})

# ── Theme: retro ───────────────────────────────────────────────────
RETRO: Theme = _merge(_BASE, {
    "name": "retro",
    "display_name": "Retro",
    "bg_gradient": [(211, 84, 0, 1.0), (243, 156, 18, 1.0)],
    "bg_angle": 135,
    "inner_bg": (255, 255, 255, 0.95),
    "inner_shadow_color": (0, 0, 0, 0.1),
    "color_body": (71, 85, 105, 1.0),
    "color_heading": (30, 41, 59, 1.0),
    "color_h2": (51, 65, 85, 1.0),
    "color_h3": (71, 85, 105, 1.0),
    "color_strong": (30, 41, 59, 1.0),
    "color_em": (211, 84, 0, 1.0),
    "color_link": (211, 84, 0, 1.0),
    "color_code_bg": (241, 245, 249, 1.0),
    "color_code_text": (211, 84, 0, 1.0),
    "color_pre_bg": (30, 41, 59, 1.0),
    "color_pre_text": (226, 232, 240, 1.0),
    "color_blockquote_bg": (241, 245, 249, 1.0),
    "color_blockquote_border": (211, 84, 0, 1.0),
    "color_blockquote_text": (100, 116, 139, 1.0),
    "color_hr": (226, 232, 240, 1.0),
    "color_tag_bg": (211, 84, 0, 1.0),
    "color_tag_text": (255, 255, 255, 1.0),
    "color_list_marker": (211, 84, 0, 1.0),
    "cover_bg_gradient": [(211, 84, 0, 1.0), (243, 156, 18, 1.0)],
    "cover_inner_bg": (243, 243, 243, 1.0),
    "cover_title_gradient": [(139, 69, 19, 1.0), (211, 84, 0, 1.0)],
    "cover_subtitle_color": (0, 0, 0, 1.0),
})

# ── Theme: terminal ────────────────────────────────────────────────
TERMINAL: Theme = _merge(_BASE, {
    "name": "terminal",
    "display_name": "Terminal",
    "bg_gradient": [(13, 17, 23, 1.0), (22, 27, 34, 1.0)],
    "bg_angle": 135,
    "inner_bg": (22, 27, 34, 0.95),
    "inner_shadow_color": (0, 0, 0, 0.2),
    "color_body": (201, 209, 217, 1.0),
    "color_heading": (240, 246, 252, 1.0),
    "color_h2": (201, 209, 217, 1.0),
    "color_h3": (139, 148, 158, 1.0),
    "color_strong": (240, 246, 252, 1.0),
    "color_em": (57, 211, 83, 1.0),
    "color_link": (88, 166, 255, 1.0),
    "color_code_bg": (13, 17, 23, 1.0),
    "color_code_text": (57, 211, 83, 1.0),
    "color_pre_bg": (13, 17, 23, 1.0),
    "color_pre_text": (201, 209, 217, 1.0),
    "color_blockquote_bg": (13, 17, 23, 0.6),
    "color_blockquote_border": (57, 211, 83, 1.0),
    "color_blockquote_text": (139, 148, 158, 1.0),
    "color_hr": (33, 38, 45, 1.0),
    "color_tag_bg": (57, 211, 83, 0.2),
    "color_tag_text": (57, 211, 83, 1.0),
    "color_list_marker": (57, 211, 83, 1.0),
    "page_number_color": (139, 148, 158, 0.7),
    "cover_bg_gradient": [(13, 17, 23, 1.0), (33, 38, 45, 1.0)],
    "cover_inner_bg": (22, 27, 34, 1.0),
    "cover_title_gradient": [(57, 211, 83, 1.0), (88, 166, 255, 1.0)],
    "cover_subtitle_color": (201, 209, 217, 1.0),
})

# ── Theme: sketch ──────────────────────────────────────────────────
SKETCH: Theme = _merge(_BASE, {
    "name": "sketch",
    "display_name": "Sketch",
    "bg_gradient": [(85, 85, 85, 1.0), (136, 136, 136, 1.0)],
    "bg_angle": 135,
    "inner_bg": (255, 255, 255, 0.95),
    "inner_shadow_color": (0, 0, 0, 0.1),
    "color_body": (71, 85, 105, 1.0),
    "color_heading": (30, 41, 59, 1.0),
    "color_h2": (51, 65, 85, 1.0),
    "color_h3": (71, 85, 105, 1.0),
    "color_strong": (30, 41, 59, 1.0),
    "color_em": (85, 85, 85, 1.0),
    "color_link": (85, 85, 85, 1.0),
    "color_code_bg": (241, 245, 249, 1.0),
    "color_code_text": (85, 85, 85, 1.0),
    "color_pre_bg": (30, 41, 59, 1.0),
    "color_pre_text": (226, 232, 240, 1.0),
    "color_blockquote_bg": (241, 245, 249, 1.0),
    "color_blockquote_border": (85, 85, 85, 1.0),
    "color_blockquote_text": (100, 116, 139, 1.0),
    "color_hr": (226, 232, 240, 1.0),
    "color_tag_bg": (85, 85, 85, 1.0),
    "color_tag_text": (255, 255, 255, 1.0),
    "color_list_marker": (85, 85, 85, 1.0),
    "cover_bg_gradient": [(85, 85, 85, 1.0), (153, 153, 153, 1.0)],
    "cover_inner_bg": (243, 243, 243, 1.0),
    "cover_title_gradient": [(17, 24, 39, 1.0), (107, 114, 128, 1.0)],
    "cover_subtitle_color": (0, 0, 0, 1.0),
})

# ── Theme: editorial-tech ─────────────────────────────────────────
EDITORIAL_TECH: Theme = _merge(_BASE, {
    "name": "editorial-tech",
    "display_name": "Editorial Tech",
    "font_heading": FONT_SERIF,
    "bg_gradient": [(8, 17, 29, 1.0), (22, 38, 59, 1.0)],
    "bg_angle": 145,
    "inner_bg": (8, 17, 29, 0.98),
    "inner_shadow_color": (0, 0, 0, 0.2),
    "color_body": (228, 236, 246, 0.95),
    "color_heading": (249, 251, 255, 1.0),
    "color_h2": (249, 251, 255, 1.0),
    "color_h3": (228, 236, 246, 1.0),
    "color_strong": (255, 255, 255, 1.0),
    "color_em": (140, 199, 255, 1.0),
    "color_link": (159, 214, 255, 1.0),
    "color_code_bg": (147, 197, 253, 0.14),
    "color_code_text": (217, 235, 255, 1.0),
    "color_pre_bg": (5, 10, 19, 0.74),
    "color_pre_text": (234, 240, 247, 1.0),
    "color_blockquote_bg": (255, 255, 255, 0.06),
    "color_blockquote_border": (140, 199, 255, 0.5),
    "color_blockquote_text": (247, 251, 255, 1.0),
    "color_hr": (255, 255, 255, 0.15),
    "color_tag_bg": (255, 255, 255, 0.06),
    "color_tag_text": (220, 231, 245, 1.0),
    "color_list_marker": (140, 199, 255, 1.0),
    "page_number_color": (210, 220, 232, 0.68),
    # editorial cover uses a special renderer, these are fallbacks
    "cover_bg_gradient": [(8, 17, 29, 1.0), (22, 38, 59, 1.0)],
    "cover_inner_bg": (8, 17, 29, 1.0),
    "cover_title_gradient": [(248, 251, 255, 1.0), (200, 220, 240, 1.0)],
    "cover_subtitle_color": (201, 209, 217, 1.0),
    # editorial-specific
    "editorial_accent_glow": (105, 170, 255, 0.25),
    "editorial_secondary_glow": (47, 226, 197, 0.18),
    "editorial_grid_color": (255, 255, 255, 0.035),
    "editorial_frame_color": (255, 255, 255, 0.16),
    "editorial_kicker_bg": (255, 255, 255, 0.08),
    "editorial_kicker_border": (255, 255, 255, 0.16),
    "editorial_kicker_color": (221, 232, 247, 0.92),
    "editorial_fact_bg": (255, 255, 255, 0.08),
    "editorial_fact_border": (255, 255, 255, 0.16),
    "editorial_meta_border": (255, 255, 255, 0.14),
    "editorial_meta_color": (188, 203, 223, 0.78),
})


# ── Theme registry ─────────────────────────────────────────────────
THEMES: Dict[str, Theme] = {
    "default": DEFAULT,
    "playful-geometric": PLAYFUL_GEOMETRIC,
    "neo-brutalism": NEO_BRUTALISM,
    "botanical": BOTANICAL,
    "professional": PROFESSIONAL,
    "retro": RETRO,
    "terminal": TERMINAL,
    "sketch": SKETCH,
    "editorial-tech": EDITORIAL_TECH,
}


def get_theme(name: str) -> Theme:
    """Return a theme by name. Falls back to 'default'."""
    return THEMES.get(name, DEFAULT)


def list_themes() -> list[str]:
    """Return sorted list of available theme names."""
    return sorted(THEMES.keys())
