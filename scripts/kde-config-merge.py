#!/usr/bin/env python3
"""Small, dependency-free KConfig/INI helpers used by the installer scripts."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

SECTION_RE = re.compile(r"^\[(.+)\]\s*$")


def parse_kconfig(text: str) -> tuple[list[str], dict[str, list[tuple[str, str]]]]:
    order: list[str] = []
    sections: dict[str, list[tuple[str, str]]] = {}
    current = ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith(";"):
            continue
        m = SECTION_RE.match(line)
        if m:
            current = m.group(1)
            if current not in sections:
                sections[current] = []
                order.append(current)
            continue
        if "=" in line:
            key, value = line.split("=", 1)
            if current not in sections:
                sections[current] = []
                order.append(current)
            sections[current].append((key.strip(), value.strip()))
    return order, sections


def dump_kconfig(order: list[str], sections: dict[str, list[tuple[str, str]]]) -> str:
    chunks: list[str] = []
    for sec in order:
        if sec not in sections:
            continue
        if sec:
            chunks.append(f"[{sec}]")
        chunks.extend(f"{k}={v}" for k, v in sections[sec])
        chunks.append("")
    return "\n".join(chunks).rstrip() + "\n"


def merge(target: Path, source: Path) -> None:
    order: list[str] = []
    sections: dict[str, list[tuple[str, str]]] = {}
    if target.exists():
        order, sections = parse_kconfig(target.read_text(encoding="utf-8"))
    s_order, s_sections = parse_kconfig(source.read_text(encoding="utf-8"))
    for sec in s_order:
        if sec not in sections:
            order.append(sec)
            sections[sec] = []
        incoming = s_sections[sec]
        existing_keys = {k for k, _ in sections[sec]}
        # Replace existing keys in place, append new keys.
        replacements = dict(incoming)
        new_list: list[tuple[str, str]] = []
        seen: set[str] = set()
        for key, value in sections[sec]:
            if key in replacements and key not in seen:
                new_list.append((key, replacements[key]))
                seen.add(key)
            else:
                new_list.append((key, value))
        for key, value in incoming:
            if key not in existing_keys and key not in seen:
                new_list.append((key, value))
                seen.add(key)
        sections[sec] = new_list
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(dump_kconfig(order, sections), encoding="utf-8")


def set_key(path: Path, section: str, key: str, value: str) -> None:
    order: list[str] = []
    sections: dict[str, list[tuple[str, str]]] = {}
    if path.exists():
        order, sections = parse_kconfig(path.read_text(encoding="utf-8"))
    if section not in sections:
        order.append(section)
        sections[section] = []
    updated = False
    new_list = []
    for k, v in sections[section]:
        if k == key:
            new_list.append((k, value))
            updated = True
        else:
            new_list.append((k, v))
    if not updated:
        new_list.append((key, value))
    sections[section] = new_list
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dump_kconfig(order, sections), encoding="utf-8")


def get_key(path: Path, section: str, key: str) -> str:
    if not path.exists():
        return ""
    _, sections = parse_kconfig(path.read_text(encoding="utf-8"))
    for k, v in sections.get(section, []):
        if k == key:
            return v
    return ""


def unset_key(path: Path, section: str, key: str) -> None:
    if not path.exists():
        return
    order, sections = parse_kconfig(path.read_text(encoding="utf-8"))
    if section not in sections:
        return
    sections[section] = [(k, v) for k, v in sections[section] if k != key]
    path.write_text(dump_kconfig(order, sections), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_merge = sub.add_parser("merge")
    p_merge.add_argument("target", type=Path)
    p_merge.add_argument("source", type=Path)
    p_set = sub.add_parser("set")
    p_set.add_argument("target", type=Path)
    p_set.add_argument("section")
    p_set.add_argument("key")
    p_set.add_argument("value")
    p_get = sub.add_parser("get")
    p_get.add_argument("target", type=Path)
    p_get.add_argument("section")
    p_get.add_argument("key")
    p_unset = sub.add_parser("unset")
    p_unset.add_argument("target", type=Path)
    p_unset.add_argument("section")
    p_unset.add_argument("key")
    args = ap.parse_args()
    if args.cmd == "merge":
        merge(args.target, args.source)
    elif args.cmd == "set":
        set_key(args.target, args.section, args.key, args.value)
    elif args.cmd == "get":
        print(get_key(args.target, args.section, args.key))
    elif args.cmd == "unset":
        unset_key(args.target, args.section, args.key)


if __name__ == "__main__":
    main()
