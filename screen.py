"""Print words as they come, in lines that are never too long."""
import re

WIDTH = 88
_column, _word = 0, ""


def show(text):
    """A part of an answer, also when it is only half a word."""
    global _column, _word
    for part in re.findall(r"\n|[^\S\n]+|\S+", text):
        if part == "\n" or part.isspace() and _column + len(part) > WIDTH:
            print()
            _column, _word = 0, ""
        elif part.isspace():
            if _column:  # no space at the beginning of a line
                print(part, end="", flush=True)
                _column += len(part)
            _word = ""
        else:
            if _column + len(part) > WIDTH:
                _take_the_word_along()
            print(part, end="", flush=True)
            _column, _word = _column + len(part), _word + part


def _take_the_word_along():
    """Its first half stands at the end of the line already."""
    global _column
    back = "\b" * len(_word)
    print(back + " " * len(_word) + back)
    print(_word, end="")
    _column = len(_word)
