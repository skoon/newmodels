"""A static HTML contact sheet: preview renders grouped by category beside reference images."""

from collections.abc import Mapping
from html import escape
from pathlib import Path

_STYLE = """
body { background: #141210; color: #d8d2c4; font-family: system-ui, sans-serif; margin: 24px; }
h1 { font-weight: 600; }
h2 { border-bottom: 1px solid #3a352e; padding-bottom: 4px; margin-top: 32px; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 16px; }
.refs { grid-template-columns: repeat(auto-fill, minmax(420px, 1fr)); }
figure { margin: 0; background: #1d1a17; padding: 8px; border-radius: 6px; }
img { width: 100%; height: auto; display: block; }
figcaption { font-size: 12px; margin-top: 6px; color: #a89f8e; word-break: break-all; }
"""


def _figure(path: Path) -> str:
    uri = escape(path.resolve().as_uri(), quote=True)
    name = escape(path.stem)
    return f'<figure><img src="{uri}" alt="{name}" loading="lazy"><figcaption>{name}</figcaption></figure>'


def render_contact_sheet(
    groups: Mapping[str, list[Path]],
    references: list[Path],
    title: str,
) -> str:
    """Return a self-contained HTML page with one section per group (sorted) plus references."""
    sections: list[str] = []
    if references:
        figures = "".join(_figure(p) for p in references)
        sections.append(f'<h2>references</h2><div class="grid refs">{figures}</div>')
    for group in sorted(groups):
        figures = "".join(_figure(p) for p in sorted(groups[group]))
        sections.append(f'<h2>{escape(group)}</h2><div class="grid">{figures}</div>')
    safe_title = escape(title)
    return (
        "<!DOCTYPE html>\n"
        f'<html lang="en"><head><meta charset="utf-8"><title>{safe_title}</title>'
        f"<style>{_STYLE}</style></head>"
        f"<body><h1>{safe_title}</h1>{''.join(sections)}</body></html>\n"
    )
