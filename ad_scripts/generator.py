"""DeepSeek API client for generating stem hooks and full ad scripts."""

import json
import os
import re
from openai import OpenAI

from .models import AdScript, StemHook
from .prompts import full_script_prompt, stem_hooks_prompt


def _get_client() -> OpenAI:
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "DEEPSEEK_API_KEY environment variable is not set. "
            "Export it before running: export DEEPSEEK_API_KEY=your_key"
        )
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com")


def _chat(client: OpenAI, prompt: str, temperature: float = 1.0) -> str:
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
    )
    return response.choices[0].message.content.strip()


def generate_stems(product: str, format_: str, n: int = 20) -> list[StemHook]:
    """Call DeepSeek to generate n stem hooks. Returns parsed StemHook list."""
    client = _get_client()
    prompt = stem_hooks_prompt(product, format_, n)
    raw = _chat(client, prompt, temperature=1.0)

    seen: dict[int, StemHook] = {}
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        # Match "1. text" or "1) text"
        m = re.match(r"^(\d+)[.)]\s+(.+)$", line)
        if m:
            idx = int(m.group(1))
            if idx not in seen:  # keep first occurrence, discard repeats
                seen[idx] = StemHook(index=idx, text=m.group(2).strip())

    if not seen:
        raise ValueError(f"Could not parse stem hooks from response:\n{raw}")

    return [seen[i] for i in sorted(seen)]


def expand_stem(product: str, format_: str, stem: str) -> AdScript:
    """Expand a single stem hook into a full AdScript via DeepSeek."""
    client = _get_client()
    prompt = full_script_prompt(product, format_, stem)
    raw = _chat(client, prompt, temperature=1.0)

    # Strip markdown code fences if model wrapped output
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.MULTILINE)
    cleaned = re.sub(r"\s*```$", "", cleaned, flags=re.MULTILINE).strip()

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(f"Model returned invalid JSON:\n{raw}") from e

    required = {"hook", "body", "cta", "visual_notes"}
    missing = required - data.keys()
    if missing:
        raise ValueError(f"JSON response missing fields: {missing}")

    return AdScript(
        hook=data["hook"],
        body=data["body"],
        cta=data["cta"],
        visual_notes=data["visual_notes"],
        product=product,
        format=format_,
        stem=stem,
    )
