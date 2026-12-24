"""What does the note say that GitHub wrote for this run? Its signature stays hidden."""
import base64
import json
import os
import time
from pathlib import Path

note = Path(os.environ["ANTHROPIC_IDENTITY_TOKEN_FILE"]).read_text(encoding="utf-8")
middle = note.split(".")[1]
says = json.loads(base64.urlsafe_b64decode(middle + "=" * (-len(middle) % 4)))
print("- who asks:", says["sub"])
print("- made for:", says["aud"])
print("- good for:", round((says["exp"] - time.time()) / 60), "minutes")
