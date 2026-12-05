"""Show forecast selection and final scoring on a synthetic two-stock panel."""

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
    """Use integer session times and purge validation outcomes that reach the final period."""
    if score_at < test_start:
        raise ValueError("The scoring cutoff must reach the final period")

    validation, final = [], []
    excluded = Counter()
    seen = set()
    for case in cases:
        key = (case.stock, case.origin)
        if key in seen:
            raise ValueError(f"Duplicate forecast case {key}")
        seen.add(key)
        if case.outcome_available_at <= case.origin:
            raise ValueError(f"Outcome must become available after its origin for {key}")

        if case.latest_input_at > case.origin:
            excluded["input became available after forecast origin"] += 1
        elif case.origin < test_start:
            if case.outcome_available_at < test_start:
                validation.append(case)
            else:
                excluded["validation outcome crossed the split"] += 1
        elif case.outcome_available_at <= score_at:
            final.append(case)
        else:
            excluded["final outcome was still pending"] += 1

    return validation, final, excluded


def score_methods(cases: Iterable[ForecastCase]) -> dict[str, float]:
    """Compute per-stock MAE ratios on paired rows and weight each stock equally."""
    by_stock = defaultdict(list)
    for case in cases:
        if not all(isfinite(value) for value in (case.actual, case.drift, case.model)):
            raise ValueError("Paired scoring requires finite forecasts and outcomes")
        by_stock[case.stock].append(case)
    if not by_stock:
        raise ValueError("The evaluation window has no eligible cases")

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
            raise ValueError(f"Unchanged-price MAE is zero for {stock}")
        for method, predict in forecasts.items():
            mae = mean(abs(case.actual - predict(case)) for case in rows)
            ratios[method].append(mae / unchanged_mae)

    return {method: mean(stock_ratios) for method, stock_ratios in ratios.items()}


def synthetic_cases() -> Iterable[ForecastCase]:
    for stock, trend in (("A", 0.010), ("B", -0.008)):
        for origin in range(1, 13):
            # The model signal reverses in the final period of this fixture.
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

    # The selected names are fixed before final outcomes are scored.
    final_scores = score_methods(final)
    print(f"Eligible paired cases  validation={len(validation)}  final={len(final)}")
    for reason, count in sorted(excluded.items()):
        print(f"Excluded {count} cases where {reason}")
    print("MAE divided by unchanged-price MAE  |  lower is better")
    print(f"{'Frozen method':<26} {'Validation':>10} {'Final':>10}")
    for method in dict.fromkeys((candidate, baseline, "unchanged")):
        print(f"{method:<26} {validation_scores[method]:>10.3f} {final_scores[method]:>10.3f}")
    if final_scores[candidate] >= final_scores[baseline]:
        print("The selected candidate failed to beat the selected simple baseline in the final period.")
    else:
        print("The selected candidate had lower final-period error in this synthetic fixture.")


if __name__ == "__main__":
    main()
