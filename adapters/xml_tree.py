"""Flatten XML trees into element text and sorted attribute paths."""

from __future__ import annotations

import xml.etree.ElementTree as ET

EXTENSIONS = (".xml",)


def _walk_xml(elem: ET.Element, path: str, out: dict[str, object], key: str | None) -> None:
    for attr_name in sorted(elem.attrib):
        out[f"{path}/@{attr_name}"] = elem.attrib[attr_name]
    text = (elem.text or "").strip()
    if text or (not elem.attrib and len(elem) == 0):
        out[path] = text
    counts: dict[str, int] = {}
    for child in elem:
        if key and key in child.attrib:
            cpath = f"{path}/{child.tag}[@{key}={child.attrib[key]}]"
        else:
            idx = counts.get(child.tag, 0) + 1
            counts[child.tag] = idx
            cpath = f"{path}/{child.tag}[{idx}]"
        _walk_xml(child, cpath, out, key)


def flatten(text: str, key: str | None = None) -> dict[str, object]:
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError(f"Invalid XML: {exc}") from exc
    out: dict[str, object] = {}
    _walk_xml(root, f"/{root.tag}", out, key)
    return out


CASES = [
    (
        '<cfg env="prod" region="ap"><port>8080</port></cfg>',
        '<cfg region="ap" env="prod">\n  <port>8080</port>\n</cfg>',
        [],
    ),
    (
        '<items><item id="a">10</item><item id="b">20</item></items>',
        '<items><item id="b">25</item><item id="a">10</item></items>',
        [("~", "/items/item[@id=b]")],
        "id",
    ),
]
