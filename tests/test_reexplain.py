from __future__ import annotations

import importlib.util
import io
import json
from pathlib import Path
import subprocess
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skill" / "gemini-explain" / "scripts" / "reexplain.py"
SPEC = importlib.util.spec_from_file_location("gemini_explain_wrapper", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
WRAPPER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(WRAPPER)


def packet(**overrides: str) -> dict[str, str]:
    value = {
        "original_request": "Explain closures.",
        "explanation": "A closure retains access to bindings from its lexical environment.",
        "user_feedback": "Use a different mental model.",
        "supporting_context": "",
    }
    value.update(overrides)
    return value


class WrapperTests(unittest.TestCase):
    def test_prompt_contains_packet_and_length_guidance(self) -> None:
        value = packet()
        prompt = WRAPPER.build_prompt(value)
        self.assertIn(json.dumps(value, ensure_ascii=False, indent=2), prompt)
        self.assertIn("source explanation is approximately", prompt)
        self.assertIn("transformation task", prompt)

    def test_empty_explanation_is_rejected(self) -> None:
        with mock.patch.object(
            WRAPPER.sys,
            "stdin",
            io.StringIO(json.dumps(packet(explanation=""))),
        ):
            with self.assertRaisesRegex(ValueError, "must not be empty"):
                WRAPPER.load_packet()

    def test_non_gemini_model_is_rejected(self) -> None:
        with mock.patch.object(WRAPPER.shutil, "which", return_value="/usr/bin/agy"):
            with self.assertRaisesRegex(ValueError, "must name a Gemini model"):
                WRAPPER.run_agy("prompt", "Another Model", 30)

    def test_agy_invocation_is_shell_free_and_sandboxed(self) -> None:
        completed = subprocess.CompletedProcess(
            args=[], returncode=0, stdout="Gemini response\n", stderr=""
        )
        with (
            mock.patch.object(WRAPPER.shutil, "which", return_value="/usr/bin/agy"),
            mock.patch.object(WRAPPER.subprocess, "run", return_value=completed) as run,
        ):
            response = WRAPPER.run_agy("prompt", WRAPPER.DEFAULT_MODEL, 30)

        self.assertEqual(response, "Gemini response")
        command = run.call_args.args[0]
        self.assertIn("--sandbox", command)
        self.assertIn(WRAPPER.DEFAULT_MODEL, command)
        self.assertNotIn("shell", run.call_args.kwargs)

    def test_distributable_skill_has_no_absolute_user_paths(self) -> None:
        skill_root = ROOT / "skill" / "gemini-explain"
        content = "\n".join(
            path.read_text(encoding="utf-8")
            for path in skill_root.rglob("*")
            if path.is_file() and path.suffix in {".md", ".py", ".yaml"}
        )
        self.assertNotIn("/Users/", content)
        self.assertNotIn("C:\\Users\\", content)
        self.assertNotIn("/home/", content)


if __name__ == "__main__":
    unittest.main()
