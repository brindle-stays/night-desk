"""Write the rule sheet of one owner: what holds in all of their homes."""
from making.wording import some_day, some_text


def village_words(sheets, dice):
    """One word for the homes by the sea, one for the others."""
    return {
        where: dice.choice([w for w in sheets["village_words"] if w["when"] == where])
        for where in ("coast", "inland")
    }


def owner_sheet(owner, sheets, slots, village, dice):
    slots = slots | sheets["slots"]
    names = dice.sample(list(sheets["rules"]), k=dice.randint(6, 8))
    rules = [(name, some_text(sheets["rules"][name], slots, dice)) for name in names]
    for word in village.values():
        place = dice.randint(0, len(rules))
        rules.insert(place, (word["word"], some_text([word["sheet"]], slots, dice)))
    first = 980 + 20 * owner["id"]  # Ruth: OR-1021 to OR-1029
    head = (f"# House rules of {owner['name']}\n\nOwner: {owner['name']}\n"
            f"Valid from: {some_day(dice)}")
    opening = dice.choice(sheets["opening"]).format(owner=owner["name"])
    parts = [f"## OR-{number} {name}\n{text}"
             for number, (name, text) in enumerate(rules, start=first)]
    return "\n\n".join([head, opening, *parts]) + "\n"
