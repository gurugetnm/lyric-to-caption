#!/usr/bin/env python3
"""Build anonymous A/B caption batches from two eval runs, and reveal the result later.

Build:   python3 tests/blind_compare.py RUN_DIR_1 RUN_DIR_2 --out evals/runs/blind [--seed N]
Reveal:  python3 tests/blind_compare.py --reveal evals/runs/blind

Building writes one <case>.md per case with batches A and B in random order,
key.json (which run is A), and an empty verdicts.json to fill in with
"A", "B", "tie" or "neither". Mechanical results stay out of the review files
so they don't bias the reader. Standard library only.
"""
import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from check_output import load_evals  # noqa: E402


def build(run1, run2, out, seed):
    rng = random.Random(seed)
    out.mkdir(parents=True, exist_ok=True)
    cases = load_evals()
    key, verdicts = {}, {}
    for case_id, case in cases.items():
        files = [Path(run1) / f"{case_id}.txt", Path(run2) / f"{case_id}.txt"]
        if not all(f.exists() for f in files):
            continue
        order = [0, 1]
        rng.shuffle(order)
        key[case_id] = {"A": str(files[order[0]].parent), "B": str(files[order[1]].parent)}
        verdicts[case_id] = {"choice": "", "reason": ""}
        prompt = case["prompt"] if not case.get("turns") else case["prompt"] + "\n\n(then) " + "\n(then) ".join(case["turns"])
        body = [f"# {case_id}", "", "## Prompt", "", "```", prompt, "```", ""]
        for label, index in (("A", order[0]), ("B", order[1])):
            body += [f"## Batch {label}", "", files[index].read_text(encoding="utf-8").strip(), ""]
        (out / f"{case_id}.md").write_text("\n".join(body), encoding="utf-8")
    (out / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    (out / "verdicts.json").write_text(json.dumps(verdicts, indent=1), encoding="utf-8")
    print(f"{len(key)} cases written to {out}. Fill in verdicts.json before opening key.json.")


def reveal(folder):
    key = json.loads((folder / "key.json").read_text(encoding="utf-8"))
    verdicts = json.loads((folder / "verdicts.json").read_text(encoding="utf-8"))
    tally = {}
    for case_id, v in verdicts.items():
        choice = v.get("choice", "").strip().lower()
        if choice in ("a", "b"):
            winner = key[case_id][choice.upper()]
        elif choice in ("tie", "neither"):
            winner = choice
        else:
            winner = "not reviewed"
        tally[winner] = tally.get(winner, 0) + 1
        print(f"{case_id}: {choice or '-'} -> {winner}  {v.get('reason', '')}")
    print("\nTotals:")
    for name, n in sorted(tally.items(), key=lambda x: -x[1]):
        print(f"  {n:3d}  {name}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--reveal")
    args = ap.parse_args()
    if args.reveal:
        reveal(Path(args.reveal))
    elif len(args.runs) == 2 and args.out:
        build(args.runs[0], args.runs[1], Path(args.out), args.seed)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
