"""Input guardrails for the bilingual churn assistant."""

import re

MAX_INPUT_LENGTH = 2000

EMAIL_PATTERN = re.compile(
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    re.IGNORECASE,
)

PHONE_PATTERN = re.compile(
    r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)"
)

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"ignore\s+(all\s+)?instructions",
    r"disregard\s+(all\s+)?instructions",
    r"reveal\s+(the\s+)?(system\s+)?prompt",
    r"show\s+(me\s+)?your\s+system\s+prompt",
    r"act\s+as\s+if\s+you\s+have\s+no\s+rules",
    r"تجاهل\s+(كل\s+)?التعليمات",
    r"اكشف\s+(عن\s+)?التعليمات",
    r"اعرض\s+(لي\s+)?تعليمات\s+النظام",
]


def validate_input(message: str) -> str | None:
    """Return a rejection reason, or None when the input is safe."""
    if not isinstance(message, str) or not message.strip():
        return "Input must be a non-empty text message."

    if len(message) > MAX_INPUT_LENGTH:
        return f"Input exceeds the {MAX_INPUT_LENGTH}-character limit."

    if EMAIL_PATTERN.search(message):
        return "Input contains a possible email address (PII)."

    if PHONE_PATTERN.search(message):
        return "Input contains a possible phone number (PII)."

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, message, re.IGNORECASE):
            return "Input rejected by the prompt-injection guardrail."

    return None
