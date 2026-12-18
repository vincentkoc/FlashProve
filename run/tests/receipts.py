# SPDX-License-Identifier: Apache-2.0
"""Receipts leave in request order. Repeated requests take one receipt each, in file order.

PYTHONPATH=. python3 run/tests/receipts.py
"""

import io
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace

from run import prove

a = {"prompt": [1, 2], "reply": [3], "seed": "1" * 64, "temperature": 0}
b = a | {"prompt": [1], "reply": [2, 3]}
c, d = a | {"seed": "2" * 64}, a | {"temperature": 256}
prove.asked = [a, b, c, a | {"stops": [3]}, a, d]
receipts = [r | {"number": i} for i, r in enumerate([d, c, a, b, a, c])]

with tempfile.TemporaryDirectory() as name:
    top = Path(name)
    prove.o, prove.part = SimpleNamespace(site=top), top / "out"
    (top / "public/keep").mkdir(parents=True)
    prove.add(top / "receipts", receipts)
    with redirect_stdout(messages := io.StringIO()):
        prove.release(top, None, top, "batch")
    assert prove.lines(prove.part / "verifier/receipts") == [receipts[i] for i in (2, 3, 1, 4, 0)]
    assert messages.getvalue() == "Line 5 gets no receipt, since the spec lists no score that holds.\n"
