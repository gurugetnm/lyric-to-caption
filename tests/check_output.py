#!/usr/bin/env python3
"""Mechanical checks for one saved agent response to an eval prompt.

Usage:
    python3 tests/check_output.py EVAL_ID RESPONSE_FILE [PREVIOUS_RESPONSE_FILE]

Checks only what a script can verify: caption count, top picks, script per
caption, hashtags, emojis, links, word limits and exact repeats. It cannot
judge meaning, naturalness or originality.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SINHALA = re.compile("[඀-෿]")
LATIN = re.compile("[A-Za-z]")
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
ROMANIZED = re.compile(r"\b(mama|oya|oyage|mata|thama|nane|eka|api|amma|gedara|machan|hari|neda|nathi|nisa)\b", re.I)
CAPTION = re.compile(r"^\s*(\d+)[.)]\s+(.*\S)\s*$")
# A recommendation line: a short label (any language) followed only by caption numbers.
PICKS = re.compile(r"^\s*[*_#>\s]*(.{0,40}?)[*_\s]*[:\-–—·]?[*_\s]*(\d+(?:\s*(?:,|&|/|and|සහ)?\s*(?:and\s+)?\d+)*)\s*[*_.]*\s*$", re.I)


def strip_marks(text):
    return re.sub(r"^\*\*(.*)\*\*$", r"\1", text.strip())


def parse(text):
    """Return (captions, picks) where captions is a list of (number, text)."""
    captions, picks = [], None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = CAPTION.match(line)
        if m:
            captions.append((int(m.group(1)), strip_marks(m.group(2))))
            continue
        m = PICKS.match(line)
        if m and captions:
            picks = [int(n) for n in re.findall(r"\d+", m.group(2))]
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith(("#", "**", "```"))]
    if not captions and len(lines) == 1:
        captions = [(1, strip_marks(lines[0]))]  # a single caption may be unnumbered
    return captions, picks


def kind(text):
    si, la = bool(SINHALA.search(text)), bool(LATIN.search(text))
    return "mixed" if si and la else "si" if si else "en" if la else "?"


def key(text):
    """Conservative identity: NFC, case and whitespace only. Punctuation and Sinhala marks are kept."""
    text = unicodedata.normalize("NFC", text).casefold()
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return " ".join(text.split()).strip(" .")


def seed_captions(seed_text):
    return [l[len("- caption: "):] for l in seed_text.splitlines() if l.startswith("- caption: ")]


def evaluate(exp, text, previous_texts=(), seed=None):
    """Return (summary, errors) for one response against mechanical expectations."""
    captions, picks = parse(text)
    errors = []
    numbers = [n for n, _ in captions]
    # The first batch starts at 1. Later batches may continue the numbering.
    start = 1 if not previous_texts else (numbers[0] if numbers else 1)
    if numbers != list(range(start, start + len(numbers))):
        errors.append(f"numbering not continuous: {numbers}")
    count = exp.get("count")
    if count is not None and len(captions) != count:
        errors.append(f"expected {count} captions, got {len(captions)}")

    want = exp.get("picks")
    n = len(captions)
    if want == "auto":
        want = 0 if n <= 1 else 1 if n == 2 else 3
    if want == "none":
        if picks:
            errors.append(f"recommendations were asked to be omitted, got {picks}")
    elif isinstance(want, int):
        got = picks or []
        if want == 0 and got:
            errors.append(f"expected no recommendations for a single caption, got {got}")
        elif want and (len(set(got)) != want or len(got) != want):
            errors.append(f"expected {want} distinct recommendations, got {got or 'none'}")
        if got and not set(got) <= set(numbers):
            errors.append(f"recommendations {got} refer to captions that do not exist")

    counts = {}
    for num, line in captions:
        k = kind(line)
        counts[k] = counts.get(k, 0) + 1
        if exp.get("no_hashtags", True) and re.search(r"#\w", line):
            errors.append(f"{num}: hashtag")
        if exp.get("no_emoji") and EMOJI.search(line):
            errors.append(f"{num}: emoji")
        if re.search(r"https?://|www\.", line):
            errors.append(f"{num}: link")
        if exp.get("no_sinhala") and SINHALA.search(line):
            errors.append(f"{num}: Sinhala script where it was excluded")
        if exp.get("no_romanized_sinhala") and ROMANIZED.search(line):
            errors.append(f"{num}: possible romanized Sinhala: {ROMANIZED.search(line).group(0)}")
        if exp.get("no_latin") and LATIN.search(line):
            errors.append(f"{num}: Latin letters in Sinhala-only output")
        if "max_words" in exp and len(line.split()) > exp["max_words"]:
            errors.append(f"{num}: {len(line.split())} words > {exp['max_words']}")
    if "languages" in exp and counts != exp["languages"]:
        errors.append(f"language split {counts} != expected {exp['languages']}")

    seen = {}
    for num, line in captions:
        if key(line) in seen:
            errors.append(f"{num}: exact repeat of {seen[key(line)]}")
        seen[key(line)] = num
    if exp.get("no_overlap_with_previous"):
        earlier = {key(c) for t in previous_texts for _, c in parse(t)[0]}
        for num, line in captions:
            if key(line) in earlier:
                errors.append(f"{num}: repeats a caption from an earlier turn")
    if seed is not None:
        banned = {key(c) for c in seed_captions(seed)}
        for num, line in captions:
            if key(line) in banned:
                errors.append(f"{num}: repeats a saved caption exactly")

    summary = {"captions": n, "picks": picks, "split": counts}
    return summary, errors


def load_evals():
    return {e["id"]: e for e in json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))["evals"]}


def main(argv):
    if len(argv) not in (3, 4):
        sys.exit(__doc__)
    case = load_evals()[argv[1]]
    text = Path(argv[2]).read_text(encoding="utf-8")
    previous = [Path(argv[3]).read_text(encoding="utf-8")] if len(argv) == 4 else []
    seed_name = case["mechanical"].get("forbid_seed")
    seed = case.get("memory_seed", {}).get(seed_name) if seed_name else None
    summary, errors = evaluate(case["mechanical"], text, previous, seed)
    print(f"{argv[1]}: {summary['captions']} captions, picks {summary['picks']}, split {summary['split']}")
    for e in errors:
        print("   FAIL", e)
    print("   PASS" if not errors else f"   {len(errors)} failure(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
