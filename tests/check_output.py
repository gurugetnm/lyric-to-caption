#!/usr/bin/env python3
"""Mechanical checks for one saved agent response to an eval prompt.

Usage:
    python3 tests/check_output.py EVAL_ID RESPONSE_FILE

Checks only what a script can verify: caption count, top picks, script per
language group, hashtags, emojis, links and word limits. It cannot judge
meaning, naturalness or originality.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SINHALA = re.compile("[඀-෿]")
LATIN = re.compile("[A-Za-z]")
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
ROMANIZED = re.compile(r"\b(mama|oya|oyage|mata|thama|nane|ne|eka|api|amma|gedara|machan|hari|neda)\b", re.I)


def parse(text):
    captions, picks, group = [], [], None
    for raw in text.splitlines():
        line = raw.strip()
        heading = re.fullmatch(r"(?:\*\*|#+\s*)?(English|Sinhala|Mixed)[^*]*?(?:\*\*)?:?", line, re.I)
        if heading:
            group = heading.group(1).lower()
            continue
        m = re.match(r"\*{0,2}(?:Top picks|හොඳම[^*:]*)\*{0,2}\s*[:—-]?\s*\*{0,2}(.*)", line, re.I)
        if m:
            picks = [int(n) for n in re.findall(r"\d+", m.group(1))]
            continue
        m = re.match(r"(\d+)[.)]\s+(.*)", line)
        if m:
            captions.append((int(m.group(1)), m.group(2).strip(), group))
    return captions, picks


def kind(text):
    si, la = bool(SINHALA.search(text)), bool(LATIN.search(text))
    return "mixed" if si and la else "si" if si else "en" if la else "?"


def main(eval_id, path):
    evals = {e["id"]: e for e in json.loads((ROOT / "evals/evals.json").read_text())["evals"]}
    exp = evals[eval_id]["mechanical"]
    captions, picks = parse(Path(path).read_text(encoding="utf-8"))
    errors = []
    numbers = [n for n, _, _ in captions]
    if numbers != list(range(1, len(numbers) + 1)):
        errors.append(f"numbering not continuous: {numbers}")
    if "count" in exp and len(captions) != exp["count"]:
        errors.append(f"expected {exp['count']} captions, got {len(captions)}")
    if "picks" in exp and (len(set(picks)) != exp["picks"] or not set(picks) <= set(numbers)):
        errors.append(f"expected {exp['picks']} valid top picks, got {picks}")
    counts = {}
    for n, text, _ in captions:
        k = kind(text)
        counts[k] = counts.get(k, 0) + 1
        if exp.get("no_hashtags") and re.search(r"#\w", text):
            errors.append(f"{n}: hashtag")
        if exp.get("no_emoji") and EMOJI.search(text):
            errors.append(f"{n}: emoji")
        if re.search(r"https?://", text):
            errors.append(f"{n}: link")
        if exp.get("no_sinhala") and SINHALA.search(text):
            errors.append(f"{n}: Sinhala script in English-only output")
        if exp.get("no_romanized_sinhala") and ROMANIZED.search(text):
            errors.append(f"{n}: possible romanized Sinhala: {ROMANIZED.search(text).group(0)}")
        if exp.get("no_latin") and LATIN.search(text):
            errors.append(f"{n}: Latin script in Sinhala-only output")
        if "max_words" in exp and len(text.split()) > exp["max_words"]:
            errors.append(f"{n}: {len(text.split())} words > {exp['max_words']}")
    if "languages" in exp and counts != exp["languages"]:
        errors.append(f"language split {counts} != expected {exp['languages']}")
    seen = {}
    for n, text, _ in captions:
        key = re.sub(r"[\W_]+", "", text.casefold())
        if key in seen:
            errors.append(f"{n}: exact duplicate of {seen[key]}")
        seen[key] = n
    print(f"{eval_id}: {len(captions)} captions, picks {picks}, split {counts}")
    for e in errors:
        print("   FAIL", e)
    print("   PASS" if not errors else f"   {len(errors)} failure(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
