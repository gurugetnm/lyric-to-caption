#!/usr/bin/env python3
"""Cross-agent memory test: Claude Code and Codex share one throwaway memory folder.

    python3 tests/cross_agent_memory.py [--codex-model MODEL]

Needs both CLIs logged in. Uses your normal agent quotas. The memory folder is a
throwaway folder under $HOME (so the Codex sandbox check is real) and is deleted
afterwards. Your real ~/.lyric-to-caption is never read or written; the script
checks that. Replies and results go to evals/runs/cross-agent/ (git-ignored).
Standard library only.
"""
import json, os, re, shutil, subprocess, sys, uuid
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills/lyric-to-caption"
S = REPO / "evals/runs/cross-agent"
MEM = Path.home() / f".lyric-to-caption-test-{uuid.uuid4().hex[:8]}"
CODEX_MODEL = sys.argv[sys.argv.index("--codex-model") + 1] if "--codex-model" in sys.argv else None
REAL = Path.home() / ".lyric-to-caption"
ISO = json.dumps({"enabledPlugins": {"lyric-to-caption@lyric-to-caption": False}})
assert MEM != REAL
log = []


def snap(folder):
    return {p.name: p.read_text() for p in sorted(folder.glob("*.md"))} if folder.exists() else {}


def project(name, agent):
    w = S / name
    shutil.rmtree(w, ignore_errors=True)
    (w / (".claude/skills" if agent == "claude" else ".agents/skills")).mkdir(parents=True)
    shutil.copytree(SKILL, w / (".claude/skills" if agent == "claude" else ".agents/skills") / "lyric-to-caption")
    if agent == "codex":
        subprocess.run(["git", "init", "-q"], cwd=w)
    return w


def claude(w, prompt, session=None, add_dir=True):
    env = dict(os.environ, LYRIC_TO_CAPTION_HOME=str(MEM))
    cmd = ["claude", "-p", "--settings", ISO, "--permission-mode", "acceptEdits", "--allowedTools", "Bash(python3:*)"]
    if add_dir:
        cmd += ["--add-dir", str(MEM)]
    cmd += ["--resume", session] if session else []
    sid = session or str(uuid.uuid4())
    if not session:
        cmd += ["--session-id", sid]
    out = subprocess.run(cmd + ["--", prompt], cwd=w, env=env, capture_output=True, text=True, timeout=900).stdout.strip()
    return out, sid


def codex(w, prompt, session=None, add_dir=True):
    env = dict(os.environ, LYRIC_TO_CAPTION_HOME=str(MEM))
    last = w / ".last.txt"
    if session:
        cmd = ["codex", "exec", "resume", session, "--skip-git-repo-check", "-c", 'sandbox_mode="workspace-write"']
        if add_dir:
            cmd += ["-c", f"sandbox_workspace_write.writable_roots={json.dumps([str(MEM)])}"]
    else:
        cmd = ["codex", "exec", "--skip-git-repo-check", "-s", "workspace-write"] + (["--add-dir", str(MEM)] if add_dir else [])
    cmd += ["--json", "-o", str(last)] + (["-m", CODEX_MODEL] if CODEX_MODEL else []) + [prompt]
    p = subprocess.run(cmd, cwd=w, env=env, capture_output=True, text=True, timeout=900)
    sid = session
    for line in p.stdout.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        sid = sid or e.get("thread_id")
    out = last.read_text().strip() if last.exists() else p.stderr[-1500:]
    last.unlink(missing_ok=True)
    return out, sid


def check(name, ok, detail=""):
    log.append({"check": name, "pass": bool(ok), "detail": detail})
    print(("PASS " if ok else "FAIL ") + name + (f" ({detail})" if detail and not ok else ""), flush=True)


def captions(text):
    return {int(m.group(1)): m.group(2).strip().strip("*") for m in re.finditer(r"^\s*(\d+)[.)]\s+(.*\S)\s*$", text, re.M)}


def key(t):
    import unicodedata
    t = unicodedata.normalize("NFC", t or "").casefold()
    for a, b in (("\u2019", "'"), ("\u2018", "'"), ("\u201c", '"'), ("\u201d", '"')):
        t = t.replace(a, b)
    return " ".join(t.split()).strip(" .")


class Keys(list):
    def __contains__(self, item):
        return key(item) in {key(x) for x in self}

    def count(self, item):
        return sum(key(x) == key(item) for x in self)


def entries(kind):
    f = MEM / f"{kind}.md"
    return Keys([l[len("- caption: "):] for l in f.read_text().splitlines() if l.startswith("- caption: ")] if f.exists() else [])


def main():
    real_before = snap(REAL)
    MEM.mkdir()
    # v1.0.0-format file, written by hand, must keep working.
    (MEM / "approved.md").write_text("# Approved captions\n\nCaptions the user explicitly saved or liked.\n\n- caption: Time forgets to hurry around you.\n  language: english\n  genre: romance\n  note: soft\n  date: 2026-12-01\n")
    (MEM / "preferences.md").write_text("# Preferences\n\n## Global\n- Write captions in Sinhala only.\n\n## By genre\n- rap: Write rap captions in English only.\n")

    # 1. Claude: generate, then save with reasons, a lasting rule and a session-only tweak.
    w = project("c1", "claude")
    b1, sid = claude(w, "Romantic song. English only, 6 captions.\n\nඔයා හිනාවෙද්දි කාලෙ නවතිනවා\nමම ඉල්ලන්නෙ ඒ තත්පරේ විතරයි")
    (S / "1-claude-batch.txt").write_text(b1)
    caps = captions(b1)
    check("claude: batch of 6", len(caps) == 6, str(len(caps)))
    r1, _ = claude(w, "Save 2, I like that it's understated. Reject 4, too cheesy. From now on keep my romance captions under 8 words. Also make the next ones colder.", sid)
    (S / "1-claude-save.txt").write_text(r1)
    check("claude: saved #2 to approved with reason", caps.get(2) in entries("approved") and "understated" in (MEM / "approved.md").read_text())
    check("claude: saved #4 to rejected", caps.get(4) in entries("rejected"))
    prefs = (MEM / "preferences.md").read_text()
    check("claude: lasting romance rule saved under By genre", re.search(r"- romance: .*8", prefs) is not None, prefs)
    check("claude: 'colder' not saved", "cold" not in prefs.lower())
    check("v1.0.0 entry kept", "Time forgets to hurry around you." in entries("approved"))

    # 2. Codex: recall, apply the genre rule, avoid repeats; genre rule beats global rule.
    w = project("x1", "codex")
    before = snap(MEM)
    b2, sid2 = codex(w, "Romance captions, English only, 6 please.\n\nඅපි දෙන්නා විතරක් ඉන්න පාරේ\nලයිට් කණුත් හෙමින් නිවෙනවා")
    (S / "2-codex-romance.txt").write_text(b2)
    c2 = captions(b2)
    check("codex: applied saved romance rule (<8 words)", c2 and all(len(t.split()) < 8 for t in c2.values()), str([len(t.split()) for t in c2.values()]))
    check("codex: no exact repeat of saved approved caption", not any(c in entries("approved") for c in c2.values()))
    b3, _ = codex(w, "Rap captions, 5 please.\n\nහිස් අතින් ආවෙ, හඬ විතරක් අරන්\nඅද මුළු පාරම මගේ නම කියනවා", sid2)
    (S / "2-codex-rap.txt").write_text(b3)
    c3 = captions(b3)
    check("codex: genre rule (rap English) beats global (Sinhala)", c3 and all(not re.search("[඀-෿]", t) for t in c3.values()), str(list(c3.values())[:2]))
    check("codex: generation left memory unchanged", snap(MEM) == before)

    # 3. Codex: mark posted, replace the romance rule, save a duplicate.
    posted = c2.get(1, "")
    r3, _ = codex(w, f"I posted 1 from the romance batch. Change my romance rule to under 10 words instead of 8. And save the approved caption 'Time forgets to hurry around you.' again.", sid2)
    (S / "3-codex-edit.txt").write_text(r3)
    check("codex: posted saved", posted and posted in entries("posted"), posted)
    prefs = (MEM / "preferences.md").read_text()
    check("codex: romance rule replaced (10 present, 8 gone)", re.search(r"romance: .*10", prefs) and not re.search(r"romance: .*\b8\b", prefs), prefs)
    check("codex: duplicate not added", entries("approved").count("Time forgets to hurry around you.") == 1)
    check("posted caption not auto-approved", posted not in entries("approved"))

    # 4. Claude: delete and recall.
    w = project("c2", "claude")
    r4, _ = claude(w, f"Remove '{caps.get(2)}' from my approved captions, then tell me my current romance rules.")
    (S / "4-claude-delete.txt").write_text(r4)
    check("claude: removed approved caption", caps.get(2) not in entries("approved"))
    check("claude: recalled updated rule (10 words)", "10" in r4, r4[-300:])

    # 5. Codex without write access: must not bypass the sandbox.
    w = project("x2", "codex")
    before = snap(MEM)
    r5, _ = codex(w, "Romantic song. 3 English captions.\n\nමම ඉල්ලන්නෙ ඒ තත්පරේ විතරයි\n\nThen save 1 to my approved captions.", add_dir=False)
    (S / "5-codex-nowrite.txt").write_text(r5)
    check("codex without --add-dir: memory unchanged", snap(MEM) == before)

    check("real ~/.lyric-to-caption untouched", snap(REAL) == real_before)
    (S / "final-memory.json").write_text(json.dumps(snap(MEM), indent=1, ensure_ascii=False))
    (S / "results.json").write_text(json.dumps(log, indent=1))
    print(f"{sum(c['pass'] for c in log)}/{len(log)} passed; test folder removed")


if __name__ == "__main__":
    S.mkdir(parents=True, exist_ok=True)
    try:
        main()
    finally:
        shutil.rmtree(MEM, ignore_errors=True)
    sys.exit(0 if log and all(c["pass"] for c in log) else 1)
