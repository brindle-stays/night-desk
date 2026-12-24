"""Find pieces: by meaning, by exact words, or by both, joined by place."""
from collections import Counter

from search import index
from search.rerank import rerank
from search.words import WordList

WIDE = 100   # how far down each list is read before the two are joined
CALM = 60    # the usual value: first place counts more, but not everything


class Book:
    """One index in memory, ready to be asked."""

    def __init__(self, name):
        made = index.load(name)
        self.pieces, self.numbers = made["pieces"], made["numbers"]
        self.words = WordList([piece["text"] for piece in self.pieces])

    def find(self, question, way="both", top=20):
        """The best pieces, the best one first."""
        wide = max(WIDE, top)
        if way == "best":
            return rerank(question, self.find(question, "both", max(20, top)))[:top]
        order = {"meaning": self.by_meaning, "words": self.words.best,
                 "both": self.by_both}[way](question, wide)
        return [self.pieces[number] for number in order[:top]]

    def by_meaning(self, question, top):
        """The pieces whose numbers are closest to those of the question."""
        close = self.numbers @ index.numbers_for([question])[0]
        return [int(number) for number in (-close).argsort()[:top]]

    def by_both(self, question, top):
        """Two scores can't be compared, two places can."""
        points = Counter()
        for order in (self.by_meaning(question, top), self.words.best(question, top)):
            for place, number in enumerate(order, start=1):
                points[number] += 1 / (CALM + place)
        return [number for number, _ in points.most_common(top)]
