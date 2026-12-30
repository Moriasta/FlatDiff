"""Extract HTML document lang, title, canonical link and meta tags."""

from __future__ import annotations

from html.parser import HTMLParser

EXTENSIONS = (".html", ".htm")


class _MetaExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.data: dict[str, object] = {}
        self._in_title = False
        self._title_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        amap = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()
        if t == "html" and "lang" in amap:
            self.data["html.lang"] = amap["lang"].strip()
        elif t == "title":
            self._in_title = True
            self._title_parts = []
        elif t == "meta":
            if "charset" in amap:
                self.data["meta.charset"] = amap["charset"].lower()
            mkey = amap.get("name") or amap.get("property") or amap.get("http-equiv")
            if mkey:
                self.data[f"meta[{mkey.lower()}]"] = amap.get("content", "")
        elif t == "link" and amap.get("rel", "").lower() == "canonical":
            self.data["link.canonical"] = amap.get("href", "")

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title" and self._in_title:
            self._in_title = False
            self.data["head.title"] = " ".join("".join(self._title_parts).split())


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    ext = _MetaExtractor()
    ext.feed(text)
    return ext.data


CASES = [
    (
        '<html lang="zh-Hant"><head><meta charset="UTF-8"><title>Demo</title><meta name="description" content="Hi"></head></html>',
        '<html lang="zh-Hant"><head><meta name="description" content="Hi"><meta charset="utf-8"><title>  Demo </title></head></html>',
        [],
    ),
    (
        '<html><head><title>Old</title></head></html>',
        '<html lang="en"><head><title>New</title></head></html>',
        [("+", "html.lang"), ("~", "head.title")],
    ),
]
