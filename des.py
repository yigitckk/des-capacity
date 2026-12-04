"""Discrete-event model of a small sign workshop's CNC routing step (SimPy).

Time unit: hours. The calendar has no weekends: every simulated day is a
working day of 24 h, so "days" below always means working days.

- Orders arrive as a Poisson process during office hours only (08:00-16:00),
  `lam` orders per working day on average.
- `rush_frac` of orders are rush jobs: they jump the queue (non-preemptive
  priority) and are due 1 working day after arrival. Standard jobs are due
  `due_std` working days after arrival.
- Each job occupies a router for setup + cutting. Cutting time is lognormal
  (mean `proc_mean`, coefficient of variation `proc_cv`); setup is fixed.
- Routers run from 08:00 for `shift_h` hours a day (8 = one shift, 16 = two).
  A job that is still running at the end of the shift is paused and resumes
  the next morning (the sheet stays on the bed).
- `machines` identical routers share one queue.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, asdict

import numpy as np
import simpy

OPEN = 8.0          # machines and office start at 08:00
OFFICE_H = 8.0      # orders come in 08:00-16:00


@dataclass
class Params:
    lam: float = 4.0          # orders per working day
    proc_mean: float = 1.4    # h, cutting time mean
    proc_cv: float = 0.8      # cutting time coefficient of variation
    setup: float = 0.3        # h per job (load sheet, zero, tool change)
    machines: int = 1
    shift_h: float = 8.0      # machine hours per day
    rush_frac: float = 0.15
    due_std: float = 3.0      # working days
    due_rush: float = 1.0     # working days
    warmup_days: int = 20
    days: int = 250           # measured working days (about one year)


def office_to_calendar(o: float) -> float:
    """Map cumulative office time (8 h per day) to calendar hours."""
    d = math.floor(o / OFFICE_H)
    return d * 24.0 + OPEN + (o - d * OFFICE_H)


def finish_time(t: float, work: float, shift_h: float) -> float:
    """Calendar time at which `work` machine-hours started at t are done,
    counting only the open window [08:00, 08:00 + shift_h) of each day."""
    while True:
        day = math.floor(t / 24.0)
        open_, close = day * 24.0 + OPEN, day * 24.0 + OPEN + shift_h
        if t < open_:
            t = open_
        if t >= close - 1e-12:
            t = (day + 1) * 24.0 + OPEN
            continue
        avail = close - t
        if work <= avail:
            return t + work
        work -= avail
        t = (day + 1) * 24.0 + OPEN


def simulate(p: Params, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    env = simpy.Environment()
    router = simpy.PriorityResource(env, capacity=p.machines)
    s2 = math.log(1 + p.proc_cv ** 2)
    mu = math.log(p.proc_mean) - s2 / 2
    t0, t1 = p.warmup_days * 24.0, (p.warmup_days + p.days) * 24.0
    stop_arrivals = t1 + 30 * 24.0
    jobs = []  # dicts: arr, due, rush, start, done, work

    def job(j):
        with router.request(priority=0 if j["rush"] else 1) as req:
            yield req
            j["start"] = env.now
            end = finish_time(env.now, j["work"], p.shift_h)
            yield env.timeout(end - env.now)
            j["done"] = env.now

    def source():
        o = 0.0
        while True:
            o += rng.exponential(OFFICE_H / p.lam)
            t = office_to_calendar(o)
            if t > stop_arrivals:
                return
            yield env.timeout(t - env.now)
            rush = rng.random() < p.rush_frac
            work = p.setup + rng.lognormal(mu, math.sqrt(s2))
            j = dict(arr=t, rush=rush, work=work, start=None, done=None,
                     due=t + 24.0 * (p.due_rush if rush else p.due_std))
            jobs.append(j)
            env.process(job(j))

    env.process(source())
    env.run()
    return summarise(jobs, p, t0, t1)


def summarise(jobs, p: Params, t0: float, t1: float) -> dict:
    win = [j for j in jobs if t0 <= j["arr"] < t1]
    lead = np.array([(j["done"] - j["arr"]) / 24.0 for j in win])  # working days
    late = np.array([j["done"] > j["due"] + 1e-9 for j in win])
    rush = np.array([j["rush"] for j in win])
    busy = sum(j["work"] for j in jobs if t0 <= j["start"] < t1)
    wip_area = sum(max(0.0, min(j["done"], t1) - max(j["arr"], t0)) for j in jobs)
    return dict(
        util=busy / (p.machines * p.shift_h * p.days),
        lead_mean=float(lead.mean()),
        lead_p95=float(np.percentile(lead, 95)),
        wip=wip_area / (t1 - t0),
        late_pct=100.0 * float(late.mean()),
        late_rush_pct=100.0 * float(late[rush].mean()) if rush.any() else 0.0,
        jobs_per_day=len(win) / p.days,
    )


def replicate(p: Params, reps: int, seed0: int = 1000) -> dict:
    """Run `reps` independent replications; return mean and 95% CI half-width
    (Student t) for every metric."""
    from statistics import mean, stdev
    runs = [simulate(p, seed0 + r) for r in range(reps)]
    t = T95.get(reps - 1, 1.96)
    out = {}
    for k in runs[0]:
        xs = [r[k] for r in runs]
        out[k] = (mean(xs), t * stdev(xs) / math.sqrt(reps))
    out["_params"] = asdict(p)
    out["_reps"] = reps
    return out


# two-sided 95% Student t quantiles
T95 = {9: 2.262, 14: 2.145, 19: 2.093, 29: 2.045, 39: 2.023, 49: 2.010, 99: 1.984, 199: 1.972, 399: 1.966}
