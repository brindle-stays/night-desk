"""The index: every piece of a book, and the numbers of its meaning, in one file."""
import json
import os

import numpy
from fastembed import TextEmbedding

import settings
from search.cut import cut
from search.pages import pages

MADE = settings.FOLDER / "search" / "made"
MODELS = settings.FOLDER / "search" / "models"  # loaded once, about 150 MB for both
MODEL = "BAAI/bge-small-en-v1.5"  # another model means doing every piece again
THREADS = max(1, os.cpu_count() // 2)  # with more, they stand in each other's way
_model = None


def make(book, way, day=settings.TODAY, name=None):
    """Cut the pages, turn each piece into 384 numbers, write both to a file."""
    pieces = [piece for page in pages(book, day) for piece in cut(page, way)]
    numbers = numbers_for([piece["text"] for piece in pieces])
    MADE.mkdir(exist_ok=True)
    file = MADE / f"{name or f'{book}-{way}'}.npz"
    text = numpy.frombuffer(json.dumps(pieces).encode(), dtype="uint8")
    numpy.savez_compressed(file, numbers=numbers.astype("float16"), pieces=text)
    return pieces, file


def load(name):
    """An index as it was made. Nobody looks here whether a page has changed since."""
    file = MADE / f"{name}.npz"
    if not file.exists():
        raise SystemExit(f"There is no index {name}. Make it with make_index.py.")
    saved = numpy.load(file)
    return {"pieces": json.loads(saved["pieces"].tobytes()),
            "numbers": saved["numbers"].astype("float32")}


def numbers_for(texts):
    """Texts with a similar meaning get similar numbers."""
    global _model
    _model = _model or TextEmbedding(MODEL, str(MODELS), THREADS)
    return numpy.array(list(_model.embed(texts, batch_size=64)))
