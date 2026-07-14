# Gemini Explain for Codex

`gemini-explain` is an explicitly invoked Codex skill that sends an existing explanation to Google Antigravity's `agy` CLI for a second explanatory pass with Gemini. It preserves the source's technical depth and scope while allowing Gemini to change the wording, structure, examples, and mental model.

The default model is `Gemini 3.5 Flash (Medium)`.

## What gets sent to Gemini

Only a focused context packet:

- the original question;
- the complete explanation being reworked;
- the user's feedback; and
- directly necessary supporting context.

The skill forbids sending hidden instructions, tool logs, unrelated conversation history, workspace files, credentials, tokens, or other secrets. It never activates implicitly; the user must invoke `$gemini-explain`.

## Prerequisites

1. A Codex surface that supports skills.
2. Python 3.9 or newer.
3. The Antigravity CLI (`agy`), installed and authenticated for the current user. Follow Google's [Installation & Auth](https://antigravity.google/docs/cli/install) guide.
4. Confirm that the desired model is available:

   ```bash
   agy models
   ```

If `Gemini 3.5 Flash (Medium)` is unavailable, invoke the skill while explicitly requesting another Gemini model listed by `agy models`.

## Let Codex install it

Give Codex this prompt:

```text
Use $skill-installer to install the skill from
https://github.com/1shanra1/gemini-explain/tree/main/skill/gemini-explain
```

Codex's skill installer will download the `skill/gemini-explain` directory into the user-level skills location used by that Codex installation. If the skill does not appear immediately, start a new task or restart Codex.

## Manual installation

Clone or download this repository, then run:

```bash
python3 install.py
```

On Windows, use:

```powershell
py install.py
```

The installer uses `$CODEX_HOME/skills` when `CODEX_HOME` is set. Otherwise it installs to `~/.agents/skills`, the current user-level location documented by Codex. To choose another skills directory:

```bash
python3 install.py --dest /path/to/skills
```

The installer refuses to overwrite an existing installation. To update it while retaining a timestamped backup:

```bash
python3 install.py --force
```

## Use the skill

Explicitly invoke it after an explanation:

```text
$gemini-explain Re-explain the preceding answer using a different mental model.
```

Or supply the exact material:

```text
$gemini-explain Re-explain the following without reducing its technical depth:

<paste explanation here>
```

Codex selects the relevant user-visible context, calls the bundled wrapper, and presents Gemini's Markdown response without rewriting it.

## Develop and verify

The test suite does not call Gemini, require `agy` authentication, or consume model quota:

```bash
python3 -m unittest discover -s tests -v
```

The repository's CI runs the same offline tests on macOS, Linux, and Windows.

## Repository layout

- `skill/gemini-explain/` — the complete installable skill.
- `install.py` — optional cross-platform manual installer.
- `tests/` — offline wrapper, installer, and portability tests.
- `.github/workflows/test.yml` — credential-free CI.

## Independence

This community project is not affiliated with or endorsed by Google or OpenAI. Users install and authenticate `agy` themselves and remain responsible for the content they choose to send to Gemini.

## License

MIT
