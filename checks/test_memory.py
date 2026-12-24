"""The memory pages: who writes them, what is in them, and how an old one is found."""
import sys
import tempfile
from pathlib import Path

import settings

sys.path.append(str(settings.FOLDER / "rebooking"))  # where keep.py finds desk_folder

from rebooking import keep, memory_pages, night  # noqa: E402

OLD_PAGE = {"writer": "night desk", "about": "Tern House", "date": "2027-01-15"}


def test_the_shift_has_five_notes_with_a_source():
    notes = list(keep.notes_of(keep.SHIFTS / "2027-02-05.md"))
    assert len(notes) == 5 and all(note["source"] for note in notes)


def test_two_writers_never_share_a_page():
    kept, writers = memory_pages.PAGES, {"night desk", "day desk"}
    with tempfile.TemporaryDirectory() as folder:
        memory_pages.PAGES = Path(folder)
        for writer in writers:
            memory_pages.write(writer, "Orchard Vale drive", "a guest", "Words.")
        pages = memory_pages.all_pages()
        memory_pages.PAGES = kept
    assert {page["writer"] for page in pages} == writers
    assert all(page["date"] == settings.TODAY for page in pages)


def test_an_old_page_about_a_home_raises_three_doubts():
    night.in_memory()
    assert len(memory_pages.doubts(OLD_PAGE)) == 3
