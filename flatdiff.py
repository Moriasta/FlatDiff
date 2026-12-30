"""Semantic offline diff engine for structured configuration and tabular files."""

from __future__ import annotations

import argparse
import importlib
import json
import pkgutil
import sys
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import Sequence

import adapters


@dataclass(frozen=True)
class AdapterSpec:
    name: str
    extensions: tuple[str, ...]
    description: str
    module: ModuleType


@dataclass(frozen=True)
class DiffEntry:
    kind: str  # "+", "-", "~"
    path: str
    old: object = None
    new: object = None


def discover_adapters() -> list[AdapterSpec]:
    found: list[AdapterSpec] = []
    for info in sorted(pkgutil.iter_modules(adapters.__path__), key=lambda item: item.name):
        if info.name.startswith("_"):
            continue
        mod = importlib.import_module(f"adapters.{info.name}")
        doc = (mod.__doc__ or "").strip().splitlines()[0] if mod.__doc__ else ""
        exts = tuple(str(e).lower() for e in getattr(mod, "EXTENSIONS", ()))
        found.append(AdapterSpec(name=info.name, extensions=exts, description=doc, module=mod))
    return found


def resolve_adapter(
    all_adapters: Sequence[AdapterSpec],
    format_name: str | None,
    file_path: str,
) -> AdapterSpec:
    by_name = {ad.name: ad for ad in all_adapters}
    if format_name:
        if format_name not in by_name:
            raise ValueError(f"Unknown format adapter: {format_name}")
        return by_name[format_name]
    lower_name = Path(file_path).name.lower()
    suffix = Path(file_path).suffix.lower()
    # Match exact filename pseudo-extensions like '.env' first, then standard suffixes
    for ad in all_adapters:
        if lower_name in ad.extensions:
            return ad
    for ad in all_adapters:
        if suffix and suffix in ad.extensions:
            return ad
    raise ValueError(f"No adapter registered for '{file_path}' (pass --format explicitly)")


def compute_diff(
    left_map: dict[str, object],
    right_map: dict[str, object],
    ignore_paths: Sequence[str] = (),
) -> list[DiffEntry]:
    ignored = set(ignore_paths)
    all_keys = sorted((set(left_map) | set(right_map)) - ignored)
    entries: list[DiffEntry] = []
    for k in all_keys:
        in_left = k in left_map
        in_right = k in right_map
        if not in_left:
            entries.append(DiffEntry(kind="+", path=k, old=None, new=right_map[k]))
        elif not in_right:
            entries.append(DiffEntry(kind="-", path=k, old=left_map[k], new=None))
        else:
            lv, rv = left_map[k], right_map[k]
            if lv != rv or type(lv) is not type(rv):
                entries.append(DiffEntry(kind="~", path=k, old=lv, new=rv))
    entries.sort(key=lambda e: (e.kind, e.path))
    return entries


def diff_texts(
    left_text: str,
    right_text: str,
    format_name: str,
    key: str | None = None,
    ignore_paths: Sequence[str] = (),
) -> list[DiffEntry]:
    ad = resolve_adapter(discover_adapters(), format_name=format_name, file_path="")
    left_map = ad.module.flatten(left_text, key=key)
    right_map = ad.module.flatten(right_text, key=key)
    return compute_diff(left_map, right_map, ignore_paths=ignore_paths)


def _format_val(val: object) -> str:
    return json.dumps(val, ensure_ascii=False)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="flatdiff.py",
        description="Compare structured UTF-8 files semantically offline.",
    )
    parser.add_argument("left", nargs="?", help="Left (baseline) UTF-8 file.")
    parser.add_argument("right", nargs="?", help="Right (updated) UTF-8 file.")
    parser.add_argument("--list", action="store_true", help="List installed format adapters.")
    parser.add_argument("--format", dest="format_name", metavar="NAME", help="Force a specific adapter by name.")
    parser.add_argument("--key", metavar="COLUMN", help="Primary key field/column for aligning records.")
    parser.add_argument("--ignore", action="append", default=[], metavar="PATH", help="Ignore exact flattened path.")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON array of diff objects.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    all_adapters = discover_adapters()

    if args.list:
        for ad in all_adapters:
            exts = ", ".join(ad.extensions) if ad.extensions else "(manual --format)"
            print(f"{ad.name:<22} [{exts}] {ad.description}")
        return 0

    if not args.left or not args.right:
        parser.print_usage(sys.stderr)
        return 2

    try:
        adapter = resolve_adapter(all_adapters, args.format_name, args.left)
        left_raw = Path(args.left).read_text(encoding="utf-8")
        right_raw = Path(args.right).read_text(encoding="utf-8")
        left_map = adapter.module.flatten(left_raw, key=args.key)
        right_map = adapter.module.flatten(right_raw, key=args.key)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    diffs = compute_diff(left_map, right_map, ignore_paths=args.ignore)
    if args.as_json:
        payload = [
            {"kind": d.kind, "path": d.path, "old": d.old, "new": d.new}
            for d in diffs
        ]
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for d in diffs:
            if d.kind == "+":
                print(f"+ {d.path} = {_format_val(d.new)}")
            elif d.kind == "-":
                print(f"- {d.path} = {_format_val(d.old)}")
            else:
                print(f"~ {d.path}: {_format_val(d.old)} -> {_format_val(d.new)}")

    return 1 if diffs else 0


if __name__ == "__main__":
    raise SystemExit(main())
