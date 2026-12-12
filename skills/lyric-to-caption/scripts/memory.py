#!/usr/bin/env python3
"""Optional local caption memory for the lyric-to-caption skill.

Standard library only. No network access. Plain Markdown files in
$LYRIC_TO_CAPTION_HOME (default: ~/.lyric-to-caption) that any agent, or the
user, can read and edit. Files written by v1.0.0 remain valid.

Commands:
  path                                   print the memory folder
  init                                   create the folder and empty files
  add KIND --text T [--genre G] [--language L] [--reason R]
                                         KIND: approved, rejected, posted, authored
  remove KIND --text T                   remove one saved caption
  prefer --text RULE [--genre G]         save a lasting preference
  unprefer [--text RULE] [--genre G]     remove a preference (all rules for G if no text)
  show [KIND|preferences] [--genre G] [--language L] [--limit N]
  check --text T [--text T ...]          report exact matches with saved captions
  export [--format md|json]              print everything (to stdout)
"""
import argparse
import contextlib
import datetime
import json
import os
import sys
import tempfile
import unicodedata
from pathlib import Path

KINDS = ("approved", "rejected", "posted", "authored")
TITLES = {
    "approved": "# Approved captions\n\nCaptions the user explicitly saved or liked.\n",
    "rejected": "# Rejected captions\n\nCaptions or patterns the user explicitly rejected. Avoid these and close variants.\n",
    "posted": "# Posted captions\n\nCaptions the user says they actually posted. Posting is not the same as approval.\n",
    "authored": "# My own captions\n\nCaptions the user wrote themselves. Use them to learn their voice, never copy them.\n",
    "preferences": "# Preferences\n\nLasting instructions the user asked to keep. Session-only directions do not belong here.\n\n## Global\n\n## By genre\n",
}
PREFIX = "- caption: "


class MemoryProblem(SystemExit):
    """Exit with a readable message instead of a traceback."""


def home() -> Path:
    raw = os.environ.get("LYRIC_TO_CAPTION_HOME", "").strip()
    root = Path(raw).expanduser() if raw else Path.home() / ".lyric-to-caption"
    if root.exists() and not root.is_dir():
        raise MemoryProblem(f"Memory path is not a folder: {root}")
    return root


def file_for(kind: str) -> Path:
    if kind not in (*KINDS, "preferences"):
        raise MemoryProblem(f"Unknown memory file: {kind}")
    return home() / f"{kind}.md"


def inside_git_repo(path: Path) -> bool:
    for parent in [path, *path.parents]:
        if (parent / ".git").exists():
            return True
    return False


def init() -> Path:
    root = home()
    root.mkdir(parents=True, exist_ok=True)
    if inside_git_repo(root.resolve()):
        print(f"Warning: {root} is inside a Git repository. Keep personal memory out of repositories.", file=sys.stderr)
    for kind, title in TITLES.items():
        target = file_for(kind)
        if not target.exists():
            atomic_write(target, title)
    return root


@contextlib.contextmanager
def locked():
    """Serialize writers on POSIX. Elsewhere, writes are still atomic but not locked."""
    root = home()
    try:
        import fcntl
    except ImportError:  # Windows
        fcntl = None
    if fcntl is None or not root.is_dir():
        yield
        return
    with open(root / ".lock", "a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)


def atomic_write(target: Path, text: str) -> None:
    if target.is_symlink():
        raise MemoryProblem(f"Refusing to write through a symbolic link: {target}")
    fd, tmp = tempfile.mkstemp(dir=target.parent, prefix=f".{target.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, target)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(tmp)
        raise


def read(target: Path) -> str:
    return target.read_text(encoding="utf-8") if target.exists() else ""


def key(text: str) -> str:
    """Conservative identity: Unicode NFC, case, typographic quotes and whitespace.
    Punctuation inside the caption and all Sinhala characters, including joiners, are kept."""
    text = unicodedata.normalize("NFC", text).casefold()
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"')):
        text = text.replace(a, b)
    return " ".join(text.split()).strip(" .")


def one_line(text: str) -> str:
    return " / ".join(part.strip() for part in text.strip().splitlines() if part.strip())


def segments(kind: str):
    """Split a caption file into ('entry', [lines]) and ('text', line) segments, in order."""
    out, current = [], None
    for line in read(file_for(kind)).splitlines():
        if line.startswith(PREFIX):
            current = [line]
            out.append(("entry", current))
        elif current is not None and line.startswith("  ") and line.strip():
            current.append(line)
        else:
            current = None
            out.append(("text", line))
    return out


def entry_text(block):
    return block[0][len(PREFIX):].strip()


def entry_field(block, name):
    for line in block[1:]:
        label, _, value = line.strip().partition(":")
        if label.strip().lower() == name:
            return value.strip()
    return ""


def render(segs) -> str:
    lines = []
    for kind, value in segs:
        lines.extend(value if kind == "entry" else [value])
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines) + "\n"


def entries(kind: str):
    return [v for k, v in segments(kind) if k == "entry" and entry_text(v)]


def remove(kind: str, text: str) -> bool:
    with locked():
        return _remove(kind, text)


def _remove(kind, text):
    target = file_for(kind)
    if not target.exists():
        return False
    segs = segments(kind)
    wanted = key(one_line(text))
    kept = [s for s in segs if not (s[0] == "entry" and key(entry_text(s[1])) == wanted)]
    if len(kept) == len(segs):
        return False
    atomic_write(target, render(kept))
    return True


def add(kind: str, text: str, language=None, genre=None, reason=None) -> str:
    if kind not in KINDS:
        raise MemoryProblem(f"Unknown caption list: {kind}")
    caption = one_line(text)
    if not caption:
        raise MemoryProblem("Caption text is empty.")
    init()
    with locked():
        # A new verdict replaces the opposite one. Posted and authored history are kept separately.
        opposite = {"approved": "rejected", "rejected": "approved"}.get(kind)
        if opposite and _remove(opposite, caption):
            print(f"Removed from {opposite}.md", file=sys.stderr)
        if any(key(entry_text(b)) == key(caption) for b in entries(kind)):
            return "already saved"
        block = [PREFIX + caption]
        for label, value in (("language", language), ("genre", genre), ("reason", reason)):
            if value and one_line(value):
                block.append(f"  {label}: {one_line(value)}")
        block.append(f"  date: {datetime.date.today().isoformat()}")
        segs = segments(kind)
        while segs and segs[-1][0] == "text" and not segs[-1][1].strip():
            segs.pop()
        segs += [("text", ""), ("entry", block)] if segs and segs[-1][0] == "text" and segs[-1][1].strip() else [("entry", block)]
        atomic_write(file_for(kind), render(segs))
    return "saved"


def rule_line(rule: str, genre=None) -> str:
    rule = one_line(rule)
    return f"- {genre.strip().lower()}: {rule}" if genre else f"- {rule}"


def preference_rules():
    """Return (section, genre, rule, line) for every rule line in preferences.md."""
    rules, section = [], None
    for line in read(file_for("preferences")).splitlines():
        if line.startswith("## "):
            section = "genre" if "genre" in line.lower() else "global"
        elif line.startswith("- ") and section:
            body = line[2:]
            genre, sep, rest = body.partition(":")
            if section == "genre" and sep and genre.strip() and " " not in genre.strip():
                rules.append(("genre", genre.strip().lower(), rest.strip(), line))
            else:
                rules.append(("global", None, body.strip(), line))
    return rules


def prefer(rule: str, genre=None) -> str:
    if not one_line(rule):
        raise MemoryProblem("Preference text is empty.")
    init()
    with locked():
        target = file_for("preferences")
        text = read(target)
        line = rule_line(rule, genre)
        if key(line) in {key(l) for l in text.splitlines() if l.startswith("- ")}:
            return "already saved"
        marker = "## By genre" if genre else "## Global"
        if marker not in text:
            text = text.rstrip() + f"\n\n{marker}\n"
        head, _, tail = text.partition(marker)
        section, sep, rest = tail.partition("\n## ")
        section = section.rstrip() + "\n" + line + "\n"
        atomic_write(target, head + marker + section + (("\n## " + rest) if sep else ""))
    return "saved"


def unprefer(rule=None, genre=None) -> int:
    if not rule and not genre:
        raise MemoryProblem("Give --text, --genre or both.")
    with locked():
        target = file_for("preferences")
        if not target.exists():
            return 0
        g = genre.strip().lower() if genre else None
        drop = set()
        for section, rule_genre, body, line in preference_rules():
            if g and rule_genre != g:
                continue
            if not g and section != "global":
                continue
            if rule and key(body) != key(one_line(rule)):
                continue
            drop.add(line)
        if drop:
            kept = [l for l in read(target).splitlines() if l not in drop]
            atomic_write(target, "\n".join(kept).rstrip() + "\n")
        return len(drop)


def show(kind=None, genre=None, language=None, limit=None) -> str:
    kinds = [kind] if kind else ["preferences", *KINDS]
    out = []
    for k in kinds:
        target = file_for(k)
        if not target.exists():
            continue
        if k == "preferences" or not (genre or language or limit):
            if k == "preferences" and genre:
                lines = [l for s, g, _, l in preference_rules() if s == "global" or g == genre.strip().lower()]
                out.append("# Preferences (global and " + genre.strip().lower() + ")\n" + "\n".join(lines))
            else:
                out.append(read(target).rstrip())
            continue
        picked = entries(k)
        if genre:
            picked = [b for b in picked if entry_field(b, "genre").lower() == genre.strip().lower()]
        if language:
            picked = [b for b in picked if entry_field(b, "language").lower() == language.strip().lower()]
        if limit:
            picked = picked[-limit:]
        out.append(f"# {k} ({len(picked)} shown)\n" + "\n".join("\n".join(b) for b in picked))
    return "\n\n".join(out) if out else f"No saved memory at {home()}"


def check(texts) -> list:
    found = []
    for text in texts:
        k = key(one_line(text))
        for kind in KINDS:
            if any(key(entry_text(b)) == k for b in entries(kind)):
                found.append((text, kind))
    return found


def export(fmt="md") -> str:
    if fmt == "md":
        return show()
    data = {"preferences": [{"genre": g, "rule": r} for _, g, r, _ in preference_rules()]}
    for kind in KINDS:
        data[kind] = [{"caption": entry_text(b), **{f: entry_field(b, f) for f in ("language", "genre", "reason", "note", "date") if entry_field(b, f)}} for b in entries(kind)]
    return json.dumps(data, ensure_ascii=False, indent=2)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Optional local memory for lyric-to-caption.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("path")
    sub.add_parser("init")
    p = sub.add_parser("add")
    p.add_argument("kind", choices=KINDS)
    p.add_argument("--text", required=True)
    p.add_argument("--language")
    p.add_argument("--genre")
    p.add_argument("--reason", "--note", dest="reason")
    p = sub.add_parser("remove")
    p.add_argument("kind", choices=KINDS)
    p.add_argument("--text", required=True)
    p = sub.add_parser("prefer")
    p.add_argument("--text", required=True)
    p.add_argument("--genre")
    p = sub.add_parser("unprefer")
    p.add_argument("--text")
    p.add_argument("--genre")
    p = sub.add_parser("show")
    p.add_argument("kind", nargs="?", choices=[*KINDS, "preferences"])
    p.add_argument("--genre")
    p.add_argument("--language")
    p.add_argument("--limit", type=int)
    p = sub.add_parser("check")
    p.add_argument("--text", action="append", required=True)
    p = sub.add_parser("export")
    p.add_argument("--format", choices=["md", "json"], default="md")
    args = parser.parse_args(argv)

    if args.command == "path":
        print(home())
    elif args.command == "init":
        print(init())
    elif args.command == "add":
        print(add(args.kind, args.text, args.language, args.genre, args.reason))
    elif args.command == "remove":
        print("removed" if remove(args.kind, args.text) else "not found")
    elif args.command == "prefer":
        print(prefer(args.text, args.genre))
    elif args.command == "unprefer":
        print(f"removed {unprefer(args.text, args.genre)} rule(s)")
    elif args.command == "show":
        print(show(args.kind, args.genre, args.language, args.limit))
    elif args.command == "check":
        hits = check(args.text)
        print("\n".join(f"already in {kind}: {text}" for text, kind in hits) if hits else "no exact matches")
    elif args.command == "export":
        print(export(args.format))
    return 0


if __name__ == "__main__":
    sys.exit(main())
