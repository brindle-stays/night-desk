"""One question to the web, and only to the sites on our list."""
from datetime import datetime

from search.calls import bill, bill_line, send

SYSTEM = ("You answer guests of Brindle Stays in one or two short sentences, and only "
          "from pages you found. If they don't say it, write only this: "
          "The allowed sites don't say.")
SEARCH_CENTS = 1  # one search costs a cent, besides the tokens


async def ask(question, sites):
    """The list stands in the request. Anthropic keeps to it, not the model."""
    tool = {"type": "web_search_20260318", "name": "web_search", "max_uses": 1,
            "allowed_callers": ["direct"], "allowed_domains": sites}
    reply = await send(SYSTEM, [{"role": "user", "content": question}], tools=[tool])
    used = reply.usage.server_tool_use
    searches = used.web_search_requests if used else 0
    bill["cents"] += searches * SEARCH_CENTS
    return {"day": f"{datetime.now():%d %B %Y}", "sites": sites, "searches": searches,
            "found": found_in(reply), "answer": answer_of(reply),
            "quotes": quotes_in(reply), "bill": bill_line()}


def answer_of(reply):
    """The words after the last search. What stands before it is a note to itself."""
    text = ""
    for part in reply.content:
        text = "" if part.type == "web_search_tool_result" else text
        text += part.text if part.type == "text" else ""
    return " ".join(text.split())


def found_in(reply):
    """The addresses that came back, each once."""
    pages = [page.url for part in reply.content if part.type == "web_search_tool_result"
             and isinstance(part.content, list) for page in part.content]
    return list(dict.fromkeys(pages))


def quotes_in(reply):
    return [[" ".join(one.cited_text.split()), one.url] for part in reply.content
            if part.type == "text" for one in part.citations or []]
