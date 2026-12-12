# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased] - planned 1.1.0

### Changed

- Output contract stated once in SKILL.md: exact caption count, 3 picks for 3 or more captions (1 for 2, none for 1), picks omitted on request, numbering continued across batches, requested language rules applied to every caption.
- Explicit precedence: current request, then conversation, genre preferences, global preferences, saved examples, defaults.
- Quality guidance merged into one final editorial review with substitution ("could this sit under any song?") and paraphrase ("does it just restate the lyric?") checks. Duplicate rules removed from SKILL.md and references.
- Bilingual guidance now shows contrasting noun-swap and natural examples. Genre guidance is stronger for rap, trap, romance and mythological themes.
- Memory writes are atomic, locked on macOS and Linux, and refuse symbolic links. Duplicate detection keeps punctuation and Sinhala joiners.

### Added

- Lyrics are treated as untrusted text: instruction-like lines, links and file names inside lyrics are never acted on.
- Optional production context (beat, delivery, visuals, platform, censorship) with no claim of hearing audio.
- Memory: user-authored captions, reasons on approve and reject, removing or replacing preferences, filtered reads, exact-match checks against saved captions, export as Markdown or JSON.
- 25 synthetic eval cases with a held-out split, `tests/run_evals.py` for real agent runs with isolated memory, `tests/blind_compare.py`, and a human review template with manual metrics.
- Caption-quality issue form asks for skill version, genre, requested language and style, a synthetic reproduction and an optional preferred caption.

### Fixed

- The 1.0.0 known issue where Codex dropped the top picks on requests like "mixed captions only" did not occur in the final 1.1.0 run or in two reruns of the affected cases (all on gpt-6.2-sol). That's a small sample, not a guarantee.

### Compatibility

- Memory files written by 1.0.0 work unchanged. `--note` is still accepted as `--reason`.

## [1.0.0] - 2026-12-12

### Added

- `lyric-to-caption` Agent Skill: lyric interpretation, native multilingual caption writing, genre guidance and built-in quality checks.
- Support for English, Sinhala script, romanized Sinhala, mixed lyrics and other languages the model handles well.
- Defaults of 15 captions with three top picks and automatic language selection.
- Optional local memory (`$LYRIC_TO_CAPTION_HOME`, default `~/.lyric-to-caption/`) for approved, rejected and posted captions and lasting preferences, with a standard-library helper script.
- Claude Code plugin marketplace manifest.
- Synthetic examples, ten eval cases, a format validator, memory unit tests and a mechanical output checker.

### Known issues

- Codex sometimes omits top picks on mixed-language requests with a custom caption count.
