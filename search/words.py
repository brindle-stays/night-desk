"""Search by exact words (BM25): a rare word counts more than a common one."""
import math
import re
from collections import Counter, defaultdict

SOON_ENOUGH, LONG_TEXT = 1.2, 0.75  # the usual values of BM25


def words_of(text):
    """Small letters. A number such as HR-214 stays one word."""
    return re.findall(r"[a-z0-9]+(?:-[0-9]+)?", text.lower())


class WordList:
    """For each word: the pieces it stands in, and how often."""

    def __init__(self, texts):
        self.where = defaultdict(list)
        self.lengths = []
        for number, text in enumerate(texts):
            words = words_of(text)
            self.lengths.append(len(words))
            for word, times in Counter(words).items():
                self.where[word].append((number, times))
        self.average = sum(self.lengths) / len(self.lengths)

    def best(self, question, top):
        """The numbers of the best pieces, the best one first."""
        scores = Counter()
        for word in set(words_of(question)):
            found = self.where.get(word, [])
            rare = math.log(1 + (len(self.lengths) - len(found) + 0.5)
                            / (len(found) + 0.5))
            for number, times in found:
                long = 1 - LONG_TEXT + LONG_TEXT * self.lengths[number] / self.average
                scores[number] += rare * times * (SOON_ENOUGH + 1) / (
                    times + SOON_ENOUGH * long)
        return [number for number, _ in scores.most_common(top)]
