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

## Before opening a pull request

```sh
python3 tests/validate_skill.py
python3 -m unittest discover -s tests
claude plugin validate .        # if you have Claude Code installed
```

If you changed writing instructions, run the relevant eval prompts through at least one agent with a throwaway memory folder and check them:

```sh
export LYRIC_TO_CAPTION_HOME="$(mktemp -d)"
# paste the eval prompt into your agent, save the reply to response.txt
python3 tests/check_output.py <eval-id> response.txt
```

`check_output.py` checks format only. In the PR, say which agent and model you used, paste a few outputs, and separate what the script verified from your own judgment of quality. Include both improvements and regressions.

## Style

- Write instructions as plain, direct sentences an agent can follow.
- Prefer one clear rule over three overlapping ones. If you add a rule, look for one to remove.
- Use Sinhala script for Sinhala examples unless the example is specifically about romanized input.

## Licensing

By contributing you agree that your contribution is licensed under the [MIT License](LICENSE). If you adapt material from another project, it must be compatibly licensed, and you must add its notice to [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
