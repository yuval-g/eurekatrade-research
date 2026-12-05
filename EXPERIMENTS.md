# Forecast research and evaluation

**Finding.** The five-session ranking on MU and CLRO changed in the 11-equity historical panel. The wider evaluation favored simple baselines, and the diagnostics identified small training budgets and sensitivity to peer selection. This report summarizes the retained November 2, 2026 experiments.

## 1. Separate model effects from input effects

The two single-equity evaluations used 512-session input windows and common forecast origins within each equity. The comparison included TimesFM 3, 15 alternative configurations, and four simple baselines. Each configuration was scored on cumulative log returns at 1, 5, and 20 sessions.

| Five-session result | Baseline-normalized MAE | Interpretation |
| --- | ---: | --- |
| CLRO with comparison-stock inputs | 0.869 | Adding comparison stocks barely improved on the market-only setup, which scored 0.871. |
| MU with joint targets, earlier graph snapshot | 0.954 | The peer set came from a saved graph snapshot. |
| MU with joint targets, fresh graph snapshot | 0.941 | The peer set changed. Forecast dates, settings, and shared market observations matched. |
| MU with ETFs and VIX | 0.945 in both runs | The market-only control reproduced exactly. It also had lower quantile loss than the joint forecast. |

The best five-session ratios had descriptive **95% paired block-bootstrap intervals** of **0.603–1.183 on CLRO** and **0.847–1.024 on MU**. The bootstrap kept model and baseline errors paired on the same dates and sampled circular blocks of three origins. With 10 CLRO and 34 MU origins, both intervals included 1.0. The comparison inspected many model variants, and these intervals are unadjusted for that search. The two graph snapshots were selected retrospectively, so the MU comparison establishes sensitivity to peer inputs without establishing their historical availability.

## 2. Expand to 11 equities

The retrospective walk-forward panel used 192-session contexts and origins every 10 trading sessions. The 20-session labels overlap. Historical features included target OHLCV, SPY, IWM, QQQ, and VIX, with current news excluded. Ten equities contributed 19 origins each and YDDL contributed five. The comparison scored 3,705 alternative-model forecasts, alongside the TimesFM forecasts and baselines.

| Horizon | Best point MAE ratio | Best quantile-loss ratio | Point MAE winner without YDDL |
| --- | --- | --- | --- |
| 1 session | Historical drift **0.971** | Timestral 209M price **0.993** | ARIMA **0.994** |
| 5 sessions | Damped ETS **0.974** | Historical drift **0.995** | Damped ETS **0.972** |
| 20 sessions | Historical drift **0.949** | Damped ETS **0.945** | Damped ETS **0.963** |

The best five-session TimesFM 3 variant here, joint ETF targets, also scored **1.065** against unchanged price. At that horizon, ETS had about **8.5% less point error** than the joint variant, while its own quantile-loss ratio against unchanged price was **1.016**. Point accuracy and distribution quality led to different choices. The panel uses retrospective adjusted histories and has unknown overlap with foundation-model pretraining. Forecast errors provide evidence about prediction quality. Trading performance would also require execution, liquidity, and cost assumptions.

[Reproduce the point-error rankings](README.md#reproduce-the-rankings) · [Equity-level score export](artifacts/forecast_panel_normalized_mae_2026-11-02.csv)

## 3. Diagnose failure before adding complexity

The normalizer diagnostic reran TFT, DeepAR, and N-HiTS on the same reviewed sample, changing from one scale per supplied history to scaling per encoder window. This isolated one implementation choice without establishing out-of-sample generalization.

The panel's 192-observation histories, 64-session encoder, and 20-session decoder yielded 109 overlapping neural training windows. A batch size of 64 with the incomplete batch dropped meant **one optimizer step per epoch and ten steps per fit**. The market-feature tree fits had 37 features and **83 matured training rows** at the five-session horizon. Those counts limit what the comparison says about architecture, tuning, and sample efficiency.

A later diagnostic combined **90% ETS with 10% of another forecast** in cumulative log-return space. The weights were fixed, and all six blends used the same already inspected cases. Positive values below indicate less five-session MAE than ETS alone.

| Added forecast | MAE reduction vs ETS | Equities improved |
| --- | ---: | ---: |
| TimesFM 3 market inputs | −0.810% | 2 / 11 |
| TimesFM 3 joint ETF targets | −0.605% | 4 / 11 |
| Chronos-2 market inputs | −0.165% | 4 / 11 |
| N-HiTS price | +0.444% | 8 / 11 |
| Extra Trees market inputs | +0.605% | 8 / 11 |
| Timestral 5M market inputs | −0.221% | 6 / 11 |

The two observed gains are hypotheses for a frozen forward test. Selecting the best blend on this sample introduces selection bias. The diagnostic blended point forecasts and left quantile calibration separate.

## 4. Keep forward evidence separate

A distinct run retained **55 reviewed articles** and logged the source version, publication timing, and exact text that supported each related-stock selection. News selected numerical peer-history channels. The models used those histories as inputs. Price data ended October 30, 2026, and the inputs were fixed November 2. The comparison retained **359 forward model forecasts**. Forward outcomes and accuracy remain open in this portfolio.

## 5. Require point-in-time data and frozen selection

A later evaluation workflow in the full project takes explicit source-availability timestamps and an independent exchange calendar. The evaluator checks input cutoffs, purges labels that mature across split boundaries, groups equities by date, and keeps designated held-out equities out of model selection. The prospective accuracy study remains open.

```mermaid
flowchart TD
    A["Validate input availability at the forecast cutoff"] --> B["Select model and baseline on eligible validation data"]
    B --> C["Freeze configuration, coefficients, and input hashes"]
    C --> D["Score paired forecasts as final outcomes mature"]
```

| Guard | Check |
| --- | --- |
| Point-in-time availability | Require provenance for each input and record when an input is excluded. Keep outcome labels separate. |
| Temporal leakage | Require training targets to mature before validation, and validation targets before testing. Give overlapping labels a chronological gap. |
| Model-selection bias | Record the search budget, selected candidate, strongest simple baseline, and fixed configuration before reading final-period labels. |
| Matched testing | Score the same equity/date cases, report case coverage, and track both point error and interval quality. |
| Overlap and uncertainty | Resample paired date blocks, keeping all equities for each date together. Set block size to cover outcome overlap and adjust for the search budget when evaluating a promotion. |

The [comparison excerpt](comparison_excerpt.py) shows the original benchmark's feature-window and interval code. The later workflow adds the explicit availability and prospective-issuance checks described here. The excerpt assumes its caller has already enforced input availability.

## 6. Proposed research-agent environment

**Status.** Design proposal. The portfolio implements the benchmark replay and code examples above.

| Stage | Proposed agent tools and verifier behavior |
| --- | --- |
| Inspect | Read a frozen dataset manifest, allowed features, and past development scores. Every field carries its availability time and source version. |
| Run a hypothesis | Submit an input ablation, model configuration, or ETS residual correction. A trial returns paired development scores, exclusions, resource cost, and a run identifier. |
| Submit evidence | Return the hypothesis, settings, baseline, matched cases, and a short diagnosis. The agent can submit the simple baseline or abstain if the evidence is weak. |
| Score the frozen submission | The verifier rejects late features and over-budget runs, keeps final labels hidden from the agent, and scores a frozen submission on later dates and held-out equities. Evaluate error, eligible-case coverage, and the evidence trail together. |

A first task could ask whether one peer-data feature or a regularized ETS correction improves five-session error over ETS under a fixed trial budget. A trading version would need a separately specified simulator with fills, fees, market impact, and position constraints. [Benchmark artifact details](artifacts/README.md)
