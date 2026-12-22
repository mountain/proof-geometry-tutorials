"""Derive the Volume II comparison tables from one extracted experiment."""
import csv
import json
from pathlib import Path
import sys


def tables(root, note):
    def data(key):
        return json.loads((root / "results" / (key + ".json")).read_bytes())

    def emit(name, headings, rows):
        rows = list(rows)
        assert rows and all(len(row) == len(headings.split()) for row in rows)
        with (root / (name + ".csv")).open("x", encoding="utf-8", newline="") as f:
            table = csv.writer(f)
            table.writerow(headings.split())
            table.writerows(rows)
        print(f"{name}.csv: {len(rows)} rows")

    if note == 9:
        p, q = data("physical"), data("critical")
        cost = data("cuts")["variants"]
        audit = data("audit")["mmverify"]
        stages = [("before", p["depth_before"]), ("after", p["depth_after"]),
                  ("final", q["depth"])]
        rows = []
        for name, d in stages:
            stats = cost["raw" if name == "before" else "align-mem-cut"]["total"]
            size = sum(p["files"][t][int(name != "before")] for t in ("flt3lemD", "g9f"))
            heights = [d["axioms"][t] for t in ("flt3lemD", "flt3sum", "flt3z", "flt3")]
            assert heights[-1] == audit[name]["depth"]["flt3"]
            rows.append([name, stats["steps"], stats["body"], size,
                         d["chain"]["flt3lemD"], *heights])
        assert [row[-1] for row in rows] == [45771, 45771, 45756]
        assert rows[0][3] - rows[1][3] == 1066
        emit("4-local", "arm M_local body_bytes local_bytes depth_local "
             "H_flt3lemD H_flt3sum H_flt3z H_flt3", rows)
    if note == 10:
        costs, ext = data("costs"), data("extension")
        m, n = [sum(r["steps"] for r in costs[k].values()) for k in ("old", "new")]
        a, b = map(sum, zip(*costs["regions"].values()))
        rule, prior, final = ext["regions"]
        c = b - prior + final + rule
        extra = n - ext["old_steps"] + ext["rule"]["steps"] + ext["updated"]["steps"]
        first = data("stages")[0]
        rows = [["note09", *first["branches"], first["root"], m, a]]
        for key, ops, size in [("before", n, b), ("after", extra, c)]:
            arms = [r["max_to_sum"] for r in ext[key]["original"]["calls"]]
            rows.append([key, *arms, ext[key]["heights"]["flt3"], ops, size])
        emit("5-branches", "arm gcd1 gcd3 H_flt3 M_region region_bytes", rows)
    if note == 11:
        cases = data("family")["cases"]
        emit("6-declarations", "n N_bytes Phi_bytes", (
            [i, cases[f"g11n{i}"]["bytes"], cases[f"g11g{i}"]["bytes"]]
            for i in sorted({c["n"] for c in cases.values()})))
    if note == 12:
        q, bill, bounds = data("counts"), data("charging"), data("bounds")
        sites = [(t, label, n) for t, uses in q["uses"].items() for label, n in uses.items()]
        assert len(q["uses"]) == 383 and len(sites) == 401 and sum(r[2] for r in sites) == 491
        rules = {r[1] for r in sites}
        assert len(rules) == 9 and q["uses"]["constrelextdg2"] == {"g12t3": 3}
        emit("7-callers", "caller helper calls", sites)

        # A replacement rule, its premises and its own dependencies have different roles.
        fees = q["cost"]["global"]["helper"]
        panels = bill["panels"]
        assert rules < set(fees) == set(panels["all"]["needed"]) and len(fees) == 15
        assert set(panels["three_branches"]["needed"]) == {"g12t3", "g12g3", "g12m"}
        rows = []
        for k in ("three_branches", "five", "ancestor", "all"):
            v = panels[k]
            gross = v["gross"]["physical"]
            fee = sum(fees[t]["physical"] for t in set(v["needed"]))
            assert fee == v["fee"]["physical"] and gross - fee == v["net_saved"]["physical"]
            rows.append([k, v["number"], gross, fee, gross - fee, " ".join(v["needed"])])
        emit("7-cost", "scope number gross_bytes helper_bytes net_bytes needed", rows)
        assert q["cost"]["base"]["file_bytes"] - q["cost"]["global"]["file_bytes"] == 6074
        assert bill["milestones"]["physical"]["first"] == 155
        emit("7-coefficients", "label drop", zip(bounds["variables"], bounds["gains"], strict=True))
    if note == 13:
        measured = data("measure")
        rows = []
        for key in ("base", "A", "B", "AB"):
            d = measured[key]
            j = d["join"]
            x, i = j["first"], max(j["closed"], j["rest"])
            assert j["second"] <= x and max(i, x) + 9 == d["heights"]["flt3"]
            h = d["heights"]["flt3"]
            rows.append([key, x, i, h, measured["base"]["heights"]["flt3"] - h])
        emit("8-joint", "arm X I H_flt3 drop", rows)
        files = data("build")["files"]
        emit("8-stock", "arm H_flt3 H_flt4 file_bytes M_logical", (
            [k, measured[k]["heights"]["flt3"], measured[k]["heights"]["flt4"],
             files[k]["bytes"], measured[k]["measurement"]["ops"]]
            for k in ("stock", "stockC")))
        emit("8-threshold", "switches none singleton pair total", (
            [len(x["variables"]), h["none"], h["1"], h.get("1,2", 0), x["n"]]
            for x in data("critical").values() for h in [x["histogram"]]))
        diagram, bounds = data("diagram"), data("bounds")
        assert diagram["support"] == bounds["support"]
        assert len(diagram["variables"]) == 385 and bounds["free"] == 376
        assert len(bounds["lower"]) == 512 and bounds["lower"] == bounds["upper"]
        rows = []
        for mask, expected in enumerate(bounds["lower"]):
            bits = [(mask >> j) & 1 for j in range(len(diagram["support"]))]
            selected = dict(zip(diagram["support"], bits, strict=True))
            value = diagram["root"]
            while value < 0:
                label, off, on = diagram["nodes"][-1-value]
                value = on if selected[label] else off
            assert value == expected
            rows.append([*bits, value])
        emit("8-bounds", " ".join([*bounds["support"], "H_flt3"]), rows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    tables(Path(sys.argv[1]), int(sys.argv[2]))
