"""Rebuild the historical point-error rankings from the retained equity-level scores."""

import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
from statistics import mean


HORIZONS = (1, 5, 20)
DEFAULT_SOURCE = (
    Path(__file__).resolve().parent / "artifacts" / "forecast_panel_normalized_mae_2026-11-02.csv"
)


@dataclass(frozen=True)
class EquityScores:
    forecast_origins: int
    ratios: dict[int, float]


def read_scores(path: Path) -> dict[str, dict[str, EquityScores]]:
    methods: dict[str, dict[str, EquityScores]] = defaultdict(dict)
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        columns = {"method", "ticker", "forecast_origins", *(f"mae_ratio_{h}" for h in HORIZONS)}
        if not reader.fieldnames or not columns <= set(reader.fieldnames):
            raise ValueError("Expected the method, ticker, origin count, and three MAE-ratio columns")
        for row in reader:
            method, ticker = row["method"], row["ticker"]
            origins = int(row["forecast_origins"])
            ratios = {h: float(row[f"mae_ratio_{h}"]) for h in HORIZONS}
            if not method or not ticker or origins <= 0 or any(
                not isfinite(value) or value < 0 for value in ratios.values()
            ):
                raise ValueError(f"Invalid score for {method} on {ticker}")
            if ticker in methods[method]:
                raise ValueError(f"Duplicate score for {method} on {ticker}")
            methods[method][ticker] = EquityScores(origins, ratios)
    return dict(methods)


def panel_scores(
    methods: dict[str, dict[str, EquityScores]], *, exclude: set[str] | None = None
) -> dict[str, dict[int, float]]:
    """Average normalized MAE over the same equities, with equal equity weight."""
    reference = methods.get("unchanged", {})
    if not reference or any(
        value != 1 for row in reference.values() for value in row.ratios.values()
    ):
        raise ValueError("Expected unchanged-price reference rows with ratio 1")
    excluded = exclude or set()
    if excluded - reference.keys():
        raise ValueError("Unknown equity in exclusions")
    included = sorted(reference.keys() - excluded)
    if not included:
        raise ValueError("At least one equity is required")

    results = {}
    for method, scores in methods.items():
        if scores.keys() != reference.keys():
            raise ValueError(f"Equity coverage differs from the baseline for {method}")
        for ticker, row in scores.items():
            if row.forecast_origins != reference[ticker].forecast_origins:
                raise ValueError(f"Forecast count differs from the baseline for {method} on {ticker}")
        results[method] = {
            h: mean(scores[ticker].ratios[h] for ticker in included) for h in HORIZONS
        }
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--exclude", action="append", default=[], metavar="TICKER")
    args = parser.parse_args()
    excluded = set(args.exclude)
    results = panel_scores(read_scores(args.input), exclude=excluded)

    if excluded:
        print(f"Excluded equities  {', '.join(sorted(excluded))}")
    print("Baseline-normalized MAE  |  unchanged price = 1.000  |  lower is better")
    for horizon in HORIZONS:
        winner = min(results, key=lambda method: (results[method][horizon], method))
        label = "1 session" if horizon == 1 else f"{horizon} sessions"
        print(f"{label:<11} {winner:<25} {results[winner][horizon]:.3f}")
    print(f"\n{'Method':<25} {'1 session':>10} {'5 sessions':>10} {'20 sessions':>11}")
    for method in sorted(results, key=lambda name: (results[name][5], name)):
        scores = " ".join(f"{results[method][h]:>10.3f}" for h in HORIZONS)
        print(f"{method:<25} {scores}")


if __name__ == "__main__":
    main()
