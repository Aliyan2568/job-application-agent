"""Tests for HTML to text conversion."""

import pytest

from app.sources.html_text import html_to_text


@pytest.mark.parametrize(
    ("html", "expected"),
    [
        ("", ""),
        ("Plain text", "Plain text"),
        ("<h2>About</h2><p>We build\ntools.</p>", "About\nWe build tools."),
        ("<ul><li>Python</li><li>SQL</li></ul>", "- Python\n- SQL"),
        ("<p>Use <strong>Python</strong> daily</p>", "Use Python daily"),
        ("<p>R&amp;D&nbsp;team</p><p>&nbsp;</p>", "R&D team"),
        ("One<br>Two", "One\nTwo"),
        ("<style>p {color: red}</style><p>Visible</p>", "Visible"),
    ],
)
def test_html_to_text(html, expected):
    assert html_to_text(html) == expected


def test_paragraph_inside_list_item_keeps_its_bullet():
    assert html_to_text("<ul><li><p>Python</p></li></ul>") == "- Python"
