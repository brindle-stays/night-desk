"""What tokens cost, in dollars per million. Checked on 23 December 2026."""

PRICES = {
    "claude-sonnet-5-5": {"input": 2.00, "write": 2.50, "read": 0.10, "output": 10.00},
    "claude-sonnet-5-6": {"input": 2.00, "write": 2.50, "read": 0.10, "output": 10.00},
    "claude-opus-5-6": {"input": 4.00, "write": 5.00, "read": 0.20, "output": 20.00},
    # Haiku costs five times as much once a prompt is longer than 100,000 tokens.
    "claude-haiku-5-5": {"input": 0.10, "write": 0.125, "read": 0.01, "output": 0.50},
}


def cents(model, usage):
    """The price of one reply, from the four token counts it came back with."""
    price = PRICES[model]
    total = (
        usage["input_tokens"] * price["input"]
        + (usage["cache_creation_input_tokens"] or 0) * price["write"]
        + (usage["cache_read_input_tokens"] or 0) * price["read"]
        + usage["output_tokens"] * price["output"]
    )
    return total / 1_000_000 * 100


def tokens_in(usage):
    """All input tokens: `input_tokens` alone leaves out what the cache handled."""
    return (
        usage["input_tokens"]
        + (usage["cache_creation_input_tokens"] or 0)
        + (usage["cache_read_input_tokens"] or 0)
    )
