# SPDX-License-Identifier: Apache-2.0
"""A full batch and a batch with gaps need few placement trials even with a long queue.

PYTHONPATH=. python3 tests/batch_gaps.py
"""

from unittest.mock import patch

from batches import Batches
from functions.ends import layout


def request(i, spans):
    return {"prompt": [1] * (32 * spans - 1), "reply": [2], "id": i}


shape = Batches.__new__(Batches)
vars(shape).update(slots=32, spans=8, longest=8, extra=0, ahead=0, filler={})
for size in (3, 4):
    # Two requests per slot leave either two spans or none. Only the penultimate request can use a gap.
    waiting = [request(i, size) for i in range(126)] + [request(126, 2), request(127, size)]
    with patch.object(layout, "place", wraps=layout.place) as place:
        batch, left = shape.take(waiting)
    expected = [(i, 8 * (i // 2) + size * (i % 2)) for i in range(64)]
    assert [(r["id"], r["number"]) for r in batch] == expected + ([(126, 6)] if size == 3 else [])
    assert left == (waiting[64:126] + waiting[127:] if size == 3 else waiting[64:])
    assert place.call_count < 20, place.call_count

# The two turns fit the last four spans only because they share one.
shape.slots = 1
first = request(3, 2) | {"chat": 1}
second = {"prompt": first["prompt"] + [2, 1], "reply": [2], "chat": 1, "id": 4}
waiting = [request(0, 2), request(1, 2), request(2, 5), *layout.nest([first, second], 8, 0)]
batch, left = shape.take(waiting)
assert [(r["id"], r["number"]) for r in batch] == [(0, 4), (1, 6), (3, 0), (4, 2)]
assert left == [waiting[2]]
