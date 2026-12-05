# EurekaTrade research

Selected forecasting experiments and evaluation methods from EurekaTrade, an independent quantitative research platform. The central result came from testing a promising finding on a wider panel. **Simple baselines beat TimesFM 3 on the 11-equity historical comparison.**

## Where the result changed

TimesFM 3 had the lowest five-session point error on the initial MU and CLRO comparison. The wider walk-forward panel favored historical drift at one and twenty sessions and damped ETS at five. On that panel, **ETS had 2.6% less five-session MAE than unchanged price and about 10% less than TimesFM 3 with market inputs.**

![Five-session forecasting error across 11 equities. Unchanged price equals 100. ETS scored 97.4, historical drift 99.0, TimesFM 3 with joint ETF targets 106.5, and TimesFM 3 with market inputs 108.2. Lower is better.](figures/five-day-errors.png)

| Forecast method | 1 session | 5 sessions | 20 sessions |
| --- | ---: | ---: | ---: |
| Unchanged price | 1.000 | 1.000 | 1.000 |
| Historical drift | **0.971** | 0.990 | **0.949** |
| Damped ETS | 0.988 | **0.974** | 0.958 |
| TimesFM 3 with market inputs | 1.058 | 1.082 | 1.217 |
| TimesFM 3 with joint ETF targets | 1.084 | 1.065 | 1.212 |

Scores are **baseline-normalized mean absolute error (MAE)** in cumulative log-return space. We divide each method's MAE by unchanged-price MAE on the same equity and horizon, then give each equity equal weight. The table uses a 1.000 baseline and the chart multiplies that ratio by 100. Lower is better.

The panel used 192-session windows and forecast origins ten sessions apart. Removing YDDL, which had five origins versus 19 for the other equities, changed the one- and twenty-session winners. These exploratory results measure forecast error on retrospective data. A prospective confirmation remains open. [Experiment report](EXPERIMENTS.md#2-expand-to-11-equities)

## Reproduce the rankings

From the repository root, run these commands with Python 3.10 or newer.

```bash
python3 reproduce_panel.py
python3 reproduce_panel.py --exclude YDDL
```

The script rebuilds the point-error rankings from **real, retained benchmark results**. The CSV contains one row per method and equity, with a forecast count and three normalized MAEs. The replay starts at the equity-level scores. Original inference, forecasts at individual dates, and raw market captures remain in the private project. [Artifact scope and provenance](artifacts/README.md)

| Artifact | What it shows |
| --- | --- |
| [Experiment report](EXPERIMENTS.md) | Input ablations, model comparisons, failure analysis, blend results, and the later evaluation protocol |
| [Benchmark scores and replay](reproduce_panel.py) | Equal-equity aggregation and sensitivity to the shortest history |
| [Original comparison code excerpt](comparison_excerpt.py) | Matured-label selection, a horizon gap before interval calibration, and a paired circular block bootstrap |
| [Regression tests](tests/test_research_artifacts.py) | Ranking checks, common sample coverage, temporal boundaries, and paired resampling |
| [Synthetic scoring demo](evaluation_example.py) | A separate practice-to-test example with made-up forecasts. TimesFM 3 was run in the original research. |

## Research-agent direction

The [proposed environment](EXPERIMENTS.md#6-proposed-research-agent-environment) gives an agent a point-in-time dataset, a limited trial budget, and tools to test a forecasting hypothesis against fixed baselines. A verifier would audit input availability, enforce the budget, and score frozen submissions against hidden outcomes. The agent environment is a proposal.

*Documentation prepared with AI assistance.*
