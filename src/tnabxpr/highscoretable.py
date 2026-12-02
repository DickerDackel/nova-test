import json

from collections import UserList
from dataclasses import dataclass
from heapq import heapify, heappushpop, nlargest

from tnabxpr import config as C


@dataclass(order=True)
class HighscoreRecord:
    score: int
    initials: str

    def __iter__(self):
        yield self.score
        yield self.initials


class HighscoreTable(UserList):
    INITIAL_HIGHSCORE_TABLE = [
        HighscoreRecord(1, 'CCB'),
        HighscoreRecord(2, 'S4T'),
        HighscoreRecord(3, 'PEQ'),
        HighscoreRecord(4, 'LLU'),
        HighscoreRecord(5, 'C7N'),
        HighscoreRecord(6, 'KZY'),
        HighscoreRecord(7, 'J84'),
        HighscoreRecord(8, 'V91'),
        HighscoreRecord(9, 'XKF'),
        HighscoreRecord(10, 'HPK'),
    ]

    def __init__(self, highscore_table=None):
        self.dirname = C.STATE_DIRECTORY
        self.fname = C.HIGHSCORE_FILE

        if highscore_table:
            self.data = [HighscoreRecord(*row) for row in highscore_table]
            self._save()
        elif self.fname.exists():
            with open(self.fname) as f:
                self.data = [HighscoreRecord(*row) for row in json.load(f)]
        else:
            self.data = self.INITIAL_HIGHSCORE_TABLE.copy()
            self._save()

        heapify(self.data)

    def __getitem__(self, i):
        return HighscoreRecord(*self.data[i])

    def __setitem__(self, i, item):
        if not isinstance(item, HighscoreRecord):
            item = HighscoreRecord(*item)
        self.data[i] = list(item)

    def append(self, val):
        heappushpop(self.data, val)
        self._save()

    @property
    def leader(self):
        return nlargest(1, self.data)[0]

    @property
    def last(self):
        return self.data[0]

    def _save(self):
        self.dirname.mkdir(parents=True, exist_ok=True)
        with open(self.fname, 'w') as f:
            json.dump([list(entry) for entry in self.data], f)


highscoretable = HighscoreTable()
