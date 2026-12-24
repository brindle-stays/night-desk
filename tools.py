"""The eight things the Night Desk can do. Mail and money are rows in a table."""
import asyncio
import json

import ask_finder
import booking_system
import bookings
import check_home
import database
import homes
import settings
import tracing
from search.tool import read_manual, search_rules


async def look_up_booking(booking):
    return bookings.card(booking)


async def find_home(night, near, needs):
    search = ask_finder.find if settings.HOME_FINDER else homes.find
    return search(night, near, needs)


async def move_guest(booking, home):
    """Safe to repeat: who is there already is not moved again."""
    if bookings.card(booking).get("home") == home:
        return {"moved": booking, "to": home}
    if settings.HELPER and (no := await check_home.says_no(booking, home)):
        return {"error": f"The helper says no: {no} Nobody was moved."}
    new = homes.by_name(home)
    if not new or not homes.is_free(new, settings.TODAY):
        return {"error": f"{home} is not free tonight. Nobody was moved."}
    bookings.move(booking, new["id"])
    return {"moved": booking, "to": home}


async def refund(booking, dollars, reason):
    """No answer after five seconds: ask once more, with the same key.

    The key names the lost night and not the call. So a second try, a second message
    and a second program all mean the same payment.
    """
    key = f"lost night {booking} {settings.TODAY}"
    for _ in range(2):
        try:
            async with asyncio.timeout(5):
                return await booking_system.pay(booking, dollars, reason, key)
        except TimeoutError:
            continue
    return {"error": "The booking system does not answer."}


async def send_door_code(booking):
    sent = database.change("UPDATE bookings SET code_sent = 1 WHERE id = ?", booking)
    return {"code_is_in_the_app_of": booking} if sent else {"error": "No such booking."}


async def send_email(to, subject, text):
    database.change(
        "INSERT INTO emails VALUES (?, ?, ?, ?)", settings.TODAY, to, subject, text
    )
    return {"sent": to}


TOOLS = {
    tool.__name__: tool
    for tool in (look_up_booking, read_manual, search_rules, find_home, move_guest,
                 refund, send_door_code, send_email)
}


@tracing.tool_step
async def run(name, values):
    """Run one tool. What went wrong is an answer too: Claude reads it."""
    try:
        result = await TOOLS[name](**values)
    except (KeyError, TypeError, ValueError) as mistake:
        result = {"error": f"{name} can't be used like this: {mistake!r}"}
    return result if isinstance(result, (str, list)) else json.dumps(result)
