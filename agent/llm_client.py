"""LLM provider abstraction with an offline MockLLM."""

from __future__ import annotations

import re
import time
import os
from typing import Optional

from core.config import GEMINI_API_KEY, OPENAI_API_KEY, LLM_PROVIDER


class BaseLLM:
    """Common interface for all language-model providers."""

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        raise NotImplementedError

    def generate_with_retry(self, system_prompt: str, user_prompt: str, retries: int = 2) -> str:
        """Retry transient provider failures without hiding the final error."""
        last_error: Optional[Exception] = None
        for attempt in range(retries + 1):
            try:
                return self.generate(system_prompt, user_prompt)
            except Exception as exc:
                last_error = exc
                if attempt < retries:
                    time.sleep(0.25 * (attempt + 1))
        if last_error:
            raise last_error
        raise RuntimeError("LLM generation failed.")


class MockLLM(BaseLLM):
    """Deterministic offline fixes for the seeded demo bugs."""

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        lowered = user_prompt.lower()
        if "pilotchat" in system_prompt.lower() or "company code context" in lowered:
            if "divide" in lowered or "zero" in lowered:
                answer = (
                    "The divide bug should check whether `b` is zero before division. "
                    "Raise `ValueError(\"cannot divide by zero\")` so callers receive a clear API error."
                )
            elif "average" in lowered:
                answer = (
                    "The average bug divides by `len(values) - 1`; an empty list is handled, "
                    "so the arithmetic mean should divide by `len(values)`."
                )
            elif "subtract" in lowered:
                answer = (
                    "The subtract bug has swapped operands: subtraction should return `a - b`, "
                    "not `b - a`."
                )
            else:
                answer = (
                    "PatchPilot found relevant company code. Review the cited source chunk, "
                    "trace it to the failing test, and keep the fix inside the smallest responsible function."
                )
            return answer
        if "def subtract(" in user_prompt:
            code = """def subtract(a: float, b: float) -> float:
    return a - b"""
        elif "def divide(" in user_prompt:
            code = """def divide(a: float, b: float) -> float:
    if b == 0:
        raise ValueError("cannot divide by zero")
    return a / b"""
        elif "def average(" in user_prompt:
            code = """def average(values: list[float]) -> float:
    if not values:
        raise ValueError("average requires at least one value")
    return sum(values) / len(values)"""
        else:
            code = "def __patchpilot_unknown__():\n    return None"
        return f"```python\n{code}\n```\n\nThe implementation now follows the test contract."


class GeminiLLM(BaseLLM):
    """Google Gemini provider."""

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        if not GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not configured.")
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)
        model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
        model = genai.GenerativeModel(model_name, system_instruction=system_prompt)
        return model.generate_content(user_prompt).text


class OpenAILLM(BaseLLM):
    """OpenAI provider."""

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        if not OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY is not configured.")
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY, timeout=30.0)
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return response.choices[0].message.content or ""


def get_llm(provider: Optional[str] = None) -> BaseLLM:
    """Construct the configured provider."""
    name = (provider or LLM_PROVIDER).strip().lower()
    if name == "gemini":
        return GeminiLLM()
    if name == "openai":
        return OpenAILLM()
    return MockLLM()


def parse_llm_response(response: str) -> tuple[Optional[str], str]:
    """Safely extract a fenced Python function and explanation."""
    match = re.search(r"```(?:python)?\s*\n?(.*?)```", response, re.DOTALL | re.IGNORECASE)
    if not match:
        return None, ""
    code = match.group(1).strip()
    explanation = re.sub(r"```(?:python)?\s*\n?.*?```", "", response, flags=re.DOTALL | re.IGNORECASE).strip()
    return code, explanation
