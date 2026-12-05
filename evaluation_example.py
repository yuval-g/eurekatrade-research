"""Show how to score made-up forecasts. The original research used TimesFM 3."""

from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from math import isfinite
from statistics import mean


@dataclass(frozen=True)
class ForecastCase:
    stock: str
    origin: int
    latest_input_at: int
    outcome_available_at: int
    actual: float
    drift: float
    model: float


def split_cases(
    cases: Iterable[ForecastCase], *, test_start: int, score_at: int
) -> tuple[list[ForecastCase], list[ForecastCase], Counter[str]]:
    """Keep cases whose inputs and results arrived in time for each round."""
    if score_at < test_start:
        raise ValueError("The scoring date must be on or after the start of the final test")

    validation, final = [], []
    excluded = Counter()
    seen = set()
    for case in cases:
        key = (case.stock, case.origin)
        if key in seen:
            raise ValueError(f"Duplicate forecast case {key}")
        seen.add(key)
        if case.outcome_available_at <= case.origin:
            raise ValueError(f"The actual result must arrive after the forecast date for {key}")

        if case.latest_input_at > case.origin:
            excluded["an input arrived after the forecast date"] += 1
        elif case.origin < test_start:
            if case.outcome_available_at < test_start:
                validation.append(case)
            else:
                excluded["the practice result arrived during or after the final test"] += 1
        elif case.outcome_available_at <= score_at:
            final.append(case)
        else:
            excluded["the final result had yet to arrive"] += 1

    return validation, final, excluded


def score_methods(cases: Iterable[ForecastCase]) -> dict[str, float]:
    """Measure forecast misses on the same dates and give each stock equal weight."""
    by_stock = defaultdict(list)
    for case in cases:
        if not all(isfinite(value) for value in (case.actual, case.drift, case.model)):
            raise ValueError("Every forecast and actual result must be a finite number")
        by_stock[case.stock].append(case)
    if not by_stock:
        raise ValueError("This round has no forecasts we can score")

    forecasts = {
        "unchanged": lambda case: 0.0,
        "drift": lambda case: case.drift,
        "half model, half drift": lambda case: (case.model + case.drift) / 2,
        "model": lambda case: case.model,
    }
    ratios = defaultdict(list)
    for stock, rows in by_stock.items():
        unchanged_mae = mean(abs(case.actual) for case in rows)
        if unchanged_mae == 0:
            raise ValueError(f"The price-stays-the-same forecast has zero error for {stock}")
        for method, predict in forecasts.items():
            mae = mean(abs(case.actual - predict(case)) for case in rows)
            ratios[method].append(mae / unchanged_mae)

    return {method: mean(stock_ratios) for method, stock_ratios in ratios.items()}


def synthetic_cases() -> Iterable[ForecastCase]:
    for stock, trend in (("A", 0.010), ("B", -0.008)):
        for origin in range(1, 13):
            # In this made-up example, the model starts guessing in the wrong direction.
            synthetic_signal = trend if origin < 8 else -trend
            yield ForecastCase(
                stock=stock,
                origin=origin,
                latest_input_at=origin + 1 if stock == "A" and origin in (4, 10) else origin,
                outcome_available_at=origin + 2,
                actual=trend + (origin % 3 - 1) * 0.001,
                drift=0.65 * trend,
                model=synthetic_signal,
            )


def main() -> None:
    validation, final, excluded = split_cases(synthetic_cases(), test_start=8, score_at=13)
    validation_scores = score_methods(validation)
    candidate = min(("half model, half drift", "model"), key=validation_scores.__getitem__)
    baseline = min(("unchanged", "drift"), key=validation_scores.__getitem__)

    # Lock in both methods before looking at the final scores.
    final_scores = score_methods(final)
    names = {
        "unchanged": "Price stays the same",
        "drift": "Historical drift",
        "half model, half drift": "Half model, half drift",
        "model": "Made-up model forecast",
    }

    print("Forecast scoring demo with made-up data")
    print("The original research ran TimesFM 3. This demo only scores made-up forecasts.")
    print(f"Forecasts scored  |  Practice round {len(validation)}  |  Final test {len(final)}")
    for reason, count in sorted(excluded.items()):
        print(f"Skipped {count} forecasts because {reason}.")
    print("\nError score  |  100 matches unchanged price  |  Lower is better")
    print(f"{'Forecast method':<26} {'Practice round':>14} {'Final test':>12}")
    for method in dict.fromkeys((candidate, baseline, "unchanged")):
        practice_error = 100 * validation_scores[method]
        final_error = 100 * final_scores[method]
        print(f"{names[method]:<26} {practice_error:>14.1f} {final_error:>12.1f}")
    if final_scores[candidate] >= final_scores[baseline]:
        print("\nThe model we picked in practice could not beat the simple forecast in the final test.")
    else:
        print("\nThe model we picked in practice scored better than the simple forecast in the final test.")


if __name__ == "__main__":
    main()
