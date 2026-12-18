# SPDX-License-Identifier: Apache-2.0
"""A busy writer still takes an ask from each account with nothing ready.

PYTHONPATH=. python3 run/tests/backlog.py
"""

import os
import tempfile
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

from run import service


class Ahead(set):
    scans = 0

    def __iter__(self):
        self.scans += 1
        return super().__iter__()


def take(came, name):
    i = int(name.rpartition("-")[2], 16)
    taken.append(i)
    yield {"span": ("full",) if i in (0, 5) else ("open",)}


with tempfile.TemporaryDirectory() as folder:
    spool = Path(folder)
    (spool / "in").mkdir()
    for i, account in enumerate("aababccdz"):
        path = spool / "in" / f"{account}-{i:016x}"
        path.touch()
        os.utime(path, (i, i))
    service.o, service.writer = SimpleNamespace(spool=spool), SimpleNamespace(seats=3)
    service.unwritten = {("a", ("open",)): [1], ("d", ("full",)): [1]}
    service.spare, service.seen, service.take = Counter(), set(), take
    ahead, taken = Ahead({("z", "open"), ("z", "other")}), []
    assert not service.admit({"full"}, ahead)
    # Requests 0 and 5 only fit a full room, so they never make an account ready.
    assert taken == [0, 1, 2, 5, 6, 7]
    assert ahead.scans <= 1, ahead.scans
