# Benchmark artifacts

The November 2, 2026 score CSV is derived from the original EurekaTrade report export `forecast_panel_errors_by_model_2026-11-02.csv`. For each equity and horizon, we divided the recorded method MAE by the recorded unchanged-price MAE. The export keeps the method name, ticker, forecast count, and three ratios. It contains **297 rows for 27 distinct scored methods across 11 equities**. The original TimesFM peers variant used the same inputs and produced identical scores as the market variant in this panel, so the release lists that configuration once.

The score export contains aggregate evaluation metrics. The full project retains the aligned market bars, VIX series, individual forecasts and observed outcomes, article captures, checkpoints, orchestration, and run manifests. The original runner prepared hashed requests from retained captures, dispatched model workers, and checked that forecasts matched the same equity and origin before scoring. The replay here checks equity coverage and reported origin counts and rebuilds the final ranking from the retained aggregates. Forecast-level pairing, quantile scores, and confidence intervals would require the original run artifacts.

## Actual comparison code

`comparison_excerpt.py` contains the original `supervised_table` and `paired_interval` routines from EurekaTrade's `comparison.py`. The first builds past-only features and places a horizon-sized gap before calibration, so training targets mature before calibration begins. The second computes a descriptive confidence interval from per-origin errors paired with their baseline. The excerpt uses NumPy and accepts caller-supplied inputs. The unit tests use deterministic inputs to check the time boundaries and confirm that the resampling preserves paired errors.

Run the tests in a Python environment with NumPy installed.

```bash
python3 -m pip install numpy
python3 -m unittest discover -s tests -v
```

## Source terms

The release contains research-authored comparative statistics and evaluation code. The provider histories and TimesFM 3 model package remain in the full project. Source terms apply to direct access and reuse of that original material. [Alpaca market data terms](https://alpaca.markets/disclosures/market-data) · [Cboe VIX history](https://www.cboe.com/tradable-products/vix/vix-historical-data/) · [TimesFM 3 license](https://huggingface.co/google/timesfm-3.0-pytorch/blob/main/LICENSE)
