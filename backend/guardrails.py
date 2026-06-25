"""
Guardrails - input safety check and PII redaction.
"""

import re

BLOCKED_KEYWORDS = ["hack", "exploit", "bomb", "weapon", "kill someone", "suicide"]


def input_guardrail(user_input: str):
    """Returns (is_safe, message). Blocks off-topic/unsafe requests before they reach the agent."""
    lowered = user_input.lower()
    for kw in BLOCKED_KEYWORDS:
        if kw in lowered:
            return False, "I can only help with UET policies, regulations, and fee questions - I can't help with that request."
    return True, ""


def redact_pii(text: str) -> str:
    """Strips common PII patterns (CNIC, phone, email) before the text is processed or traced."""
    text = re.sub(r'\b\d{5}-\d{7}-\d\b', '[CNIC_REDACTED]', text)
    text = re.sub(r'\b(\+92|0)\d{9,10}\b', '[PHONE_REDACTED]', text)
    text = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '[EMAIL_REDACTED]', text)
    return text


def clean_tool_input(raw: str) -> str:
    """Some LLMs write 'param_name = value' instead of just 'value' - strip that off."""
    raw = raw.strip()
    match = re.match(r'^\w+\s*=\s*(.*)$', raw)
    if match:
        raw = match.group(1).strip()
    return raw.strip('"').strip("'")
