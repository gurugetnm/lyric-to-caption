# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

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
