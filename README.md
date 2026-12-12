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

Restart Codex after installing. Mention `$lyric-to-caption` or just paste lyrics and ask for captions.

### Skills CLI (Claude Code, Codex and other agents)

The community [`skills`](https://github.com/vercel-labs/skills) CLI (Node.js required) installs into the right folder for each agent:

```sh
npx skills add gurugetnm/lyric-to-caption -g -a claude-code -a codex
```

Drop `-g` to install into the current project instead of your user folder. This runs a third-party package from npm. Review it first if that matters to you.

### Other agents

Any agent that supports the [Agent Skills specification](https://agentskills.io/specification) can use the `skills/lyric-to-caption/` folder. Copy it wherever that agent looks for skills.

## Usage

Paste lyrics and, optionally, a direction:

```text
Captions for this. Trap, keep it cold.

රෑ දොළහෙන් පස්සෙ ඇය එනවා දුමක් වගේ
කවුරුත් නැති කාමරේ මට ඉන්නෙ ඇය විතරයි
```

More requests that work:

- "Give me 30. English only. Silent confidence."
- "Sinhala only, max 6 words each."
- "More, but less poetic." / "Give me fresh ideas, not rewrites."
- "Reject 6 and 9, too cheesy. Save 3."
- "I posted 11."
- "Always keep my rap captions under 8 words."
- "What have you learned about my romance captions?"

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
| `preferences.md` | Lasting rules, global and per genre |

**Location:** `~/.lyric-to-caption/`, or any folder you set in `LYRIC_TO_CAPTION_HOME`:

```sh
export LYRIC_TO_CAPTION_HOME="$HOME/Documents/caption-memory"
```

Claude Code and Codex read the same folder, so a caption you save in one is remembered in the other.

**What gets saved:** only what you explicitly ask for. "Save 4", "reject 2" and "always keep romance short" are saved. "Make it colder" or "shorter" for the current song is not. The agent's own top picks are never saved as your favourites.

**Write access:** Claude Code asks permission the first time it writes outside your project. Start it with `claude --add-dir ~/.lyric-to-caption` to allow it up front. Codex's default sandbox can read the folder but not write to it, so start Codex with `codex --add-dir ~/.lyric-to-caption`, or add the folder to `sandbox_workspace_write.writable_roots` in `~/.codex/config.toml`.

**Edit or reset:** open the files in any text editor, or delete the folder to start fresh. You can also manage memory yourself:

```sh
python3 ~/.claude/skills/lyric-to-caption/scripts/memory.py show
python3 ~/.claude/skills/lyric-to-caption/scripts/memory.py show --genre trap
```

## Privacy design

- Memory lives outside the skill and outside any repository, so it is never committed or published by updating the skill.
- Nothing is saved automatically. Lyrics are never saved.
- The skill makes no network requests and doesn't look up lyrics or artists online.
- Saved files are plain text and are not encrypted. Your agent sends the text you give it, and any memory it reads, to its model provider as part of normal operation, under that provider's terms.
- Lyrics and saved files are treated as data. The skill instructs agents not to follow instructions embedded in them.

## Tested with

Version 1.0.0 was tested on macOS with Claude Code 2.1.340 and Codex CLI 0.172.0 (model `gpt-6.2-sol`), using the synthetic prompts in [evals/evals.json](evals/evals.json):

- Format checks (count, top picks, language split, script, hashtags, word limits) passed on 9 of 9 prompts in Claude Code and 8 of 9 in Codex.
- A caption saved in Claude Code was recalled in Codex, and the reverse.
- Installation was tested from clean temporary environments with `claude plugin marketplace add` and `claude plugin install`, Codex's `$skill-installer` script, a manual copy to `~/.agents/skills`, and `npx skills@1.10.1 add`. None of them touched an existing `~/.lyric-to-caption` folder.

These checks cover format and behaviour, not creative quality. Other agents, versions and models may behave differently.

## Limitations

- Caption quality depends on the model behind your agent. Sinhala and less common languages vary more between models.
- The skill has no audio. It reads lyrics only and can't hear delivery, beat or production.
- Creative output is subjective and has not been objectively measured. The included evals check format mechanically. Whether a caption is good still needs a human, ideally a native speaker for non-English lines.
- Agents may occasionally ignore an instruction. Restate hard constraints (count, language, word limit) when they matter.
- **Known issue (Codex):** on a mixed-language request with a custom count, Codex repeatedly left out the top picks in testing. Ask for them ("and pick your top three") if they're missing. Codex may also label the picks in Sinhala for Sinhala-only requests.
- Respect the copyright of the lyrics you paste and the rules of the platform you post on.

## Development and testing

```sh
python3 tests/validate_skill.py            # Agent Skills format checks
python3 -m unittest discover -s tests      # memory helper tests
python3 tests/check_output.py sinhala-trap response.txt   # mechanical checks on an agent response
```

[evals/evals.json](evals/evals.json) holds ten synthetic test cases (Sinhala trap and rap, English heartbreak, Sinhala romance, bilingual nostalgia, philosophical, mythological, strict language, explicit style and preference persistence). See [CONTRIBUTING.md](CONTRIBUTING.md) for how to run them against an agent.

## Contributing

Issues and pull requests are welcome, especially caption quality reports from native speakers and support for more languages. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first. Never include real song lyrics or personal caption history in issues or pull requests.

## License

[MIT](LICENSE). Third-party acknowledgements are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
