"""Convert HTML job descriptions to plain text."""

import re
from html.parser import HTMLParser

BLOCK_TAGS = {"p", "div", "br", "ul", "ol", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6"}
HIDDEN_TAGS = {"script", "style"}


def html_to_text(html: str) -> str:
    """Return readable text with one line per paragraph or list item."""
    parser = _TextExtractor()
    parser.feed(html)
    parser.close()
    lines = (re.sub(r"\s+", " ", line).strip() for line in "".join(parser.parts).split("\n"))
    return "\n".join(line for line in lines if line)


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._hidden_depth = 0
        self._bullet_pending = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in HIDDEN_TAGS:
            self._hidden_depth += 1
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")
            if tag == "li":
                self._bullet_pending = True

    def handle_endtag(self, tag: str) -> None:
        if tag in HIDDEN_TAGS:
            self._hidden_depth = max(0, self._hidden_depth - 1)
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self._hidden_depth:
            # Wait for text, since a list item often opens with another block tag
            if self._bullet_pending and data.strip():
                self.parts.append("- ")
                self._bullet_pending = False
            # Line breaks in the source are only spacing; tags decide where lines end
            self.parts.append(re.sub(r"\s+", " ", data))
