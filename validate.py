"""Cross-check the browser (JS) simulation against the SimPy reference.

    python validate.py [path/to/public/demos/des-capacity/index.html]

Same parameters, independent random streams (different generators and seeds),
50 replications each. For every metric it reports both means with 95% CI
half-widths and whether the difference is inside the CI of the difference
(sqrt(h_py^2 + h_js^2)), i.e. a two-sample check at roughly the 5% level.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys

from des import Params, replicate

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_HTML = os.path.expanduser("~/website/website/public/demos/des-capacity/index.html")
REPS = 50
CONFIGS = [
    dict(lam=3.4, machines=1, shift_h=8.0),
    dict(lam=4.0, machines=1, shift_h=8.0),
    dict(lam=4.4, machines=1, shift_h=8.0),
    dict(lam=4.0, machines=1, shift_h=10.0),
    dict(lam=4.0, machines=2, shift_h=8.0),
    dict(lam=5.4, machines=2, shift_h=8.0),
]
METRICS = [("util", 100, "utilisation %"), ("lead_mean", 1, "mean lead (d)"), ("lead_p95", 1, "p95 lead (d)"),
           ("wip", 1, "WIP"), ("late_pct", 1, "late %")]


def main():
    html = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_HTML
    cfg_path = os.path.join(HERE, "results", "validate_configs.json")
    os.makedirs(os.path.dirname(cfg_path), exist_ok=True)
    with open(cfg_path, "w") as f:
        json.dump(CONFIGS, f)
    js = json.loads(subprocess.run(["node", os.path.join(HERE, "validate.mjs"), html, cfg_path, str(REPS)],
                                   check=True, capture_output=True, text=True).stdout)
    lines = [f"JS engine vs SimPy, {REPS} replications each (mean ± 95% CI half-width)\n",
             "| λ | routers × h | metric | SimPy | JS | diff | inside CI of diff? |",
             "|---:|---|---|---:|---:|---:|:---:|"]
    n_ok = n = 0
    for i, (c, j) in enumerate(zip(CONFIGS, js)):
        py = replicate(Params(**c), REPS, seed0=1000 + 1000 * i)  # independent seeds per config
        for k, scale, name in METRICS:
            (pm, ph), (jm, jh) = py[k], j["res"][k]
            pm, ph, jm, jh = pm * scale, ph * scale, jm * scale, jh * scale
            d, hd = jm - pm, math.hypot(ph, jh)
            ok = abs(d) <= hd
            n += 1
            n_ok += ok
            lines.append(f"| {c['lam']} | {c['machines']} × {c['shift_h']:.0f} | {name} | {pm:.2f} ± {ph:.2f} | "
                         f"{jm:.2f} ± {jh:.2f} | {d:+.2f} | {'yes' if ok else '**no**'} |")
    lines.append(f"\n{n_ok}/{n} comparisons inside the CI of the difference.")
    text = "\n".join(lines)
    print(text)
    with open(os.path.join(HERE, "results", "validation.md"), "w") as f:
        f.write(text + "\n")


if __name__ == "__main__":
    main()
