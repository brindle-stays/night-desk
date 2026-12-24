"""One small question to Claude. There is no key in here and none in the repository."""
import sys

from anthropic import Anthropic, AnthropicError

try:
    reply = Anthropic().messages.create(
        model="claude-haiku-5-5", max_tokens=100,
        messages=[{"role": "user", "content": "Greet the night shift in one line."}])
except AnthropicError as problem:
    sys.exit(f"No key: {str(problem).split(':')[0]}")
print("Claude:", reply.content[0].text)
