"""The old and the new model, each with the settings that belong to it."""
import settings

OLD = {"MODEL": "claude-sonnet-5-5", "THINKING": {"type": "between_tools"},
       "EFFORT": None}
# Sonnet 5.6 has no between_tools. Little thinking is asked for with low effort.
NEW = {"MODEL": "claude-sonnet-5-6", "THINKING": {"type": "adaptive"}, "EFFORT": "low"}
NAMES = {"old": OLD, "new": NEW}


def use(name):
    """Model, thinking and effort change together, or not at all."""
    for setting, value in NAMES[name].items():
        setattr(settings, setting, value)
