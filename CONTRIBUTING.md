# Contributing

Thanks for helping improve Lyric to Caption. The project is deliberately small: Markdown instructions, synthetic examples and a few standard-library scripts. Please keep it that way.

## Ground rules

- **No real lyrics.** Use original lyrics you write yourself for examples, evals and issue reports. Quoting a published song, even a line, is not accepted.
- **No personal data.** Don't include your saved captions, account names, screenshots of posts, analytics or memory files.
- **No dependencies, servers, databases or external APIs.** Scripts must run on Python 3.9+ with the standard library only.
- **Keep SKILL.md short.** Put detail in `skills/lyric-to-caption/references/`, one level deep.
- **No invented metrics.** Don't claim performance numbers in docs or PRs unless the method and raw results are included.

## Good contributions

- Caption quality reports from native speakers, with a synthetic lyric, the output and what felt wrong.
- Guidance for a new language or genre, with synthetic good and bad examples.
- Fixes where the skill breaks an explicit instruction (count, language, length).
- New eval cases in `evals/evals.json`.
- Blind comparisons and compatibility reports for other agents or models.

### Adding a language

Add a short section to `references/languages.md`: script, register, address forms and what natural mixing looks like, with one or two synthetic contrasts. Don't add a separate file unless the section grows past a screen. Add at least one eval case, and say who checked the language (ideally a native speaker).

### Adding an eval case

Add an object to `evals/evals.json` with a unique `id`, `split` (`dev`, or `holdout` for cases that must not guide instruction changes), a synthetic `prompt`, `mechanical` expectations (see the `schema` at the top) and `human` notes for what a reader should check.

## Before opening a pull request

```sh
python3 tests/validate_skill.py
python3 -m unittest discover -s tests
claude plugin validate .        # if you have Claude Code installed
```

If you changed writing instructions, run the evals through at least one agent. Each case gets its own throwaway memory folder:

```sh
python3 tests/run_evals.py --agent claude --split dev --out evals/runs/mine
python3 tests/run_evals.py --agent codex --model <model> --split dev --out evals/runs/mine-codex
```

To compare against the previous version, run the old skill folder with `--skill`, then build anonymous pairs with `tests/blind_compare.py` and judge them with [evals/human-review.md](evals/human-review.md) before opening the key.

Scripts check format only. In the PR, say which agent, model and skill version you used, paste a few outputs, and keep what the scripts verified separate from your own judgment of quality. Report regressions and ties as well as improvements. Don't post batch results as proof that captions are "better". Say what you compared and who judged it.

### Reporting caption quality

Use the [caption quality issue](https://github.com/gurugetnm/lyric-to-caption/issues/new?template=caption-quality.yml). A synthetic reproduction prompt, the output and one sentence on what felt wrong are more useful than a long description.

## Style

- Write instructions as plain, direct sentences an agent can follow.
- Prefer one clear rule over three overlapping ones. If you add a rule, look for one to remove.
- Use Sinhala script for Sinhala examples unless the example is specifically about romanized input.

## Licensing

By contributing you agree that your contribution is licensed under the [MIT License](LICENSE). If you adapt material from another project, it must be compatibly licensed, and you must add its notice to [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
