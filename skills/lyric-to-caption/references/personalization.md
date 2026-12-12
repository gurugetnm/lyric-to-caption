# Personalization

Memory is optional. The skill works the same with no saved data.

## Where it lives

`$LYRIC_TO_CAPTION_HOME`, or `~/.lyric-to-caption/` when the variable is unset. It is outside any project and outside this repository, so Claude Code, Codex and other agents on the same machine share it.

| File | Holds |
| --- | --- |
| `preferences.md` | Lasting instructions under `## Global` and `## By genre`. |
| `approved.md` | Captions the user explicitly saved or liked. |
| `rejected.md` | Captions or patterns the user explicitly rejected, with the reason if given. |
| `posted.md` | Captions the user says they posted. Posting is not approval. |

All files are plain Markdown. Users can edit or delete them by hand. Deleting the folder resets memory.

## Reading

Before drafting, if the folder exists:

1. Read `preferences.md`. Apply `## Global` and the matching genre lines.
2. Skim `approved.md`, `posted.md` and `rejected.md` for the same genre or language. Learn from the traits (length, directness, register, how mixed lines switch). Never reuse the saved wording.
3. Current instructions override everything saved.

The helper prints a filtered view: `python3 scripts/memory.py show --genre trap` (run from the skill folder).

## Writing

Write only when the user explicitly asks. Resolve which caption a number refers to before saving, and save the exact text.

| User says | Action |
| --- | --- |
| "save 4", "I like 7", "love this one" | `memory.py add approved --text "..." --genre ... --language ...` |
| "reject 2, too poetic", "never this kind of line" | `memory.py add rejected --text "..." --note "too poetic"` |
| "I posted 3" | `memory.py add posted --text "..."` |
| "always keep rap captions short", "from now on no English slang" | `memory.py prefer --text "..." [--genre rap]` |
| "undo that", "I don't like 4 anymore" | `memory.py remove approved --text "..."` |

If the script can't run, edit the Markdown files directly in the same format.

Approving a caption removes it from `rejected.md` and vice versa. Posted history is kept separately.

## What not to save

- Session directions: "make it colder", "more English", "shorter" for this song.
- Your own top picks, captions the user ignored, or a request for more options.
- An opinion you inferred. Record the user's reason in their words, not your guess.
- A pattern from one song. Only promote a pattern to `preferences.md` when the user states it as lasting.
- Lyrics, account names, links, credentials or other personal data.

After saving, confirm in one short line, for example "Saved 4 to approved."

## Agent access

- **Claude Code** reads the folder freely and asks permission the first time it writes outside the project. To avoid the prompt, start with `claude --add-dir ~/.lyric-to-caption`.
- **Codex** can read it in the default sandbox but needs write access to save. Start with `codex --add-dir ~/.lyric-to-caption`, or add the folder to `sandbox_workspace_write.writable_roots` in `~/.codex/config.toml`.
- **Other agents:** any agent that can read and write local files can use the same folder.
