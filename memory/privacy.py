import re


SECRET_PATTERNS = [
    # OpenAI-style API key, e.g. sk-xxxx
    (re.compile(r"sk-[A-Za-z0-9_\-]{10,}"), "[REDACTED_OPENAI_KEY]"),

    # GitHub personal access token, e.g. ghp_xxxx
    (re.compile(r"ghp_[A-Za-z0-9_]{10,}"), "[REDACTED_GITHUB_TOKEN]"),

    # password=..., password: ...
    (re.compile(r"(?i)(password\s*[:=]\s*)([^\s,;]+)"), r"\1[REDACTED_PASSWORD]"),

    # api_key=..., api-key=..., apiKey is not covered, but api_key/api-key are enough for this demo
    (re.compile(r"(?i)(api[_-]?key\s*[:=]\s*)([^\s,;]+)"), r"\1[REDACTED_API_KEY]"),

    # token=..., token: ...
    (re.compile(r"(?i)(token\s*[:=]\s*)([^\s,;]+)"), r"\1[REDACTED_TOKEN]"),
]


def redact_secrets(text: str) -> str:
    """
    Redact common secrets before storing memory on disk.
    """
    if not text:
        return text

    redacted = text
    for pattern, replacement in SECRET_PATTERNS:
        redacted = pattern.sub(replacement, redacted)

    return redacted