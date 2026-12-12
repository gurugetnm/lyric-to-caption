#!/usr/bin/env python3
"""Local, optional caption memory for the lyric-to-caption skill.

Standard library only. No network access. Stores plain Markdown in
$LYRIC_TO_CAPTION_HOME (default: ~/.lyric-to-caption) so any agent, or the
user, can read and edit it.

Usage:
  memory.py path
  memory.py init
  memory.py add {approved,rejected,posted} --text TEXT [--language L] [--genre G] [--note N]
  memory.py remove {approved,rejected,posted} --text TEXT
  memory.py prefer --text RULE [--genre G]
  memory.py show [{approved,rejected,posted,preferences}] [--genre G]
"""
import argparse
import datetime
import os
import sys
import unicodedata
from pathlib import Path

KINDS = ("approved", "rejected", "posted")
TITLES = {
    "approved": "# Approved captions\n\nCaptions the user explicitly saved or liked.\n",
    "rejected": "# Rejected captions\n\nCaptions or patterns the user explicitly rejected. Avoid these and close variants.\n",
    "posted": "# Posted captions\n\nCaptions the user says they actually posted. Posting is not the same as approval.\n",
    "preferences": "# Preferences\n\nLasting instructions the user asked to keep. Session-only directions do not belong here.\n\n## Global\n\n## By genre\n",
}


def home() -> Path:
    raw = os.environ.get("LYRIC_TO_CAPTION_HOME", "").strip()
    return Path(raw).expanduser() if raw else Path.home() / ".lyric-to-caption"


def file_for(kind: str) -> Path:
    return home() / f"{kind}.md"


def init() -> Path:
    root = home()
    root.mkdir(parents=True, exist_ok=True)
    for kind, title in TITLES.items():
        target = file_for(kind)
        if not target.exists():
            target.write_text(title, encoding="utf-8")
    return root


def norm(text: str) -> str:
    text = unicodedata.normalize("NFC", text).casefold()
    return "".join(c for c in text if unicodedata.category(c)[0] not in "PZC")


def one_line(text: str) -> str:
    return " / ".join(part.strip() for part in text.strip().splitlines() if part.strip())


def entries(kind: str):
    """Return the entries of a caption file as a list of (caption, block_lines)."""
    target = file_for(kind)
    if not target.exists():
        return [], ""
    lines = target.read_text(encoding="utf-8").splitlines()
    header, blocks, current = [], [], None
    for line in lines:
        if line.startswith("- caption: "):
            current = [line]
            blocks.append(current)
        elif current is not None and line.startswith("  "):
            current.append(line)
        elif current is None:
            header.append(line)
        else:
            current = None
            if line.strip():
                header.append(line)
    parsed = [(b[0][len("- caption: "):], b) for b in blocks]
    return parsed, "\n".join(header).rstrip() + "\n"


def write(kind: str, parsed, header: str) -> None:
    body = "\n".join("\n".join(block) for _, block in parsed)
    file_for(kind).write_text(header + ("\n" + body + "\n" if body else ""), encoding="utf-8")


def remove(kind: str, text: str) -> bool:
    parsed, header = entries(kind)
    key = norm(one_line(text))
    kept = [p for p in parsed if norm(p[0]) != key]
    if len(kept) != len(parsed):
        write(kind, kept, header)
        return True
    return False


def add(kind: str, text: str, language=None, genre=None, note=None) -> str:
    init()
    caption = one_line(text)
    if not caption:
        raise SystemExit("Caption text is empty.")
    # A new verdict supersedes the opposite one. Posting history is kept separately.
    opposite = {"approved": "rejected", "rejected": "approved"}.get(kind)
    if opposite and remove(opposite, caption):
        print(f"Removed from {opposite}.md")
    parsed, header = entries(kind)
    if any(norm(c) == norm(caption) for c, _ in parsed):
        return "already saved"
    block = [f"- caption: {caption}"]
    for label, value in (("language", language), ("genre", genre), ("note", note)):
        if value:
            block.append(f"  {label}: {one_line(value)}")
    block.append(f"  date: {datetime.date.today().isoformat()}")
    parsed.append((caption, block))
    write(kind, parsed, header)
    return "saved"


def prefer(rule: str, genre=None) -> str:
    init()
    target = file_for("preferences")
    text = target.read_text(encoding="utf-8")
    rule = one_line(rule)
    line = f"- {rule}" if not genre else f"- {genre.strip().lower()}: {rule}"
    if norm(line) in {norm(l) for l in text.splitlines() if l.startswith("- ")}:
        return "already saved"
    marker = "## By genre" if genre else "## Global"
    if marker not in text:
        text = text.rstrip() + f"\n\n{marker}\n"
    head, _, tail = text.partition(marker)
    # Insert at the end of the section, before the next heading.
    section, sep, rest = tail.partition("\n## ")
    section = section.rstrip() + "\n" + line + "\n"
    text = head + marker + section + (("\n## " + rest) if sep else "")
    target.write_text(text, encoding="utf-8")
    return "saved"


def show(kind=None, genre=None) -> str:
    kinds = [kind] if kind else ["preferences", *KINDS]
    out = []
    for k in kinds:
        target = file_for(k)
        if not target.exists():
            continue
        if genre and k != "preferences":
            parsed, header = entries(k)
            g = genre.strip().lower()
            picked = [b for _, b in parsed if any(l.strip().lower() == f"genre: {g}" for l in b)]
            out.append(header + "\n".join("\n".join(b) for b in picked))
        else:
            out.append(target.read_text(encoding="utf-8"))
    return "\n".join(out) if out else f"No saved memory at {home()}"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Optional local memory for lyric-to-caption.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("path", help="print the memory directory")
    sub.add_parser("init", help="create the memory directory and empty files")
    for name in ("add", "remove"):
        p = sub.add_parser(name)
        p.add_argument("kind", choices=KINDS)
        p.add_argument("--text", required=True)
        if name == "add":
            p.add_argument("--language")
            p.add_argument("--genre")
            p.add_argument("--note")
    p = sub.add_parser("prefer", help="save a lasting preference")
    p.add_argument("--text", required=True)
    p.add_argument("--genre")
    p = sub.add_parser("show")
    p.add_argument("kind", nargs="?", choices=[*KINDS, "preferences"])
    p.add_argument("--genre")
    args = parser.parse_args(argv)

    if args.command == "path":
        print(home())
    elif args.command == "init":
        print(init())
    elif args.command == "add":
        print(add(args.kind, args.text, args.language, args.genre, args.note))
    elif args.command == "remove":
        print("removed" if remove(args.kind, args.text) else "not found")
    elif args.command == "prefer":
        print(prefer(args.text, args.genre))
    elif args.command == "show":
        print(show(args.kind, args.genre))
    return 0


if __name__ == "__main__":
    sys.exit(main())
