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
    """Call DeepSeek to generate n stem hooks with psychology fields. Returns StemHook list."""
    client = _get_client()
    prompt = stem_hooks_prompt(product, format_, n)
    raw = _chat(client, prompt, temperature=1.0)

    # Strip markdown fences if model wrapped the JSON
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.MULTILINE)
    cleaned = re.sub(r"\s*```$", "", cleaned, flags=re.MULTILINE).strip()

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        # Fallback: parse as numbered list (old format) for resilience
        seen: dict[int, StemHook] = {}
        for line in raw.splitlines():
            line = line.strip()
            if not line:
                continue
            m = re.match(r"^(\d+)[.)]\s+(.+)$", line)
            if m:
                idx = int(m.group(1))
                if idx not in seen:
                    seen[idx] = StemHook(index=idx, text=m.group(2).strip())
        if not seen:
            raise ValueError(f"Could not parse stem hooks from response:\n{raw}")
        return [seen[i] for i in sorted(seen)]

    if not isinstance(data, list):
        raise ValueError(f"Expected JSON array, got {type(data).__name__}:\n{raw}")

    seen_json: dict[int, StemHook] = {}
    for item in data:
        idx = int(item.get("index", 0))
        if idx and idx not in seen_json:
            seen_json[idx] = StemHook(
                index=idx,
                text=item.get("stem", item.get("text", "")).strip(),
                life_force_driver=item.get("life_force_driver", ""),
                means_end_bridge=item.get("means_end_bridge", ""),
                inertia=item.get("inertia", ""),
            )

    if not seen_json:
        raise ValueError(f"Could not parse stem hooks from JSON:\n{raw}")

    return [seen_json[i] for i in sorted(seen_json)]


def expand_stem(
    product: str,
    format_: str,
    stem: str,
    life_force_driver: str = "",
    means_end_bridge: str = "",
    inertia: str = "",
) -> AdScript:
    """Expand a single stem hook into a full AdScript via DeepSeek."""
    client = _get_client()
    prompt = full_script_prompt(
        product, format_, stem,
        life_force_driver=life_force_driver,
        means_end_bridge=means_end_bridge,
        inertia=inertia,
    )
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
