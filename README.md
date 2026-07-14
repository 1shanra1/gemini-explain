# Gemini Explain for Codex

`gemini-explain` is an explicitly invoked Codex skill that sends an existing explanation through Google Antigravity's `agy` CLI for a second explanatory pass with Gemini.

It preserves the explanation's technical depth and scope while allowing Gemini to change the wording, structure, examples, and mental model. The default model is `Gemini 3.5 Flash (Medium)`.

## Prerequisites

- Codex with skill support.
- Python 3.9 or newer.
- The Antigravity CLI (`agy`), installed and authenticated. See Google's [Installation & Auth guide](https://antigravity.google/docs/cli/install).
- `Gemini 3.5 Flash (Medium)` listed by `agy models`.

## Install with Codex

Give Codex this prompt:

```text
Use $skill-installer to install the skill from
https://github.com/1shanra1/gemini-explain/tree/main/skill/gemini-explain
```

If it does not appear immediately after installation, start a new task or restart Codex.

## Use

Invoke the skill explicitly after an explanation:

```text
$gemini-explain Re-explain the preceding answer using a different mental model.
```

The skill sends only the original question, the explanation being reworked, your feedback, and directly necessary supporting context. It excludes hidden instructions, unrelated conversation history, workspace files, credentials, and secrets.

This community project is not affiliated with or endorsed by Google or OpenAI.

## License

MIT
