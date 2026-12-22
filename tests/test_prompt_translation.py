from __future__ import annotations

import pytest

from fooocus_qwen.llm import LlmError
from fooocus_qwen.prompting.translate import TRANSLATION_SYSTEM_PROMPT, translate_prompt


class FakeClient:
    def __init__(self, response: str):
        self.response = response
        self.calls = []

    def complete(self, system, user, **kwargs):
        self.calls.append((system, user, kwargs))
        return self.response


def test_translate_prompt_uses_strict_translation_request():
    client = FakeClient("A red fox sitting in a snowy forest.")

    result = translate_prompt(client, "Рыжая лиса сидит в заснеженном лесу.")

    assert result == "A red fox sitting in a snowy forest."
    assert client.calls == [(
        TRANSLATION_SYSTEM_PROMPT,
        "Рыжая лиса сидит в заснеженном лесу.",
        {"temperature": 0.0, "max_tokens": 2048},
    )]


def test_translate_prompt_rejects_empty_source():
    client = FakeClient("unused")

    with pytest.raises(ValueError, match="empty"):
        translate_prompt(client, "  ")

    assert client.calls == []


def test_translate_prompt_rejects_empty_model_response():
    client = FakeClient("  ")

    with pytest.raises(LlmError, match="empty translation"):
        translate_prompt(client, "Кот на крыше")


def test_translation_instruction_preserves_verbatim_image_text():
    assert "Preserve any text explicitly requested to appear verbatim" in TRANSLATION_SYSTEM_PROMPT
