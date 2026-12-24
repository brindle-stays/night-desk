# What the Night Desk writes down

**Always: the numbers.** For every step its name, start, length and result. For a model call also
the model, the tokens, the stop reason and the request ID. For a case the booking and the owner.
`record.py` has the list. A new field stays out until somebody decides.

**Only with a reason and an end date: the words.** The guest's message and the desk's answer, for one
case, normally for 14 days. Who keeps them writes down why. Run `python record.py clean` every night:
it deletes what is past its date.

**Never:** door codes, card numbers, keys. Not in a log line, not in a trace, not in an error text.

**How we find a fault without words:** booking → case → steps. The step that failed or took too long,
its stop reason and its request ID are enough to look further.

**How we prove an answer:** with its source, the booking or the line of the manual. What a model says
about how it thought is not a proof.

**What a contract doesn't do:** an agreement with a provider about what they keep says nothing
about what we keep. This page does.

Look every month: `python find_leaks.py` counts codes and names in everything we store.
