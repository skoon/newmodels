"""Tests for the HTML contact sheet of preview renders."""

from pathlib import Path

from voxelkit.contact_sheet import render_contact_sheet


def test_contact_sheet_lists_every_image_grouped_and_sorted() -> None:
    groups = {
        "tiles": [Path("out/previews/floor_plate_clean.png")],
        "props": [Path("out/previews/crate_small_clean.png"), Path("out/previews/crt_terminal_clean_on.png")],
    }
    refs = [Path("docs/ref_scene.jpg")]
    html = render_contact_sheet(groups, refs, "Retro look")
    assert html.count("<img") == 4
    assert html.index("<h2>props</h2>") < html.index("<h2>tiles</h2>")
    assert "<title>Retro look</title>" in html
    assert "crt_terminal_clean_on" in html


def test_contact_sheet_escapes_names() -> None:
    html = render_contact_sheet({"a<b": [Path("x&y.png")]}, [], "T & <T>")
    assert "a&lt;b" in html
    assert "x&amp;y" in html
    assert "T &amp; &lt;T&gt;" in html
    assert "<T>" not in html


def test_contact_sheet_uses_file_uris(tmp_path: Path) -> None:
    img = tmp_path / "a.png"
    html = render_contact_sheet({"g": [img]}, [], "t")
    assert img.resolve().as_uri() in html
