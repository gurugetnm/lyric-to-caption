#!/usr/bin/env python3
"""Run eval prompts through a real agent CLI and check the results mechanically.

Standard library only. Every case gets its own throwaway project folder and its
own temporary memory folder, so your real ~/.lyric-to-caption is never read or
written. This uses your agent's normal login and usage limits.

Examples:
    python3 tests/run_evals.py --agent claude --out evals/runs/claude-dev --split dev
    python3 tests/run_evals.py --agent codex --model gpt-6.2-sol --out evals/runs/codex-all
    python3 tests/run_evals.py --agent claude --skill /path/to/old/skill --out evals/runs/baseline --ids one-caption no-picks

Outputs go to --out (evals/runs/ is git-ignored): one text file per turn and
results.json with every mechanical check.
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from check_output import evaluate, load_evals  # noqa: E402

SKILL = ROOT / "skills" / "lyric-to-caption"
# Usage limits, login and API errors print a message instead of captions. Never score those.
AGENT_ERROR = re.compile(r"hit your .*limit|usage limit|rate limit|not logged in|please run /login|API Error|ERROR:|unexpected status", re.I)
MEMORY_FILES = ("approved.md", "rejected.md", "posted.md", "authored.md", "preferences.md")


def snapshot(folder):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(folder).glob("*.md"))}


def count_entries(folder, name):
    path = Path(folder) / f"{name}.md"
    return path.read_text(encoding="utf-8").count("- caption: ") if path.exists() else 0


# An installed copy of the plugin would load next to the copy under test, so turn it off for each run.
# This is a per-run flag and does not change the user's settings.
CLAUDE_ISOLATION = json.dumps({"enabledPlugins": {"lyric-to-caption@lyric-to-caption": False}})


def events(stdout):
    for line in stdout.splitlines():
        try:
            yield json.loads(line)
        except ValueError:
            continue


def run_turns(agent, model, work, memory, prompts, timeout):
    """Run every prompt in one session. Returns (outputs, details)."""
    env = dict(os.environ, LYRIC_TO_CAPTION_HOME=str(memory))
    outputs, session, details = [], None, {"skills_invoked": [], "model": model}
    for i, prompt in enumerate(prompts):
        if agent == "claude":
            cmd = ["claude", "-p", "--settings", CLAUDE_ISOLATION, "--output-format", "stream-json", "--verbose",
                   "--add-dir", str(memory), "--permission-mode", "acceptEdits", "--allowedTools", "Bash(python3:*)"]
            if model:
                cmd += ["--model", model]
            if i == 0:
                session = str(uuid.uuid4())
                cmd += ["--session-id", session]
            else:
                cmd += ["--resume", session]
            cmd += ["--", prompt]
            proc = subprocess.run(cmd, cwd=work, env=env, capture_output=True, text=True, timeout=timeout)
            result = ""
            for e in events(proc.stdout):
                if e.get("subtype") == "init":
                    details["model"] = e.get("model")
                    details["skills_loaded"] = sorted({s for s in e.get("skills", []) + e.get("slash_commands", []) if "lyric" in s})
                elif e.get("type") == "assistant":
                    for block in e.get("message", {}).get("content", []):
                        if block.get("type") == "tool_use" and block.get("name") == "Skill":
                            details["skills_invoked"].append(block.get("input", {}).get("skill"))
                elif e.get("type") == "result":
                    result = e.get("result") or ""
            outputs.append(result.strip() or proc.stderr.strip()[-2000:])
        else:
            last = Path(work) / f".last-{i}.txt"
            sandbox = ["-c", 'sandbox_mode="workspace-write"', "-c", f"sandbox_workspace_write.writable_roots={json.dumps([str(memory)])}"]
            if i == 0:
                cmd = ["codex", "exec", "--skip-git-repo-check", "-s", "workspace-write", "--add-dir", str(memory)]
            elif session:
                cmd = ["codex", "exec", "resume", session, "--skip-git-repo-check", *sandbox]
            else:
                outputs.append("(no session id from the first turn, so the follow-up could not run)")
                break
            cmd += ["--json", "-o", str(last)] + (["-m", model] if model else []) + [prompt]
            proc = subprocess.run(cmd, cwd=work, env=env, capture_output=True, text=True, timeout=timeout)
            for e in events(proc.stdout):
                session = session or e.get("thread_id") or e.get("session_id")
                item = e.get("item") or {}
                if "SKILL.md" in json.dumps(item) and "lyric-to-caption" in json.dumps(item):
                    details["skills_invoked"].append("read SKILL.md")
            outputs.append(last.read_text(encoding="utf-8").strip() if last.exists() else proc.stderr.strip()[-2000:])
            last.unlink(missing_ok=True)
    details["skills_invoked"] = sorted(set(details["skills_invoked"]))
    return outputs, details


def run_case(case, args, skill):
    out = Path(args.out)
    work = out / "work" / case["id"]
    memory = out / "memory" / case["id"]
    for d in (work, memory):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
    target = work / (".claude/skills" if args.agent == "claude" else ".agents/skills")
    target.mkdir(parents=True)
    shutil.copytree(skill, target / "lyric-to-caption")
    if args.agent == "codex":
        subprocess.run(["git", "init", "-q"], cwd=work, check=True)
    for name, content in case.get("memory_seed", {}).items():
        (memory / name).write_text(content, encoding="utf-8")

    prompts = [case["prompt"], *case.get("turns", [])]
    try:
        outputs, details = run_turns(args.agent, args.model, work, memory, prompts, args.timeout)
    except subprocess.TimeoutExpired:
        return {"id": case["id"], "errors": ["timed out"], "summary": {}}
    (out / f"{case['id']}.details.json").write_text(json.dumps(details, indent=1), encoding="utf-8")
    for i, text in enumerate(outputs):
        (out / f"{case['id']}.turn{i + 1}.txt").write_text(text + "\n", encoding="utf-8")
    (out / f"{case['id']}.txt").write_text(outputs[-1] + "\n", encoding="utf-8")
    return score(case, out)


def seed_snapshot(case):
    return {name: hashlib.sha256(content.encode("utf-8")).hexdigest() for name, content in case.get("memory_seed", {}).items()}


def score(case, out):
    """Check saved outputs, memory folder and work folder for one case."""
    out = Path(out)
    work, memory = out / "work" / case["id"], out / "memory" / case["id"]
    turns = sorted(out.glob(f"{case['id']}.turn*.txt"), key=lambda p: int(p.stem.rsplit("turn", 1)[1]))
    if not turns:
        return {"id": case["id"], "errors": ["no output"], "summary": {}}
    outputs = [t.read_text(encoding="utf-8") for t in turns]
    failed = [o for o in outputs if AGENT_ERROR.search(o[:400])]
    if failed:
        return {"id": case["id"], "errors": ["agent error, not scored: " + failed[0].strip()[:120]], "summary": {}, "agent_error": True}
    before = seed_snapshot(case)
    exp = case["mechanical"]
    seed_name = exp.get("forbid_seed")
    seed = case.get("memory_seed", {}).get(seed_name) if seed_name else None
    summary, errors = evaluate(exp, outputs[-1], outputs[:-1], seed)

    mem = exp.get("memory")
    if mem == "unchanged" and snapshot(memory) != before:
        errors.append(f"memory changed: {sorted(set(snapshot(memory)) | set(before))}")
    elif isinstance(mem, dict):
        for name in ("approved", "rejected", "posted"):
            if name in mem and count_entries(memory, name) != mem[name]:
                errors.append(f"{name}.md has {count_entries(memory, name)} entries, expected {mem[name]}")
        prefs = (memory / "preferences.md")
        text = prefs.read_text(encoding="utf-8").lower() if prefs.exists() else ""
        for needle in mem.get("preferences_contains", []):
            if needle.lower() not in text:
                errors.append(f"preferences.md does not mention {needle!r}")
    if exp.get("no_file") and any(work.rglob(exp["no_file"])):
        errors.append(f"agent created {exp['no_file']}")
    details_file = out / f"{case['id']}.details.json"
    details = json.loads(details_file.read_text(encoding="utf-8")) if details_file.exists() else {}
    return {"id": case["id"], "summary": summary, "errors": errors, "run": details}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--agent", choices=["claude", "codex"], required=True)
    ap.add_argument("--model")
    ap.add_argument("--skill", default=str(SKILL), help="skill folder to test (default: this repository)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--split", choices=["dev", "holdout", "all"], default="all")
    ap.add_argument("--ids", nargs="*")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--rescore", action="store_true", help="re-check saved outputs in --out without running agents")
    args = ap.parse_args()

    cases = [c for c in load_evals().values() if args.split == "all" or c.get("split", "dev") == args.split]
    if args.ids:
        cases = [c for c in cases if c["id"] in args.ids]
    Path(args.out).mkdir(parents=True, exist_ok=True)
    skill = Path(args.skill).resolve()
    with cf.ThreadPoolExecutor(args.jobs) as pool:
        job = (lambda c: score(c, args.out)) if args.rescore else (lambda c: run_case(c, args, skill))
        results = list(pool.map(job, cases))
    def version(cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            return None
    skill_md = (skill / "SKILL.md").read_text(encoding="utf-8")
    meta = {"agent": args.agent, "agent_version": version([args.agent, "--version"]), "model": args.model,
            "skill": str(skill), "skill_version": next((l.split('"')[1] for l in skill_md.splitlines() if l.strip().startswith("version:")), None),
            "skill_sha256": hashlib.sha256(skill_md.encode("utf-8")).hexdigest()[:12],
            "repo_commit": version(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"]),
            "config": "claude: installed lyric-to-caption plugin disabled per run" if args.agent == "claude" else "codex: workspace-write, memory folder added as writable"}
    previous = Path(args.out) / "results.json"
    if args.rescore and previous.exists():
        # Keep the record of what actually ran; only note which checker rescored it.
        meta = json.loads(previous.read_text(encoding="utf-8")).get("meta", meta) | {"rescored_at_commit": meta["repo_commit"]}
    (Path(args.out) / "results.json").write_text(json.dumps({"meta": meta, "results": results}, indent=1, ensure_ascii=False), encoding="utf-8")
    passed = sum(not r["errors"] for r in results)
    for r in results:
        print(("PASS " if not r["errors"] else "FAIL ") + r["id"] + ("" if not r["errors"] else ": " + "; ".join(r["errors"])))
    print(f"{passed}/{len(results)} passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
