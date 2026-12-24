"""Write the page of one home: the facts of the database, and words around them."""
from making.wording import some_day, some_text

NAMES = {"Getting in": "Getting in", "Rooms": "Rooms", "Heating": "Heating",
         "Power": "Power", "Car": "Car"}


def manual_page(home, topics, village, dice):
    """The five things every manual says, the rules, and what else there is."""
    facts, rules, fault = _facts(home["manual"])
    first = [_section(name, facts[name], topics["always"][name], topics, dice)
             for name in NAMES]
    numbered = [_rule(rule, topics, dice) for rule in rules]
    others = [_other(topic, topics, dice) for topic in topics["sometimes"]
              if _has(home, topic, dice)]
    others += _village(home, village, topics, dice)
    dice.shuffle(others)
    half = len(others) // 2
    parts = first + others[:half] + numbered + others[half:]
    parts.append(f"## Known faults\n{fault[0].upper()}{fault[1:]}")
    head = (f"# {home['name']}, {home['town']}\n\nOwner: {home['owner_name']}\n"
            f"Valid from: {some_day(dice)}")
    return "\n\n".join([head, *parts]) + "\n"


def _facts(manual):
    """Take the manual of the database apart, line by line."""
    lines = dict(line.split(": ", 1) for line in manual.splitlines() if ": " in line
                 and not line.startswith("HR-"))
    lines["Rooms"] = "S" + lines["Rooms"][1:]
    rules = [line for line in manual.splitlines() if line.startswith("HR-")]
    return lines, rules, lines["Known faults"]


def _section(head, fact, parts, topics, dice):
    return f"## {head}\n{fact} {some_text(parts, topics['slots'], dice)}".rstrip()


def _rule(line, topics, dice):
    """A rule keeps its number and its sentence. The heading says what it is about."""
    number, rule = line.split(" ", 1)
    kind = "Visitors"
    for word, name in (("Quiet", "Quiet hours"), ("Leave", "Leaving"),
                       ("No dogs", "Dogs no"), ("Up to two dogs", "Dogs yes")):
        kind = name if rule.startswith(word) else kind
    more = some_text([topics["rules"][kind]], topics["slots"], dice)
    if rule.startswith("No parties"):
        kind = "Parties"
    head = "Dogs" if kind.startswith("Dogs") else kind
    return f"## {number} {head}\n{rule} {more}".rstrip()


def _has(home, topic, dice):
    fits = topic.get("when", "") in home["says"]
    return fits and dice.random() < topic["share"]


def _other(topic, topics, dice):
    text = some_text(topic["parts"], topics["slots"], dice)
    return f"## {dice.choice(topic['heads'])}\n{text}"


def _village(home, village, topics, dice):
    """Some words are known only in the village. The owner's sheet explains them."""
    word = village["coast" if "sea view" in home["says"] else "inland"]
    if dice.random() > 0.5:
        return []
    text = some_text([word["home"]], topics["slots"], dice)
    return [f"## {dice.choice(word['head'])}\n{text}"]
