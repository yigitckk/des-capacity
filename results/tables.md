## Base case: λ = 4.0 orders/day, 30 replications, 250 measured working days each after a 20-day warm-up (mean ± 95% CI half-width)

| configuration | utilisation % | mean lead (days) | p95 lead (days) | WIP (jobs) | late % | late rush % |
|---|---:|---:|---:|---:|---:|---:|
| 1 router, 8 h | 84.1 ± 1.1 | 0.99 ± 0.10 | 3.08 ± 0.42 | 3.94 ± 0.42 | 5.4 ± 1.9 | 1.5 ± 0.5 |
| 1 router, 10 h (2 h overtime) | 67.3 ± 0.9 | 0.36 ± 0.02 | 1.19 ± 0.11 | 1.44 ± 0.09 | 0.2 ± 0.2 | 0.4 ± 0.2 |
| 1 router, 16 h (2nd shift) | 42.1 ± 0.6 | 0.14 ± 0.00 | 0.36 ± 0.02 | 0.56 ± 0.02 | 0.0 ± 0.0 | 0.1 ± 0.1 |
| 2 routers, 8 h | 42.1 ± 0.6 | 0.25 ± 0.00 | 0.83 ± 0.01 | 0.98 ± 0.02 | 0.0 ± 0.0 | 0.3 ± 0.2 |

## Sensitivity on arrival rate (20 replications per point): late % (mean ± CI)

| λ (orders/day) | load on 1 router, 8 h | 1 router, 8 h | 1 router, 10 h (2 h overtime) | 1 router, 16 h (2nd shift) | 2 routers, 8 h |
|---:|---:|---:|---:|---:|---:|
| 3.0 | 64% | 0.7 ± 0.7 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| 3.4 | 72% | 1.2 ± 0.8 | 0.1 ± 0.1 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| 3.8 | 81% | 4.5 ± 2.5 | 0.3 ± 0.4 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| 4.0 | 85% | 7.8 ± 3.8 | 0.4 ± 0.5 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| 4.2 | 89% | 16.3 ± 6.9 | 0.4 ± 0.5 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| 4.4 | 94% | 34.0 ± 10.6 | 0.5 ± 0.6 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| 4.6 | 98% | 58.2 ± 12.2 | 1.1 ± 0.9 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| 5.0 | 106% | unstable | 3.8 ± 2.5 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| 5.4 | 115% | unstable | 16.7 ± 6.7 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| 5.8 | 123% | unstable | 58.5 ± 12.4 | 0.0 ± 0.0 | 0.0 ± 0.0 |

## p95 lead time, working days

| λ | 1 router, 8 h | 1 router, 10 h (2 h overtime) | 1 router, 16 h (2nd shift) | 2 routers, 8 h |
|---:|---:|---:|---:|---:|
| 3.0 | 1.51 ± 0.28 | 0.93 ± 0.04 | 0.29 ± 0.01 | 0.81 ± 0.00 |
| 3.4 | 2.07 ± 0.31 | 1.03 ± 0.10 | 0.32 ± 0.01 | 0.82 ± 0.01 |
| 3.8 | 2.84 ± 0.50 | 1.15 ± 0.14 | 0.35 ± 0.02 | 0.83 ± 0.01 |
| 4.0 | 3.47 ± 0.73 | 1.29 ± 0.22 | 0.36 ± 0.02 | 0.83 ± 0.01 |
| 4.2 | 4.61 ± 1.08 | 1.42 ± 0.24 | 0.37 ± 0.02 | 0.84 ± 0.01 |
| 4.4 | 6.94 ± 1.65 | 1.61 ± 0.24 | 0.42 ± 0.04 | 0.85 ± 0.01 |
| 4.6 | 11.69 ± 2.89 | 1.92 ± 0.25 | 0.45 ± 0.05 | 0.85 ± 0.01 |
| 5.0 | unstable | 2.68 ± 0.50 | 0.57 ± 0.08 | 0.87 ± 0.01 |
| 5.4 | unstable | 4.54 ± 1.03 | 0.75 ± 0.06 | 0.88 ± 0.01 |
| 5.8 | unstable | 10.74 ± 2.67 | 0.83 ± 0.04 | 0.91 ± 0.02 |

## Monthly cost = capacity cost + late jobs × $150 (US$)

| λ | 1 router, 8 h | 1 router, 10 h (2 h overtime) | 1 router, 16 h (2nd shift) | 2 routers, 8 h | cheapest |
|---:|---:|---:|---:|---:|---:|
| 3.0 | 65 | 1,878 | 5,000 | 1,710 | 1 router, 8 h |
| 3.4 | 125 | 1,889 | 5,001 | 1,710 | 1 router, 8 h |
| 3.8 | 532 | 1,913 | 5,001 | 1,710 | 1 router, 8 h |
| 4.0 | 973 | 1,924 | 5,001 | 1,710 | 1 router, 8 h |
| 4.2 | 2,145 | 1,932 | 5,001 | 1,711 | 2 routers, 8 h |
| 4.4 | 4,670 | 1,950 | 5,000 | 1,711 | 2 routers, 8 h |
| 4.6 | 8,363 | 2,028 | 5,001 | 1,711 | 2 routers, 8 h |
| 5.0 | unstable | 2,472 | 5,001 | 1,711 | 2 routers, 8 h |
| 5.4 | unstable | 4,698 | 5,002 | 1,712 | 2 routers, 8 h |
| 5.8 | unstable | 12,473 | 5,002 | 1,713 | 2 routers, 8 h |

## Break-even penalty per late job (US$) vs. 1 router, 8 h

Penalty at which the option's capacity cost equals the late-job cost it avoids.

| λ | 1 router, 10 h (2 h overtime) | 1 router, 16 h (2nd shift) | 2 routers, 8 h |
|---:|---:|---:|---:|
| 3.0 | 4,531 | 11,545 | 4,164 |
| 3.4 | 2,544 | 6,053 | 2,126 |
| 3.8 | 569 | 1,411 | 485 |
| 4.0 | 304 | 771 | 264 |
| 4.2 | 135 | 350 | 120 |
| 4.4 | 61 | 161 | 55 |
| 4.6 | 34 | 90 | 31 |

## Break-even near the crossover, 400 replications of 1 router × 8 h

| λ | late % (1 × 8 h) | late % (2 × 8 h) | late jobs avoided / month | break-even $ per late job (2 routers) |
|---:|---:|---:|---:|---:|
| 3.8 | 4.0 ± 0.4 | 0.04 ± 0.03 | 3.1 (2.8–3.5) | 545 (490–614) |
| 4.0 | 7.6 ± 0.7 | 0.04 ± 0.03 | 6.3 (5.7–6.9) | 271 (248–299) |
| 4.2 | 14.2 ± 1.1 | 0.05 ± 0.03 | 12.4 (11.4–13.3) | 138 (128–149) |

## Year-to-year spread, 1 router × 8 h at λ = 4.0 (400 simulated years)

late %: mean 7.6, median 5.8, 10th pct 0.7, 90th pct 16.5, worst 47.7

Capacity cost per month: 1 router, 8 h: $0, 1 router, 10 h (2 h overtime): $1,875, 1 router, 16 h (2nd shift): $5,000, 2 routers, 8 h: $1,706

Runtime: 59 s
