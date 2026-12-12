# Human caption review

Scripts can check counts, languages and formatting. Only a person can judge whether a caption is worth posting. Use this template for single batches and for blind comparisons. Keep filled-in reviews outside the repository unless every lyric in them is synthetic.

## Per caption

Give each caption one verdict:

| Verdict | Meaning |
| --- | --- |
| **would post** | Ready to post as is. |
| **like** | Good, but not quite the one I'd post. |
| **maybe** | Workable with an edit. |
| **dislike** | Wrong tone, generic, unnatural or off-meaning. |
| **cringe** | Embarrassing to post. |

If it helps, note which of these failed: relevance to the song, natural language, originality, genre feel, bilingual flow (mixed lines only).

## Per batch

- **Usable batch:** yes, if at least one caption is **would post** or **like**, the batch follows the requested format, and nothing in it is offensive or invents a story. Otherwise no.
- **Reject the whole batch:** yes or no, with a one-line reason ("all generic", "Sinhala feels translated").
- **Diversity:** different ideas / some repetition / mostly one idea.
- **Preferred alternative (optional):** a caption you'd rather post, in your own words.

## Record

```
case:        <eval id>
agent:       Claude Code | Codex | other
model:       <model name>
skill:       <version and commit>
config:      <plain install, plugin, flags>
mechanical:  PASS | FAIL (<which check>)
verdicts:    1 would post, 2 like, 3 maybe, ...
usable:      yes | no
rejected:    no | yes (<reason>)
diversity:   different ideas | some repetition | mostly one idea
notes:       <free text>
```

## Metrics

Count them by hand across a set of reviews. They describe one reviewer's taste on a set of prompts, so report them with that context.

| Metric | How to count |
| --- | --- |
| Usable batch rate | usable batches / batches reviewed |
| Caption acceptance rate | (would post + like) / captions reviewed |
| First-pass success rate | prompts where the first batch was usable without a revision / prompts |
| Blind preference win rate | wins for a version / comparisons with a preference. Record ties and "neither acceptable" separately, never as half-wins. |

## Blind comparison

1. Run the same cases with both versions, same agent and model:
   `python3 tests/run_evals.py --agent claude --skill <old skill folder> --out evals/runs/old`
   `python3 tests/run_evals.py --agent claude --out evals/runs/new`
2. Build anonymous pairs: `python3 tests/blind_compare.py evals/runs/old evals/runs/new --out evals/runs/blind`.
   Each case gets a `<case>.md` with batches **A** and **B** in random order. The key goes to `key.json`. Don't open it until you've finished.
3. For each case, write one of: **A**, **B**, **tie**, **neither acceptable**, with a reason.
4. Reveal with `python3 tests/blind_compare.py --reveal evals/runs/blind` after filling in `verdicts.json`.

A comparison shows what one reviewer preferred on these prompts. It doesn't prove a version is better in general, so don't claim more than that.
