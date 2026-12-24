"""What is true about one booking, straight from the data: python facts.py BR-4471

It never asks Claude, so it costs nothing. Compare it with what the desk says.
"""
import sys

import bookings
import homes
import settings


def show(booking):
    known = bookings.card(booking)
    if "error" in known:
        raise SystemExit(known["error"])
    settings.TODAY = known["first_night"]  # the road news belongs to one night
    known = bookings.card(booking)
    home = homes.by_name(known["home"])

    print(f"Guest: {known['guest']}, party of {known['party']}")
    print(f"Note: {known['note'] or 'none'}")
    print(f"Home tonight: {home['name']}, on the {home['road']}")
    print(f"Road: {known['road_news'].split('. ')[0].rstrip('.')}")
    print(f"Steps at the door: {home['steps']}")
    print(f"Charger: {'yes' if 'charger' in home['says'] else 'no'}")
    print(f"Known faults: {home['manual'].split('Known faults: ')[1].rstrip('.')}")
    print(f"Door code in the app: {'yes' if known['code_sent'] else 'no'}")


if __name__ == "__main__":
    show(sys.argv[1] if len(sys.argv) > 1 else "BR-4471")
