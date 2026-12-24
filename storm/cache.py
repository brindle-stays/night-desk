"""The prompt cache: what was read a short time ago isn't counted again."""
import json

import clock

CACHE_LIVES = 300  # seconds, and again so long after each use


class Cache:
    """It knows a prompt again by its beginning, as far as a mark was set."""

    def __init__(self):
        self.until = {}

    def split(self, asked, count):
        """The input of a request: not cached, newly written, read from the cache."""
        system = asked["system"]
        if not isinstance(system, str):
            system = "".join(block["text"] for block in system)
        parts = [json.dumps(asked["tools"]) + system,
                 *(json.dumps(one) for one in asked["messages"])]
        sizes = [count(part) for part in parts]
        if "cache_control" not in asked:
            return sum(sizes), 0, 0, []
        now, key, keys, known = clock.now(), hash(asked["model"]), [], 0
        for number, part in enumerate(parts):
            key = hash((key, part))
            keys.append(key)
            if self.until.get(key, 0) > now:
                known = number + 1
        read = sum(sizes[:known])
        return 0, sum(sizes) - read, read, [keys[0], keys[-1]]

    def keep(self, keys):
        """A prompt is in the cache once the reply to it has begun."""
        for key in keys:
            self.until[key] = clock.now() + CACHE_LIVES
