"""A second model reads the question together with each piece, and sorts again."""
from fastembed.rerank.cross_encoder import TextCrossEncoder

from search.index import MODELS, THREADS

MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"
_model = None


def rerank(question, pieces):
    """The same pieces, the best answer first. Slow for thousands, fast for twenty."""
    global _model
    _model = _model or TextCrossEncoder(MODEL, str(MODELS), THREADS)
    scores = list(_model.rerank(question, [piece["text"] for piece in pieces]))
    order = sorted(range(len(pieces)), key=lambda n: scores[n], reverse=True)
    return [pieces[n] for n in order]
