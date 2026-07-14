---
name: gemini-explain
description: Re-explain an existing answer through Gemini while preserving its technical depth, qualifications, and important details. Use only when the user explicitly invokes $gemini-explain; never infer activation from confusion, requests for simpler wording, or similar phrases.
---

# Gemini Explain

Use `agy` in headless mode to obtain a second-pass explanation from Gemini. Preserve Gemini's response rather than rewriting it in Codex's voice.

## Workflow

1. Confirm that the user explicitly invoked `$gemini-explain`. Do not activate or recommend this skill merely because the user seems confused.
2. Identify the explanation to rework:
   - Prefer content the user pasted or specifically identified.
   - Otherwise use the most recent assistant explanation that the invocation clearly refers to.
   - If the target is ambiguous, ask which explanation to use before sending anything.
3. Build a focused context packet with these string fields:
   - `original_request`: The request or question the explanation answered.
   - `explanation`: The complete target explanation. Do not summarize, compress, or paraphrase it first.
   - `user_feedback`: The user's stated difficulty or desired change, including the explicit invocation message when useful.
   - `supporting_context`: Only facts, definitions, code excerpts, or prior clarifications directly required to understand the explanation. Use an empty string when none is needed.
4. Remove unrelated conversation history before trimming the target explanation. Preserve substantive claims, caveats, equations, code, terminology, dependencies, uncertainty, and edge cases.
5. Review the packet before transmission. Never include system or developer instructions, hidden reasoning, skill text, tool logs, terminal output, unrelated files, personal documents, credentials, tokens, private keys, or other sensitive data. If required context appears sensitive and cannot safely be omitted, ask the user before sending it.
6. Resolve `<skill-dir>` as the directory containing this `SKILL.md`. Run `<skill-dir>/scripts/reexplain.py` with Python and pass the serialized JSON packet on standard input. Do not interpolate packet contents into a shell command. On a POSIX shell, a quoted heredoc with a fresh delimiter is acceptable:

   ```bash
   python3 "<skill-dir>/scripts/reexplain.py" <<'GEMINI_EXPLAIN_UNIQUE_DELIMITER'
   {"original_request":"...","explanation":"...","user_feedback":"...","supporting_context":"..."}
   GEMINI_EXPLAIN_UNIQUE_DELIMITER
   ```

   On Windows, invoke the same script with `py` and provide the JSON through standard input. If the user explicitly requests another available Gemini model, append `--model "<model name>"`.
7. On success, return the captured Markdown under the label `Gemini's re-explanation:`. Apart from that label, reproduce it verbatim: do not summarize, polish, critique, merge, or append a competing Codex explanation.
8. On failure, report the concise error. Do not silently substitute a Codex-generated explanation or a non-Gemini model.

## Gemini Contract

The wrapper instructs Gemini to preserve conceptual depth and scope while freely changing wording, structure, sequencing, examples, analogies, and mental models. It requires coverage of the source's same substantive claims, targets comparable length unless the user requests expansion, prevents new named internals or unsupported mechanisms, and preserves distinctions between conceptual models, specification semantics, and concrete implementations. Do not add extra style constraints unless the user explicitly requests them; Gemini's independent explanatory approach is the purpose of this skill.

Use `Gemini 3.5 Flash (Medium)` unless the user explicitly requests another available Gemini model.

## External Data Boundary

Explicit invocation authorizes sending the focused context packet to Gemini through the locally authenticated `agy` CLI. It does not authorize sending hidden context, unrelated conversation material, workspace contents, or secrets.
