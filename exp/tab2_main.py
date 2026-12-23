# -*- coding: utf-8 -*-
"""Table 2 (end-to-end) from its archived record.

Reads exp/prototype/w12/w12_results.json (cells with n_l = 996298, n_batches = 60)
and the run log w12_out.txt, rounds to the precision the paper quotes and writes
exp/out/tab2_main.json.  No timing is redone here: this is the index the paper's
Table 2 is read from.

The flip count is the one exception: the archive predates a fix that makes the
pair order deterministic, so its cells recorded 42,116 and a fresh run of the
shipped tree gives 42,111.  Both are pinned -- the timing columns from the
record, the printed count from exp/out/tab2_rerun.json -- and no invariant
moves between them (missed = extra = 0 on all three arms either way).
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REC = os.path.join(HERE, "prototype", "w12")
N_L, N_BATCH = 996298, 600

ARMS = {"CERTIS": "routed", "R-always": "scope_recompute", "B-always": "band"}


def main():
    rec = json.load(io.open(os.path.join(REC, "w12_results.json"), encoding="utf-8"))
    cells = [c for c in rec["cells"]
             if c.get("n_l") == N_L and c.get("n_corr") == N_BATCH]
    if len(cells) != 3:
        raise SystemExit("expected 3 arms at n_l=%d, found %d" % (N_L, len(cells)))

    out = {"instance": {"n_g": cells[0]["n_g"], "n_l": N_L, "n_rules": cells[0]["n_rules"],
                        "pi_c": cells[0]["pi_c"], "n_batches": cells[0]["n_batches"],
                        "n_corr": N_BATCH, "topology": rec.get("topology", {})},
           "arms_us": {}, "p99_us": {}, "gates": {}, "source": "exp/prototype/w12/w12_results.json"}
    for c in cells:
        arm = ARMS.get(c["policy"])
        if arm is None:
            continue
        out["arms_us"][arm] = round(c["lat_p50"] * 1e6, 2)
        out["p99_us"][arm] = round(c["lat_p99"] * 1e6, 2)
        out["gates"][arm] = {"missed": c["missed"], "extra": c["extra"]}
        if c["policy"] == "CERTIS":
            out["flips"] = c["flips_total"]
            out["paths"] = c["paths"]
        # Per-kind counts of the 600 timed events (cap / pair / rel), read from
        # the archived lat_by_kind n fields; identical on all three arms.
        kinds = c.get("lat_by_kind", {})
        counts = {k: kinds[k]["n"] for k in ("cap", "pair", "rel") if k in kinds}
        if counts:
            out.setdefault("edits_by_kind", counts)
            assert counts == out["edits_by_kind"], (c["policy"], counts, out["edits_by_kind"])

    log = io.open(os.path.join(REC, "w12_out.txt"), encoding="utf-8", errors="replace").read()
    m = re.search(r"lines=\s*996,298.*?FULL=\s*([\d.]+)ms", log, re.S)
    if not m:
        raise SystemExit("no FULL line for 996,298 in w12_out.txt")
    out["arms_us"]["full"] = round(float(m.group(1)) * 1000.0, 1)
    out["set_equality_300"] = "identical flip sets: 300/300" in log

    assert out["arms_us"] == {"routed": 27.0, "scope_recompute": 23.6, "band": 28.7, "full": 7260.0}, out["arms_us"]
    assert out["flips"] == 42116 and out["set_equality_300"]
    out["n_rules"] = cells[0]["n_rules"]
    assert out["n_rules"] == 1000, out["n_rules"]
    assert out["edits_by_kind"] == {"cap": 316, "pair": 251, "rel": 33}, out["edits_by_kind"]
    rerun = os.path.join(HERE, "out", "tab2_rerun.json")
    if os.path.exists(rerun):
        r = json.load(io.open(rerun, encoding="utf-8"))
        out["flips_deterministic"] = r["flips"]
        out["rerun_us"] = r["arms_us"]
        out["timing_ratio_vs_record"] = r["timing_ratio_vs_record"]
        assert out["flips_deterministic"] == 42111, out["flips_deterministic"]
        assert r["flip_set_agrees_across_policies"]
    assert all(v == {"missed": 0, "extra": 0} for v in out["gates"].values())

    dst = os.path.join(HERE, "out", "tab2_main.json")
    if not os.path.isdir(os.path.dirname(dst)):
        os.makedirs(os.path.dirname(dst))
    io.open(dst, "w", encoding="utf-8", newline="\n").write(
        json.dumps(out, indent=1, sort_keys=True) + "\n")
    print("Tab.2  full=%.1fus scope=%.1fus band=%.1fus routed=%.1fus flips=%d"
          % (out["arms_us"]["full"], out["arms_us"]["scope_recompute"],
             out["arms_us"]["band"], out["arms_us"]["routed"], out["flips"]))
    if "flips_deterministic" in out:
        print("      fresh run of the shipped tree: flips=%d, this box %.2fx the"
              " record's level"
              % (out["flips_deterministic"], out["timing_ratio_vs_record"]))
    print("OK: Table 2 read from the archived record")


if __name__ == "__main__":
    main()
