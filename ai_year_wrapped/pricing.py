"""Public API list-price estimators (for fun ROI calculations) and model normalization."""

from __future__ import annotations

import re

# Approximate public list prices in USD per 1M tokens: (input, output, cached_input)
PRICE_PER_MILLION: dict[str, tuple[float, float, float]] = {
    "opus": (15.0, 75.0, 1.5),
    "sonnet": (3.0, 15.0, 0.3),
    "haiku": (0.8, 4.0, 0.08),
    "fable": (5.0, 25.0, 0.5),
    "mythos": (15.0, 75.0, 1.5),
    "gpt-6": (5.0, 20.0, 0.5),
    "gpt-5": (2.5, 10.0, 0.25),
    "gpt-4": (2.5, 10.0, 1.25),
    "o3": (2.0, 8.0, 0.5),
    "o4": (1.1, 4.4, 0.28),
    "codex": (2.5, 10.0, 0.25),
    "gemini-4": (2.5, 12.0, 0.25),
    "gemini-3": (1.25, 10.0, 0.125),
    "gemini-2": (1.25, 5.0, 0.31),
    "flash": (0.3, 2.5, 0.03),
    "deepseek": (0.27, 1.1, 0.07),
    "qwen": (0.4, 1.2, 0.08),
    "kimi": (0.6, 2.5, 0.15),
    "glm": (0.5, 2.0, 0.1),
}

DEFAULT_PRICE = (2.5, 10.0, 0.25)

SUFFIX_RE = re.compile(
    r"(?:-(?:high|medium|low|xhigh|max|thinking|fast|preview|latest|202\d{5})|\[\d+[mk]\])$",
    re.IGNORECASE,
)


def normalize_model_name(raw: str | None) -> str | None:
    if not raw:
        return None
    name = raw.strip()
    if not name or name.startswith("<") or name.lower() in {"unknown", "none", "synthetic", "auto"}:
        return None
    if "/" in name:
        name = name.rsplit("/", 1)[-1]
    while True:
        cleaned = SUFFIX_RE.sub("", name)
        if cleaned == name:
            break
        name = cleaned
    return name or None


def detect_model_family(model: str) -> str:
    low = model.lower()
    if any(k in low for k in ("claude", "opus", "sonnet", "haiku", "fable", "mythos")):
        return "Claude"
    if any(k in low for k in ("gpt", "codex", "o1", "o3", "o4", "luna", "astra", "sol")):
        return "GPT"
    if any(k in low for k in ("gemini", "neon", "carbon", "argon", "hydrogen")):
        return "Gemini"
    if "deepseek" in low:
        return "DeepSeek"
    if "qwen" in low:
        return "Qwen"
    if "kimi" in low:
        return "Kimi"
    if "glm" in low:
        return "GLM"
    return "Other"


def estimate_cost_usd(model: str, input_tokens: int, output_tokens: int, cache_tokens: int) -> float:
    low = model.lower()
    in_p, out_p, cache_p = DEFAULT_PRICE
    for key, prices in PRICE_PER_MILLION.items():
        if key in low:
            in_p, out_p, cache_p = prices
            break
    cost = (input_tokens * in_p + output_tokens * out_p + cache_tokens * cache_p) / 1_000_000.0
    return round(cost, 2)
