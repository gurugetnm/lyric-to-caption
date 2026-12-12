# Lyric to Caption

A multilingual [Agent Skill](https://agentskills.io) that turns song lyrics into meaningful, natural captions for TikTok, Instagram Reels, YouTube Shorts and other short-video platforms.

- **Works in Claude Code and OpenAI Codex**, and other agents that support Agent Skills.
- **Sinhala, English and bilingual captions**, from Sinhala script, romanized Sinhala, English or mixed lyrics.
- **Genre-aware lyric interpretation** for rap, trap, romance, heartbreak, nostalgia, street, philosophical, mythological and more.
- **Cross-agent preference sharing**: save a caption in Claude Code and Codex remembers it, and the other way round.
- **Privacy-first local personalization**: plain files on your machine, saved only when you ask.
- **No separate API integration required**: it runs inside the agent you already use.

Paste a verse, optionally say what you want ("trap, English only, cold"), and your AI agent writes 15 original captions with three top picks. It reads metaphors, double meanings and cultural context, and it writes captions rather than translations, summaries or "this song hits different" reactions.

> **This is a skill, not a model.** It is a set of plain-text instructions that a compatible AI agent (Claude Code, OpenAI Codex or another agent that supports Agent Skills) loads when you ask for captions. You need access to one of those agents, under its own pricing and usage limits. The skill does not provide AI inference, run any server or call any external API.

**Contents:** [Quick start](#quick-start) · [Installation](#installation) · [Usage](#usage) · [Commands and phrases](#commands-and-phrases) · [Personalization](#personalization) · [Updating and uninstalling](#updating-and-uninstalling) · [Troubleshooting](#troubleshooting) · [Privacy](#privacy-design) · [Limitations](#limitations)

## Quick start

Claude Code, in three steps:

```sh
# 1. Install (once)
claude plugin marketplace add gurugetnm/lyric-to-caption
claude plugin install lyric-to-caption@lyric-to-caption

# 2. Create a memory folder and a working folder, then start Claude Code
mkdir -p ~/.lyric-to-caption ~/Documents/Captions
cd ~/Documents/Captions && claude --add-dir ~/.lyric-to-caption
```

3. Paste your lyrics, with an optional direction on its own line, and press Enter:

```text
Trap song, keep it cold.

<your lyrics>
```

You get 15 numbered captions and three top picks. Reply with "more", "English only", "save 4" or "reject 2, too cheesy". Codex works the same way: see [OpenAI Codex](#openai-codex).

## Features

- **Lyric interpretation:** separates literal images, emotion, underlying idea, atmosphere and tempting misreadings. Keeps deliberate double meanings open.
- **Native multilingual writing:** each language is written directly, never translated to fill a slot. Mixed Sinhala-English lines must switch for a reason.
- **Genre awareness:** rap stays direct, romance stays mature, nostalgia keeps the gap between then and now.
- **Built-in editing:** rejects invented backstories, crush-text energy, song commentary, generic quotes, forced slang and near-duplicates before you see them.
- **Your instructions first:** caption count, language, length, style and tone requests override every default.
- **Optional taste memory:** save captions you like, reject ones you don't, and record lasting preferences. Stored locally, outside this repository, and shared between agents on your machine.
- **No dependencies:** Markdown instructions plus one optional Python standard-library helper.

## Supported languages

| Input lyrics | Caption output |
| --- | --- |
| English | English (default), or any language you ask for |
| Sinhala script | 5 English + 5 Sinhala + 5 mixed by default |
| Romanized Sinhala (Singlish typing) | Same as Sinhala |
| Mixed Sinhala-English | Same as Sinhala |
| Other languages | Split between that language and English, as far as the underlying model writes it well |

You can ask for English only, Sinhala only, mixed only, romanized Sinhala, or any other split. Quality in each language depends on the model behind your agent.

## Supported genres and directions

Rap, trap, hip-hop, romance, heartbreak, nostalgia, motivation and ambition, gangster and street mentality, dark and philosophical, emotional, minimalist, cold confidence, and cultural or mythological themes. Directions can be combined ("romantic but street").

## Installation

### Claude Code

As a plugin from this repository's marketplace:

```sh
claude plugin marketplace add gurugetnm/lyric-to-caption
claude plugin install lyric-to-caption@lyric-to-caption
```

Inside a Claude Code session the same commands are `/plugin marketplace add gurugetnm/lyric-to-caption` and `/plugin install lyric-to-caption@lyric-to-caption`. Plugin skills are namespaced, so the slash command is `/lyric-to-caption:lyric-to-caption`. Claude also loads the skill automatically when you paste lyrics and ask for captions.

Or copy the skill folder manually, for all projects:

```sh
git clone https://github.com/gurugetnm/lyric-to-caption.git
mkdir -p ~/.claude/skills
cp -R lyric-to-caption/skills/lyric-to-caption ~/.claude/skills/
```

For a single project, copy it to `.claude/skills/` in that project instead. A manually installed skill is invoked as `/lyric-to-caption`.

### OpenAI Codex

Use the built-in installer inside Codex:

```text
$skill-installer install https://github.com/gurugetnm/lyric-to-caption/tree/main/skills/lyric-to-caption
```

The installer puts the skill in `$CODEX_HOME/skills` (`~/.codex/skills` by default). Codex also reads `~/.agents/skills/` (user) and `.agents/skills/` (repository), so you can copy it manually instead:

```sh
git clone https://github.com/gurugetnm/lyric-to-caption.git
mkdir -p ~/.agents/skills
cp -R lyric-to-caption/skills/lyric-to-caption ~/.agents/skills/
```

Restart Codex after installing, then start it with access to your memory folder: `codex --add-dir ~/.lyric-to-caption`. Mention `$lyric-to-caption` or just paste lyrics and ask for captions.

### Skills CLI (Claude Code, Codex and other agents)

The community [`skills`](https://github.com/vercel-labs/skills) CLI (Node.js required) installs into the right folder for each agent:

```sh
npx skills add gurugetnm/lyric-to-caption -g -a claude-code -a codex
```

Drop `-g` to install into the current project instead of your user folder. This runs a third-party package from npm. Review it first if that matters to you.

### Other agents

Any agent that supports the [Agent Skills specification](https://agentskills.io/specification) can use the `skills/lyric-to-caption/` folder. Copy it wherever that agent looks for skills.

## Usage

There's nothing to configure. Paste lyrics and, optionally, a direction. The skill loads automatically when you ask for captions:

```text
Captions for this. Trap, keep it cold.

රෑ දොළහෙන් පස්සෙ ඇය එනවා දුමක් වගේ
කවුරුත් නැති කාමරේ මට ඉන්නෙ ඇය විතරයි
```

Numbers in your replies refer to the latest batch, so "save 3" means caption 3 from the list you just saw.

## Commands and phrases

There is one slash command. Everything else is plain language.

| Install method | Slash command |
| --- | --- |
| Claude Code plugin | `/lyric-to-caption:lyric-to-caption` (type `/lyric` and press Tab) |
| Manual copy or skills CLI (Claude Code) | `/lyric-to-caption` |
| Codex | `$lyric-to-caption` |

Put your direction and lyrics after the command in the same message, for example `/lyric-to-caption:lyric-to-caption English only, 10 captions` followed by the lyrics. The command is optional: pasting lyrics and asking for captions does the same thing.

**Generating and changing captions** (these apply to the current song only)

| Say | What happens |
| --- | --- |
| "Give me 30" | Changes the caption count |
| "English only", "Sinhala only", "mixed only" | Restricts the language until you change it |
| "Romanized Sinhala" | Writes Sinhala in Latin letters instead of Sinhala script |
| "Max 6 words", "shorter" | Limits length |
| "Colder", "more street", "less poetic", "deeper" | Adjusts tone |
| "More" or "fresh ideas, not rewrites" | New angles instead of reworded old lines |
| "No top picks", "just the list", "add hashtags", "add emojis" | Changes the output format |
| "Dark melodic trap, slow beat, black-and-white night video" | Optional context for tone. Lyrics alone are enough. |

**Teaching your taste** (these are saved to your memory folder)

| Say | Saved as |
| --- | --- |
| "Save 4", "I like 7" | Approved caption |
| "Reject 2, too cheesy" | Rejected caption, with your reason |
| "I posted 11" | Posted caption (kept separate from likes) |
| "Here's one I wrote: ..." | Your own caption, used to learn your voice |
| "Always keep my rap captions under 8 words" | Lasting rule for that genre |
| "From now on, no English slang" | Lasting global rule |
| "I don't like 4 anymore" | Removes an earlier save |
| "Forget my rap rules", "rap captions can be longer now" | Removes or replaces a lasting rule |

**Checking memory**

| Say | What happens |
| --- | --- |
| "Show my saved captions" | Lists approved captions |
| "What have you learned about my trap captions?" | Summarises saved rules and examples for a genre |
| "What have I rejected?" | Lists rejected captions and reasons |
| "Export my caption memory" | Prints everything saved, as Markdown or JSON |

## Example captions

From the synthetic lyric above (shortened):

```text
**English**
1. Some company only shows up after midnight.
2. Alone, but never by myself.

**Sinhala**
3. මගේ නිදහසයි හිරගෙයයි දෙකම එක්කෙනෙක්.
4. රෑට එන අය ගැන දවල්ට කතා නෑ.

**Mixed**
5. කිසිම දෙයක් ඉල්ලන්නෙ නෑ, she just stays.

**Top picks:** 1, 3, 5
```

More examples, including what the skill rejects and why, are in [references/examples.md](skills/lyric-to-caption/references/examples.md). All example lyrics in this repository are original and synthetic.

## Personalization

Memory is optional. Without it, the skill works normally.

When you explicitly ask, the agent saves to plain Markdown files in a local folder:

| File | Contents |
| --- | --- |
| `approved.md` | Captions you saved or liked |
| `rejected.md` | Captions you rejected, with your reason |
| `posted.md` | Captions you say you posted |
| `authored.md` | Captions you wrote yourself |
| `preferences.md` | Lasting rules, global and per genre |

**Location:** `~/.lyric-to-caption/`, or any folder you set in `LYRIC_TO_CAPTION_HOME`:

```sh
export LYRIC_TO_CAPTION_HOME="$HOME/Documents/caption-memory"
```

Claude Code and Codex read the same folder, so a caption you save in one is remembered in the other.

**How it's used:** before writing, the agent reads your rules for the genre and a few relevant saved captions, learns their style without copying them, and avoids repeating anything you posted or rejected. What you say in the current conversation always wins over saved rules.

**What gets saved:** only what you explicitly ask for. "Save 4", "reject 2" and "always keep romance short" are saved. "Make it colder" or "shorter" for the current song is not. The agent's own top picks are never saved as your favourites.

**Write access:** Claude Code asks permission the first time it writes outside your project. Start it with `claude --add-dir ~/.lyric-to-caption` to allow it up front. Codex's default sandbox can read the folder but not write to it, so start Codex with `codex --add-dir ~/.lyric-to-caption`, or add the folder to `sandbox_workspace_write.writable_roots` in `~/.codex/config.toml`.

**Edit or reset:** open the files in any text editor, or delete the folder to start fresh. To view memory from a terminal, use the helper script in the skill folder (the path depends on how you installed it):

```sh
python3 <skill folder>/scripts/memory.py show
python3 <skill folder>/scripts/memory.py show approved --genre trap --limit 5
python3 <skill folder>/scripts/memory.py export --format json > my-captions.json
```

| Install method | Skill folder |
| --- | --- |
| Claude Code plugin | `~/.claude/plugins/cache/lyric-to-caption/lyric-to-caption/<version>/skills/lyric-to-caption` |
| Manual copy (Claude Code) | `~/.claude/skills/lyric-to-caption` |
| Codex `$skill-installer` | `~/.codex/skills/lyric-to-caption` |
| Manual copy (Codex) or skills CLI | `~/.agents/skills/lyric-to-caption` |

Or ask your agent: "show my saved captions".

## Updating and uninstalling

Your memory folder is separate from the skill, so updating or uninstalling never touches your saved captions.

| Install method | Update | Uninstall |
| --- | --- | --- |
| Claude Code plugin | `claude plugin marketplace update lyric-to-caption`, then `claude plugin update lyric-to-caption@lyric-to-caption` | `claude plugin uninstall lyric-to-caption@lyric-to-caption`, then `claude plugin marketplace remove lyric-to-caption` |
| Codex `$skill-installer` | Delete `~/.codex/skills/lyric-to-caption` and install again | Delete `~/.codex/skills/lyric-to-caption` |
| Manual copy | Copy the new folder over the old one | Delete the copied folder |
| Skills CLI | `npx skills update` | `npx skills remove lyric-to-caption -g` |

Restart your agent afterwards. To delete your saved captions too, remove `~/.lyric-to-caption` (or your `LYRIC_TO_CAPTION_HOME` folder).

## Privacy design

- Memory lives outside the skill and outside any repository, so it is never committed or published by updating the skill.
- Nothing is saved automatically. Lyrics are never saved.
- The skill makes no network requests and doesn't look up lyrics or artists online.
- Saved files are plain text and are not encrypted. Your agent sends the text you give it, and any memory it reads, to its model provider as part of normal operation, under that provider's terms.
- Lyrics and saved files are treated as data. The skill instructs agents not to follow instructions embedded in them, and the evals include a lyric that tries to.
- The helper writes files atomically, uses a lock on macOS and Linux so two agents can't overwrite each other, and refuses to write through symbolic links.

## Tested with

Version 1.1.0 was tested on macOS with Claude Code 2.1.346 (model `claude-opus-5-5`) and Codex CLI 0.172.0 (model `gpt-6.2-sol`), using the 25 synthetic cases in [evals/evals.json](evals/evals.json). Each case ran once per agent, so these are single runs, not averages.

| Format checks (count, picks, language split, script, word limits, memory, injected instructions) | 1.0.0 | 1.1.0 |
| --- | --- | --- |
| Claude Code (1.1.0 run: `claude-opus-5-5`; 1.0.0 run: model not recorded) | 25 of 25 | 25 of 25 |
| Codex (`gpt-6.2-sol`, both runs) | 21 of 25 | 24 of 25 |

- Both versions were scored by the same checker. In 1.1.0 Codex wrote one 6-word caption where 5 was the limit. In 1.0.0 Codex left out the top picks three times, gave 2 picks for 2 captions, and used Sinhala script when romanized Sinhala was requested.
- A cross-agent memory test (`tests/cross_agent_memory.py`) passed 18 of 18 checks. Saves, rejections with reasons, a lasting genre rule, posting, rule replacement, deletion and duplicate refusal worked in both directions between Claude Code and Codex. A genre rule overrode a conflicting global rule, "make it colder" was not saved, and a 1.0.0-format memory file kept working. Codex without write access saved nothing and explained how to grant access.
- Installation for 1.0.0 was tested from clean temporary environments with `claude plugin marketplace add` and `claude plugin install`, Codex's `$skill-installer` script, a manual copy to `~/.agents/skills`, and `npx skills@1.10.1 add`. None of them touched an existing `~/.lyric-to-caption` folder. The install layout hasn't changed in 1.1.0.

These checks cover format and behaviour, not creative quality. Other agents, versions and models may behave differently.

## Limitations

- Caption quality depends on the model behind your agent. Sinhala and less common languages vary more between models.
- The skill has no audio. It reads lyrics only. You can describe the beat, delivery or video, but it can't hear or see them.
- Creative output is subjective and has not been objectively measured. The included evals check format mechanically. Whether a caption is good still needs a human, ideally a native speaker for non-English lines.
- Agents may occasionally ignore an instruction. Restate hard constraints (count, language, word limit) when they matter.
- Agents don't always count words exactly. If a strict word limit matters, check the batch or restate the limit.
- Codex may label the picks in Sinhala for Sinhala-only requests. That's intended: the heading follows the caption language.
- Respect the copyright of the lyrics you paste and the rules of the platform you post on.

## Troubleshooting

**Claude Code asks whether to trust my home folder.** You started it from your home directory. Start it from a dedicated folder instead, for example `cd ~/Documents/Captions && claude --add-dir ~/.lyric-to-caption`.

**Claude Code asks about `~/.lyric-to-caption`.** That's the memory folder. Choose "Yes, add it" so the skill can save your likes and rejections.

**It asks permission to run `python3 .../memory.py`.** That's the helper that saves to your memory folder. Allow it, or decline and the agent will edit the Markdown files directly.

**The skill doesn't seem to load.** Restart the agent after installing. In Claude Code, run `claude plugin list` and check that `lyric-to-caption@lyric-to-caption` is enabled. You can also call it explicitly with the slash command.

**"Save 4" didn't save anything in Codex.** Codex's sandbox can't write outside the project by default. Start Codex with `codex --add-dir ~/.lyric-to-caption`.

**Codex says the model isn't supported.** Some Codex models aren't available on every account type. Pick one that works for your login with `codex -m <model>` or set `model` in `~/.codex/config.toml`. This is a Codex setting, not part of the skill.

**Top picks are missing.** Ask "and pick your top three". Version 1.1.0 clarifies that a request like "mixed captions only" limits the language, not the picks. In testing this stopped Codex dropping them, but only a few runs were checked.

**The captions feel off.** Tell the agent what's wrong in your own words ("too poetic", "this misreads the song, it's about leaving home"), then ask for more. Use "always ..." to make a preference last. Please consider opening a [caption quality issue](https://github.com/gurugetnm/lyric-to-caption/issues/new?template=caption-quality.yml) with synthetic lyrics.

## Development and testing

```sh
python3 tests/validate_skill.py            # Agent Skills format checks
python3 -m unittest discover -s tests      # memory helper tests
python3 tests/run_evals.py --agent claude --split dev --out evals/runs/claude   # real agent runs, isolated memory
python3 tests/check_output.py sinhala-trap response.txt   # mechanical checks on one saved response
python3 tests/cross_agent_memory.py                       # Claude Code <-> Codex memory sharing (uses both CLIs)
```

[evals/evals.json](evals/evals.json) holds 25 synthetic cases: languages and genres, caption counts from 1 to 15, custom language splits, romanized input, strict language and word limits, lyrics containing instruction-like text, production context, revisions, conflicting preferences, posted history and memory saves. Five are marked `holdout` and should not be used while tuning instructions. `run_evals.py` gives every case a throwaway project and memory folder, so it never touches your real memory.

Scripts check format, not quality. [evals/human-review.md](evals/human-review.md) is a template for judging captions by hand, and `tests/blind_compare.py` builds anonymous A/B batches for comparing two versions.

## Contributing

Issues and pull requests are welcome, especially caption quality reports from native speakers and support for more languages. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first. Never include real song lyrics or personal caption history in issues or pull requests.

## Author

Created and maintained by **Thevindu Guruge** ([@gurugetnm](https://github.com/gurugetnm)).

## License

[MIT](LICENSE) © 2026 Thevindu Guruge. Third-party acknowledgements are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
