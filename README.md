# EurekaTrade research portfolio

EurekaTrade is a quantitative research project. This case study follows a forecasting question from an encouraging single-stock result through a broader benchmark, failure analysis, and the design of a stricter forward evaluation.

## What the experiments found

The first TimesFM 3 trials on CLRO and MU showed lower five-session error than an unchanged-price forecast on those historical samples. On an eleven-stock panel, historical drift had the lowest average point error at one and twenty sessions. Damped exponential smoothing (ETS) led at five. TimesFM 3 with joint ETF targets beat its market-input variant at five sessions, while ETS beat both.

| Selected methods | 1 session | 5 sessions | 20 sessions |
| --- | ---: | ---: | ---: |
| Unchanged price | 1.000 | 1.000 | 1.000 |
| Historical drift | **0.971** | 0.990 | **0.949** |
| Damped ETS | 0.988 | **0.974** | 0.958 |
| TimesFM 3 with market inputs | 1.058 | 1.082 | 1.217 |
| TimesFM 3 with joint ETF targets | 1.084 | 1.065 | 1.212 |

Each number is mean absolute cumulative log-return error divided by unchanged-price error for each stock, then averaged with equal stock weight. Lower is better. Ten stocks had 19 historical forecast dates each and one had five. Removing that shorter series changed the one- and twenty-session winners. These are exploratory forecast-error results from November 2026. Trading performance was outside the evaluation.

## How the evidence changed the evaluation

- **Trace the failure to the inputs or the fit.** A graph-snapshot rerun changed peer membership while keeping shared market observations and forecast dates fixed. In a separate diagnostic, logs showed that ten neural training epochs meant only ten optimizer updates per fit.
- **Keep a strong baseline in the final test.** The wider panel kept historical drift and ETS in contention. A follow-up freeze-and-score workflow requires explicit source availability, purges labels that cross split boundaries, and records the chosen configuration before opening final outcomes.
- **Keep forward forecasts auditable.** A separate run used timestamped news to select related price series. It retained source versions and input hashes. The forward forecasts remain unscored in this case study.

[Experiment notes and evaluation design](EXPERIMENTS.md) · [Runnable Python example](evaluation_example.py)

## Run the example

```bash
python3 evaluation_example.py
```

The standard-library example uses synthetic data to show a candidate winning on validation and losing after a regime change. It exposes how late inputs and immature labels are excluded, how equal-stock scores are computed, and which candidate and baseline were selected before final scoring. The numerical results above come from the historical experiments. The example is a standalone demonstration of the evaluation logic.
