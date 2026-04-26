"""
Markdown parser for RedFlow.

Parses Markdown into a list of Block objects for the Cairo renderer.
Handles: YAML front-matter, headings, paragraphs, lists, blockquotes,
code blocks, horizontal rules, inline formatting, and hashtags.
"""

import re
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class InlineSpan:
    """A segment of text with formatting."""
    text: str
    bold: bool = False
    italic: bool = False
    code: bool = False
    link: Optional[str] = None


@dataclass
class Block:
    """A renderable block element."""
    kind: str  # "h1","h2","h3","paragraph","bullet","numbered","blockquote",
               # "code","hr","tags","image"
    spans: List[InlineSpan] = field(default_factory=list)
    raw_text: str = ""
    language: str = ""  # for code blocks
    level: int = 0  # for nested lists
    items: List[str] = field(default_factory=list)  # for tags


def parse_yaml_frontmatter(text: str) -> tuple[dict, str]:
    """Extract YAML front-matter and return (metadata, body)."""
    pattern = r'^---\s*\n(.*?)\n---\s*\n'
    match = re.match(pattern, text, re.DOTALL)
    if not match:
        return {}, text.strip()

    yaml_str = match.group(1)
    body = text[match.end():]
    metadata = {}
    for line in yaml_str.split('\n'):
        line = line.strip()
        if ':' in line:
            key, _, value = line.partition(':')
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if value:
                metadata[key] = value
    return metadata, body.strip()


def parse_inline(text: str) -> List[InlineSpan]:
    """Parse inline markdown: **bold**, *italic*, `code`, [text](url)."""
    spans = []
    # Pattern matches: **bold**, *italic*, `code`, [text](url), or plain text
    pattern = re.compile(
        r'(\*\*(.+?)\*\*)'       # bold
        r'|(\*(.+?)\*)'          # italic
        r'|(`([^`]+)`)'          # inline code
        r'|(\[([^\]]+)\]\(([^)]+)\))'  # link
        r'|([^*`\[]+)'           # plain text
        r'|(.)'                  # single char fallback
    )
    for m in pattern.finditer(text):
        if m.group(2):  # bold
            spans.append(InlineSpan(text=m.group(2), bold=True))
        elif m.group(4):  # italic
            spans.append(InlineSpan(text=m.group(4), italic=True))
        elif m.group(6):  # code
            spans.append(InlineSpan(text=m.group(6), code=True))
        elif m.group(8):  # link
            spans.append(InlineSpan(text=m.group(8), link=m.group(9)))
        elif m.group(10):  # plain
            spans.append(InlineSpan(text=m.group(10)))
        elif m.group(11):  # single char
            spans.append(InlineSpan(text=m.group(11)))
    return spans or [InlineSpan(text=text)]


def parse_markdown(text: str) -> List[Block]:
    """Parse markdown body text into a list of Block objects."""
    blocks: List[Block] = []
    lines = text.split('\n')
    i = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Empty line — skip
        if not stripped:
            i += 1
            continue

        # Horizontal rule
        if re.match(r'^---+$', stripped) or re.match(r'^\*\*\*+$', stripped):
            blocks.append(Block(kind="hr"))
            i += 1
            continue

        # Headings
        heading_match = re.match(r'^(#{1,3})\s+(.+)', stripped)
        if heading_match:
            level = len(heading_match.group(1))
            text_content = heading_match.group(2).strip()
            blocks.append(Block(
                kind=f"h{level}",
                spans=parse_inline(text_content),
                raw_text=text_content,
            ))
            i += 1
            continue

        # Code block
        if stripped.startswith('```'):
            lang = stripped[3:].strip()
            code_lines = []
            i += 1
            while i < len(lines):
                if lines[i].strip().startswith('```'):
                    i += 1
                    break
                code_lines.append(lines[i])
                i += 1
            blocks.append(Block(
                kind="code",
                raw_text='\n'.join(code_lines),
                language=lang,
            ))
            continue

        # Blockquote
        if stripped.startswith('>'):
            quote_lines = []
            while i < len(lines) and lines[i].strip().startswith('>'):
                content = re.sub(r'^>\s?', '', lines[i].strip())
                quote_lines.append(content)
                i += 1
            full_text = ' '.join(quote_lines)
            blocks.append(Block(
                kind="blockquote",
                spans=parse_inline(full_text),
                raw_text=full_text,
            ))
            continue

        # Unordered list
        list_match = re.match(r'^[-*+]\s+(.+)', stripped)
        if list_match:
            items_blocks = []
            while i < len(lines):
                lm = re.match(r'^[-*+]\s+(.+)', lines[i].strip())
                if not lm:
                    break
                items_blocks.append(Block(
                    kind="bullet",
                    spans=parse_inline(lm.group(1)),
                    raw_text=lm.group(1),
                ))
                i += 1
            blocks.extend(items_blocks)
            continue

        # Ordered list
        ol_match = re.match(r'^(\d+)[.)]\s+(.+)', stripped)
        if ol_match:
            items_blocks = []
            num = 1
            while i < len(lines):
                om = re.match(r'^(\d+)[.)]\s+(.+)', lines[i].strip())
                if not om:
                    break
                items_blocks.append(Block(
                    kind="numbered",
                    spans=parse_inline(om.group(2)),
                    raw_text=om.group(2),
                    level=num,
                ))
                num += 1
                i += 1
            blocks.extend(items_blocks)
            continue

        # Image
        img_match = re.match(r'^!\[([^\]]*)\]\(([^)]+)\)', stripped)
        if img_match:
            blocks.append(Block(
                kind="image",
                raw_text=img_match.group(2),  # URL
                spans=[InlineSpan(text=img_match.group(1))],  # alt
            ))
            i += 1
            continue

        # Hashtags line (e.g. "#AI #OpenAI #科技")
        tags_match = re.match(r'^((?:#[\w\u4e00-\u9fff]+\s*)+)$', stripped)
        if tags_match:
            tags = re.findall(r'#([\w\u4e00-\u9fff]+)', stripped)
            blocks.append(Block(kind="tags", items=tags))
            i += 1
            continue

        # Regular paragraph — collect continuation lines
        para_lines = [stripped]
        i += 1
        while i < len(lines):
            next_stripped = lines[i].strip()
            if not next_stripped:
                break
            if (next_stripped.startswith('#') or next_stripped.startswith('>')
                    or next_stripped.startswith('```')
                    or re.match(r'^[-*+]\s+', next_stripped)
                    or re.match(r'^\d+[.)]\s+', next_stripped)
                    or re.match(r'^---+$', next_stripped)
                    or re.match(r'^!\[', next_stripped)):
                break
            para_lines.append(next_stripped)
            i += 1

        full_text = ' '.join(para_lines)
        blocks.append(Block(
            kind="paragraph",
            spans=parse_inline(full_text),
            raw_text=full_text,
        ))

    return blocks


def split_by_separator(text: str) -> List[str]:
    """Split markdown body by --- separators into card sections."""
    parts = re.split(r'\n---+\n', text)
    return [p.strip() for p in parts if p.strip()]
