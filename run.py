"""Reproduce every table and chart in the blog post.

    python run.py            # ~1-2 min on a laptop CPU

Writes results/tables.md, results/sweep.json, results/base.json and two PNG
charts. Validation of the browser (JS) sim is a separate step: validate.mjs.
"""
from __future__ import annotations

import json
import os
import time

from des import Params, replicate

OUT = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(OUT, exist_ok=True)

# ---- cash assumptions (all per month; see README for sources) ----
DAYS_PER_MONTH = 250 / 12          # working days
LEASE = 1081.0                     # $/month, Laguna SmartShop 2 Pro 4x8 financing example
                                   # https://lagunatools.com/section-179-2025
LABOUR = 30.0                      # $/h loaded operator cost (assumption)
OT_PREMIUM = 1.5                   # overtime hours (beyond 8 h/day, one operator) paid at 1.5x
EXTRA_LABOUR_2ND = 1.0             # h/day extra operator time to tend a 2nd router (assumption)
PENALTY = 150.0                    # $ per late job: discount, expedite, lost repeat work (assumption)

CONFIGS = [  # label, machines, shift hours
    ("1 router, 8 h", 1, 8.0),
    ("1 router, 10 h (2 h overtime)", 1, 10.0),
    ("1 router, 16 h (2nd shift)", 1, 16.0),
    ("2 routers, 8 h", 2, 8.0),
]


def capacity_cost(machines: int, shift_h: float) -> float:
    """Up to 4 extra hours/day are overtime for the same operator (1.5x);
    longer days are staffed as a second shift at the base rate."""
    extra_h = max(0.0, shift_h - 8.0) * machines
    rate = LABOUR * (OT_PREMIUM if shift_h <= 12 else 1.0)
    cost = extra_h * rate * DAYS_PER_MONTH
    if machines == 2:
        cost += LEASE + EXTRA_LABOUR_2ND * LABOUR * DAYS_PER_MONTH
    return cost


def late_cost(r: dict, lam: float, penalty: float = PENALTY) -> float:
    return r["late_pct"][0] / 100 * lam * DAYS_PER_MONTH * penalty


def fmt(m, h, d=2):
    return f"{m:.{d}f} ± {h:.{d}f}"


def cell(r, key, d=2):
    return "unstable" if r is None else fmt(*r[key], d)


def main():
    t_start = time.time()
    lines = []

    # 1) base case, 30 replications
    base_lam, reps = 4.0, 30
    base = {}
    lines.append(f"## Base case: λ = {base_lam} orders/day, {reps} replications, "
                 "250 measured working days each after a 20-day warm-up (mean ± 95% CI half-width)\n")
    lines.append("| configuration | utilisation % | mean lead (days) | p95 lead (days) | WIP (jobs) | late % | late rush % |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for label, m, h in CONFIGS:
        r = replicate(Params(lam=base_lam, machines=m, shift_h=h), reps)
        base[label] = r
        lines.append(f"| {label} | {fmt(100*r['util'][0], 100*r['util'][1], 1)} | {fmt(*r['lead_mean'])} | "
                     f"{fmt(*r['lead_p95'])} | {fmt(*r['wip'])} | {fmt(*r['late_pct'], 1)} | {fmt(*r['late_rush_pct'], 1)} |")

    # 2) sensitivity on arrival rate, 20 replications
    lams = [3.0, 3.4, 3.8, 4.0, 4.2, 4.4, 4.6, 5.0, 5.4, 5.8]
    sweep = {label: [] for label, _, _ in CONFIGS}
    for lam in lams:
        for label, m, h in CONFIGS:
            if lam * (1.4 + 0.3) >= 0.99 * m * h:   # load >= capacity: no steady state
                sweep[label].append(None)
                continue
            r = replicate(Params(lam=lam, machines=m, shift_h=h), 20, seed0=5000)
            r["lam"] = lam
            r["capacity_cost"] = capacity_cost(m, h)
            r["late_cost"] = late_cost(r, lam)
            sweep[label].append(r)

    lines.append("\n## Sensitivity on arrival rate (20 replications per point): late % (mean ± CI)\n")
    lines.append("| λ (orders/day) | load on 1 router, 8 h | " + " | ".join(l for l, _, _ in CONFIGS) + " |")
    lines.append("|---:|---:|" + "---:|" * len(CONFIGS))
    for i, lam in enumerate(lams):
        load = lam * (1.4 + 0.3) / 8 * 100
        lines.append(f"| {lam:.1f} | {load:.0f}% | " + " | ".join(cell(sweep[l][i], "late_pct", 1) for l, _, _ in CONFIGS) + " |")

    lines.append("\n## p95 lead time, working days\n")
    lines.append("| λ | " + " | ".join(l for l, _, _ in CONFIGS) + " |")
    lines.append("|---:|" + "---:|" * len(CONFIGS))
    for i, lam in enumerate(lams):
        lines.append(f"| {lam:.1f} | " + " | ".join(cell(sweep[l][i], "lead_p95") for l, _, _ in CONFIGS) + " |")

    lines.append(f"\n## Monthly cost = capacity cost + late jobs × ${PENALTY:.0f} (US$)\n")
    lines.append("| λ | " + " | ".join(l for l, _, _ in CONFIGS) + " | cheapest |")
    lines.append("|---:|" + "---:|" * (len(CONFIGS) + 1))
    for i, lam in enumerate(lams):
        tot = {l: sweep[l][i]["capacity_cost"] + sweep[l][i]["late_cost"] for l, _, _ in CONFIGS if sweep[l][i]}
        best = min(tot, key=tot.get)
        lines.append(f"| {lam:.1f} | " + " | ".join(f"{tot[l]:,.0f}" if l in tot else "unstable" for l, _, _ in CONFIGS) + f" | {best} |")

    # 3) break-even penalty per late job vs the 1-router/8 h baseline
    lines.append("\n## Break-even penalty per late job (US$) vs. 1 router, 8 h\n")
    lines.append("Penalty at which the option's capacity cost equals the late-job cost it avoids.\n")
    lines.append("| λ | " + " | ".join(l for l, _, _ in CONFIGS[1:]) + " |")
    lines.append("|---:|" + "---:|" * (len(CONFIGS) - 1))
    b = CONFIGS[0][0]
    for i, lam in enumerate(lams):
        if sweep[b][i] is None:
            continue
        cells = []
        for l, m, h in CONFIGS[1:]:
            if sweep[l][i] is None:
                cells.append("unstable")
                continue
            avoided = (sweep[b][i]["late_pct"][0] - sweep[l][i]["late_pct"][0]) / 100 * lam * DAYS_PER_MONTH
            cells.append(f"{capacity_cost(m, h) / avoided:,.0f}" if avoided > 0.05 else "n/a")
        lines.append(f"| {lam:.1f} | " + " | ".join(cells) + " |")

    # 4) tighter break-even estimate around the crossover, 100 replications of the baseline
    lines.append("\n## Break-even near the crossover, 400 replications of 1 router × 8 h\n")
    lines.append("| λ | late % (1 × 8 h) | late % (2 × 8 h) | late jobs avoided / month | break-even $ per late job (2 routers) |")
    lines.append("|---:|---:|---:|---:|---:|")
    for lam in (3.8, 4.0, 4.2):
        rb = replicate(Params(lam=lam), 400, seed0=30000)
        r2 = replicate(Params(lam=lam, machines=2), 30, seed0=40000)
        lo, hi = [(rb["late_pct"][0] + s * rb["late_pct"][1] - r2["late_pct"][0]) / 100 * lam * DAYS_PER_MONTH for s in (-1, 1)]
        mid = (rb["late_pct"][0] - r2["late_pct"][0]) / 100 * lam * DAYS_PER_MONTH
        c2 = capacity_cost(2, 8.0)
        lines.append(f"| {lam:.1f} | {fmt(*rb['late_pct'], 1)} | {fmt(*r2['late_pct'], 2)} | {mid:.1f} ({lo:.1f}–{hi:.1f}) | "
                     f"{c2 / mid:,.0f} ({c2 / hi:,.0f}–{c2 / lo:,.0f}) |")

    # 5) year-to-year spread at the base case: one replication = one simulated year
    import numpy as np
    from des import simulate
    xs = np.array([simulate(Params(lam=4.0), sd)["late_pct"] for sd in range(30000, 30400)])
    q = np.percentile(xs, [10, 50, 90])
    lines.append(f"\n## Year-to-year spread, 1 router × 8 h at λ = 4.0 (400 simulated years)\n")
    lines.append(f"late %: mean {xs.mean():.1f}, median {q[1]:.1f}, 10th pct {q[0]:.1f}, 90th pct {q[2]:.1f}, worst {xs.max():.1f}")

    lines.append("\nCapacity cost per month: " + ", ".join(f"{l}: ${capacity_cost(m, h):,.0f}" for l, m, h in CONFIGS))
    lines.append(f"\nRuntime: {time.time() - t_start:.0f} s")
    text = "\n".join(lines)
    print(text)
    with open(os.path.join(OUT, "tables.md"), "w") as f:
        f.write(text + "\n")
    with open(os.path.join(OUT, "base.json"), "w") as f:
        json.dump(base, f, indent=1)
    with open(os.path.join(OUT, "sweep.json"), "w") as f:
        json.dump({"lams": lams, "sweep": sweep}, f, indent=1)
    charts(lams, sweep)


def charts(lams, sweep):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.color": "#e5e7eb", "axes.edgecolor": "#9ca3af"})
    colors = ["#dc2626", "#d97706", "#7c3aed", "#0b72d9"]
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
    for (label, rs), c in zip(sweep.items(), colors):
        xs = [x for x, r in zip(lams, rs) if r]
        rs = [r for r in rs if r]
        ax[0].errorbar(xs, [r["late_pct"][0] for r in rs], yerr=[r["late_pct"][1] for r in rs],
                       color=c, marker="o", ms=3, capsize=2, label=label)
        ax[1].errorbar(xs, [r["lead_p95"][0] for r in rs], yerr=[r["lead_p95"][1] for r in rs],
                       color=c, marker="o", ms=3, capsize=2, label=label)
    ax[0].set(xlabel="orders per working day (λ)", ylabel="late jobs, %", title="Late jobs (due 3 days, rush 1 day)")
    ax[1].set(xlabel="orders per working day (λ)", ylabel="working days", title="95th-percentile lead time")
    ax[0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "late-and-p95.png"), dpi=110)

    fig, ax = plt.subplots(figsize=(7, 3.6))
    for (label, rs), c in zip(sweep.items(), colors):
        xs = [x for x, r in zip(lams, rs) if r]
        rs = [r for r in rs if r]
        ax.plot(xs, [r["capacity_cost"] + r["late_cost"] for r in rs], color=c, marker="o", ms=3, label=label)
    ax.set(xlabel="orders per working day (λ)", ylabel="US$ per month",
           title=f"Capacity cost + ${PENALTY:.0f} per late job")
    ax.set_ylim(0, 8000)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "monthly-cost.png"), dpi=110)


if __name__ == "__main__":
    main()
