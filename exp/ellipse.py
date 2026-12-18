# -*- coding: utf-8 -*-
"""ellipse.py -- the box of marginal ranges and the ellipse a fit really draws.

Two calibration records are read as printed in Table 5 of the paper:
  * 23 order-controlled runs  (exp/out/alt600.json, fits.alt; kappa and p per run),
  * seven fresh processes     (exp/kappa_runs.json, runs; kappa and dp per run).

For each record the script reports
  * the Pearson correlation rho of (kappa, d_p) over runs,
  * the half-width of the worst-case excess divided by c_B, for the box of the
    marginal ranges,  0.5 * ((kmax-kmin) * n + (pmax-pmin)),
    and for the 95% ellipse  chi * sqrt(g' S g),  g = (-n, 1),  S = cov((kappa, d_p)),
    chi = sqrt(chi2.ppf(0.95, 2)) = 2.448 (2 degrees of freedom), ddof = 1,
    at n = 400, 1200, 3000, 10000 rows, and the ratio ellipse / box,
  * the row count past which the ellipse is the wider of the two.

A convex region symmetric about its centre (kbar, dpbar) makes the centre line
of (9) the minimax rule, with worst-case excess c_B * h_E(g); the box and the
ellipse are the support functions of that rectangle and that ellipse.  No
timing is done here: every number is the two JSONs'.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
CHI2_95_DF2 = 5.991464547107979  # chi-square quantile, 95 %, 2 degrees of freedom
CHI = math.sqrt(CHI2_95_DF2)


def load_alt():
    p = os.path.join(OUT, "alt600.json")
    if not os.path.exists(p):
        p = os.path.join(HERE, "alt600.json")
    fits = json.load(open(p))["fits"]["alt"]
    return [(f["kappa"], f["p"]) for f in fits]


def load_runs():
    runs = json.load(open(os.path.join(HERE, "kappa_runs.json")))["runs"]
    return [(r["kappa"], r["dp"]) for r in runs]


def cov(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs) / (n - 1)
    syy = sum((y - my) ** 2 for y in ys) / (n - 1)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (n - 1)
    return sxx, sxy, syy


def record(name, pairs):
    ks = [a for a, _ in pairs]
    ps = [b for _, b in pairs]
    sxx, sxy, syy = cov(ks, ps)
    rho = sxy / math.sqrt(sxx * syy)
    dk = max(ks) - min(ks)
    dp = max(ps) - min(ps)
    rows = {}
    for n in (400, 1200, 3000, 10000):
        box = 0.5 * (dk * n + dp)
        ell = CHI * math.sqrt(n * n * sxx - 2 * n * sxy + syy)
        rows[n] = {"box": box, "ellipse": ell, "ratio": ell / box}
    # the ellipse overtakes the box where chi^2 (a n^2 - 2 b n + c) = 0.25 (dk n + dp)^2
    qa = CHI * CHI * sxx - 0.25 * dk * dk
    qb = -2 * CHI * CHI * sxy - 0.5 * dk * dp
    qc = CHI * CHI * syy - 0.25 * dp * dp
    disc = qb * qb - 4 * qa * qc
    roots = []
    if disc >= 0 and qa != 0:
        for r in ((-qb + math.sqrt(disc)) / (2 * qa), (-qb - math.sqrt(disc)) / (2 * qa)):
            if r > 0:
                roots.append(r)
    roots.sort()
    crossing = roots[-1] if roots else None
    return {
        "record": name,
        "runs": len(pairs),
        "rho": rho,
        "kappa_range": [min(ks), max(ks)],
        "dp_range": [min(ps), max(ps)],
        "sigma": {"kk": sxx, "kp": sxy, "pp": syy},
        "chi": CHI,
        "rows": {str(n): rows[n] for n in rows},
        "ellipse_overtakes_box_roots_n": [round(r, 1) for r in roots],
        "ellipse_overtakes_box_at_n": crossing,
    }


def main():
    out = {
        "note": "box = 0.5*((kmax-kmin)*n + (pmax-pmin)); ellipse = chi*sqrt(g'Sg), g=(-n,1), "
                "S = cov((kappa, dp)), ddof=1, chi = sqrt(chi2.ppf(0.95, 2)) = %.4f; "
                "worst-case excess of the centre line is c_B times the half-width" % CHI,
        "order_controlled_23": record("23 order-controlled runs", load_alt()),
        "fresh_processes_7": record("seven fresh processes", load_runs()),
    }
    dst = os.path.join(OUT, "ellipse.json")
    json.dump(out, open(dst, "w"), indent=1)
    for key in ("order_controlled_23", "fresh_processes_7"):
        r = out[key]
        print("%s: runs=%d rho=%.4f" % (r["record"], r["runs"], r["rho"]))
        for n in ("400", "1200", "3000", "10000"):
            row = r["rows"][n]
            print("  n=%6s box=%8.2f ellipse=%8.2f ratio=%.3f" % (n, row["box"], row["ellipse"], row["ratio"]))
        c = r["ellipse_overtakes_box_at_n"]
        print("  ellipse wider than box outside [%s, %s]" % (
            ", ".join("%.0f" % x for x in r["ellipse_overtakes_box_roots_n"]),
            "inf" if c else "none"))
    print("wrote", dst)


if __name__ == "__main__":
    main()