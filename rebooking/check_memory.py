"""Find the pages that may be wrong, and take one out.

python rebooking/check_memory.py
python rebooking/check_memory.py --take-out night-desk--tern-house
python rebooking/check_memory.py --put-back night-desk--tern-house
"""
import argparse

import desk_folder  # noqa: F401

from rebooking import memory_pages, night


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--take-out", metavar="PAGE")
    parser.add_argument("--put-back", metavar="PAGE")
    asked = parser.parse_args()
    night.in_memory()
    if asked.take_out:
        memory_pages.take_out(asked.take_out)
        print(f"taken out: {asked.take_out}\n")
    if asked.put_back:
        memory_pages.put_back(asked.put_back)
        print(f"put back: {asked.put_back}\n")
    for page in memory_pages.all_pages():
        reasons = memory_pages.doubts(page)
        print(f"{'look again' if reasons else 'fine':<12}{page['file'].stem}")
        for reason in reasons:
            print(f"{'':12}- {reason}")


if __name__ == "__main__":
    main()
