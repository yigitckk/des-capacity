# des-capacity — when does a second CNC router pay off?

**Headline (base case, 4 orders/day, router ~85% busy):** one router on one shift lets about 7.6% ± 0.7% of jobs finish late (400 simulated years), with a 95th-percentile lead time of about 3 working days. A leased second router (≈ $1,706/month incl. extra operator time) removes almost all lateness; at this load it pays once a late job costs more than about **$271** (CI $248–299), and at $150 per late job it pays from about **4.2 orders/day** (≈ 89% busy). Two hours of daily overtime is a close substitute ($200–300/month dearer) up to about 4.6 orders/day.

**Write-up:** <https://yigitc.tech/blog/discrete-event-simulation-second-machine> · **Interactive demo:** <https://yigitc.tech/demos/des-capacity/>

Reference code for the blog post *Discrete-event simulation: when does a second machine pay off?* on [yigitc.tech](https://yigitc.tech/blog/discrete-event-simulation-second-machine). The in-browser demo (`public/demos/des-capacity/index.html` in the website repo) is a JavaScript port of the same model, and `validate.py` checks the two against each other.

## Who this is for

Owners of small fabrication shops (sign makers, cabinet shops, job shops) that are thinking about a second machine, overtime or a second shift, and anyone who wants to see a capacity decision answered with a discrete-event simulation instead of an average-utilisation spreadsheet. It's a worked example of the method, not a sizing tool: the parameters are illustrative, not measured from one particular shop.

## Model

SimPy 4. Time in hours, weekends skipped (every simulated day is a working day).

| element | assumption |
|---|---|
| orders | Poisson, λ per working day, arriving only 08:00–16:00 |
| rush jobs | 15%; non-preemptive priority; due 1 working day after arrival |
| standard jobs | due 3 working days after arrival |
| cutting time | lognormal, mean 1.4 h, CV 0.8 |
| setup | 0.3 h fixed per job |
| routers | 1 or 2, one shared queue; open 08:00 to 08:00 + shift hours |
| shift end | a running job pauses and resumes next morning |
| run | 20-day warm-up, 250 measured working days, 20–30 independent replications, 95% Student-t CIs |

Cash assumptions (US$/month, 20.8 working days): second router lease $1,081 (Laguna SmartShop 2 Pro 4×8 financing figure, <https://lagunatools.com/section-179-2025>, checked Dec 2026; ShopSabre advertises financing from $507/month (RC10, 5×10, $28,995) to $1,414/month (IS-M 612): <https://www.shopsabre.com/cnc-routers/rc-series>, <https://www.shopsabre.com/cnc-routers/is-m-series/>), plus 1 h/day of extra operator time at $30/h; overtime (up to 12 h/day) at 1.5 × $30/h; a second shift at $30/h; $150 per late job. Everything except the lease figure is an assumption to be replaced with your own numbers.

## Usage

```bash
pip install --user -r requirements.txt
python run.py            # tables + charts into results/  (~15 s)
python validate.py ~/website/website/public/demos/des-capacity/index.html   # JS vs SimPy (needs node)
```

`run.py` writes `results/tables.md`, `results/base.json`, `results/sweep.json` and two PNG charts. `validate.py` extracts the engine between the `===ENGINE-START===`/`===ENGINE-END===` markers of the shipped HTML, runs it under Node with independent seeds, and compares means against SimPy (`results/validation.md`).

## Limits

- Parameters are plausible for a small sign shop, not measured: refit arrival rate, cutting-time distribution and setup from your own job log before trusting the numbers.
- The operator is not a resource: two routers never wait for one person to load them. The "1 h/day extra operator time" is a cost, not a constraint.
- No seasonality, no batching/nesting of jobs, no breakdowns, no material shortages.
- Late jobs cost a flat amount; lost orders (customers who go elsewhere when quoted long lead times) are not modelled, which understates the cost of the 1-router option at high load.
- Lease figure is a US list-price financing example; the rest of the costs are assumptions.

## What's next

A client version would fit the arrival and cutting-time distributions from the shop's actual job log (dates, run times from the CNC controller), model the operator explicitly, and compare buy vs lease with a proper cash-flow horizon.

## License

MIT
