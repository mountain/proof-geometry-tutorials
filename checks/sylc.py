"""Recount the effect of C on logical $p labels. Not a proof verifier.

Only the pinned set.mm snapshot or its verbatim prefix is supported. Read the
compressed stream once per version. Each logical result has a height and a
multiplicity profile in its mandatory hypotheses, indexed in full frame order.
"""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
PREFIX = HERE / "slices/sylc.mm"
STOCK = "32a75a33dc781e89c03878a0965294b71a408a632d3dfc958e435f27deaa1767"
OLD = b"( syl2im pm2.43i ) ADABACDEFGHI"
NEW = b"( mpd syl wi ) ACDFABCDJEGIH"


def decode(frame, proof):
    if proof[0] != "(":
        yield from proof
        return
    end = proof.index(")")
    codes = frame + proof[1:end]
    carry = 0
    for digit in "".join(proof[end+1:]):
        if digit == "Z":
            assert not carry
            yield None
        elif "U" <= digit <= "Y":
            carry = carry * 5 + ord(digit) - ord("U") + 1
        else:
            assert "A" <= digit <= "T"
            index = 20 * carry + ord(digit) - ord("A")
            carry = 0
            yield codes[index] if index < len(codes) else index - len(codes)
    assert not carry


def compose(summary, inputs):
    # -1 denotes a closed path / an axiom. -2 counts occurrences of sylc.
    levels, counts = summary
    height = {}
    for i, offset in levels.items():
        if i < 0:
            height[i] = offset
    for i, offset in levels.items():
        if i >= 0:
            for source, depth in inputs[i][0].items():
                height[source] = max(height.get(source, -1), depth + offset)
    work = {i: n for i, n in counts.items() if i < 0}
    for i, n in counts.items():
        if i >= 0:
            for source, multiplicity in inputs[i][1].items():
                work[source] = work.get(source, 0) + n * multiplicity
    return height, work


def profiles(raw):
    # Supports the pinned, single-file, complete database. Syntax values occupy
    # real stack slots, but have no logical depth. DV is checked by verifiers.
    tokens = iter(re.sub(r"\$\(.*?\$\)", " ", raw.decode(), flags=re.S).split())
    rules, active, scopes, results = {}, [], [], {}
    total = 0
    for token in tokens:
        if token == "${":
            scopes.append(len(active))
            continue
        if token == "$}":
            del active[scopes.pop():]
            continue
        if token in ("$v", "$c", "$d"):
            while next(tokens) != "$.":
                pass
            continue
        label, kind = token, next(tokens)
        assert kind in ("$e", "$f", "$a", "$p")
        statement = list(iter(lambda: next(tokens), "$."))
        if kind in ("$f", "$e"):
            active.append((label, kind, statement))
            continue
        proof = []
        if kind == "$p":
            split = statement.index("$=")
            statement, proof = statement[:split], statement[split+1:]
        names = set(statement)
        for _, typ, expr in active:
            if typ == "$e":
                names.update(expr)
        frame = [name for name, typ, expr in active if typ == "$e" or expr[1] in names]
        ess = {name: frame.index(name) for name, typ, expr in active if typ == "$e"}
        if statement[0] != "|-":
            rules[label] = len(frame), None
            continue
        if kind == "$a":
            one = dict.fromkeys(ess.values(), 1)
            rules[label] = len(frame), (one or {-1: 1}, {-1: 1, **one})
            continue
        stack, saved = [], []
        for op in decode(frame, proof):
            total += 1
            if op is None:
                saved.append(stack[-1])
            elif isinstance(op, int):
                stack.append(saved[op])
            elif op in ess:
                stack.append(({ess[op]: 0}, {ess[op]: 1}))
            elif op in rules:
                arity, profile = rules[op]
                start = len(stack) - arity
                assert start >= 0
                value = compose(profile, stack[start:]) if profile else None
                stack[start:] = [value]
            else:
                assert any(x == op and k == "$f" for x, k, _ in active)
                stack.append(None)
        assert len(stack) == 1 and stack[0]
        if label == "sylc":
            stack[0][1][-2] = 1
        results[label] = stack[0]
        rules[label] = len(frame), stack[0]
    assert not scopes
    return results, total


def verify(prefix):
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "prefix.mm"
        path.write_bytes(prefix)
        result = subprocess.run([sys.executable, "-I", str(HERE / "vendor/mmverify.py"),
                                 str(path), "-v", "4"], capture_output=True, text=True)
        assert result.returncode == 0 and "Verify: sylc\nCorrect proof!" in result.stderr, result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("database", nargs="?", type=Path, help="pinned stock set.mm")
    ap.add_argument("--csv", type=Path, help="create a new per-theorem report")
    args = ap.parse_args()
    prefix = PREFIX.read_bytes()
    assert sha256(prefix).hexdigest() == "79941d86eed8e295c5832bf3a589460d6e6d9eae2279a011d2bb8414aae6f1a5"
    raw = args.database.read_bytes() if args.database else prefix
    if args.database and sha256(raw).hexdigest() != STOCK:
        ap.error("wrong set.mm snapshot")
    assert raw.startswith(prefix) and raw.count(OLD) == prefix.count(OLD) == 1
    verify(prefix)
    verify(prefix.replace(OLD, NEW))
    left, k = profiles(raw)
    right, j = profiles(raw.replace(OLD, NEW))
    assert left.keys() == right.keys() and j == k + 1
    rows = []
    for label, (h, w) in left.items():
        g, v = right[label]
        expected = w.copy()
        if -2 in w:
            expected[-1] -= 36 * w[-2]
        assert expected == v and max(g.values()) <= max(h.values()), label
        rows.append((label, max(h.values()), max(g.values()), w.get(-1, 0) > v.get(-1, 0)))
    print("sylc before/after:", left["sylc"], right["sylc"])
    print(f"Logical proofs: {len(rows)}. Decoded operations: {k} -> {j}. "
          f"File bytes: {len(raw)} -> {len(raw.replace(OLD, NEW))}.")
    assert left["sylc"][0] == {-1: 14, 4: 3, 5: 11, 6: 13}
    assert right["sylc"][0] == {-1: 6, 4: 3, 5: 1, 6: 5}
    assert [d["sylc"][1][-1] for d in (left, right)] == [44, 8]
    if args.database:
        counts = Counter((a > b, changed) for _, a, b, changed in rows)
        print("H down, W down:", counts)
        print("W only:", [t for t, a, b, changed in rows if a == b and changed][:10])
        assert counts == {(True, True): 42557, (False, True): 1282, (False, False): 4775}
        assert ("2falsed", 94, 94, True) in rows
        assert (k, j) == (11019602, 11019603)
        for t, pair in (("flt3", (45771, 43200)), ("flt4", (16473, 15648))):
            assert (max(left[t][0].values()), max(right[t][0].values())) == pair
            print(t, pair)
    if args.csv:
        with args.csv.open("x", encoding="utf-8", newline="") as f:
            out = csv.writer(f)
            out.writerow(("label", "H_before", "H_after", "W_decreased"))
            out.writerows(rows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    main()
