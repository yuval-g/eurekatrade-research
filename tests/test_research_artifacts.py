"""Regression checks for the released score export and comparison excerpt."""

import copy
import unittest

import numpy as np

from comparison_excerpt import paired_interval, supervised_table
from reproduce_panel import DEFAULT_SOURCE, HORIZONS, EquityScores, panel_scores, read_scores


class PanelReproductionTests(unittest.TestCase):
    def test_rankings_match_retained_report(self):
        scores = read_scores(DEFAULT_SOURCE)
        self.assertEqual(len(scores), 27)
        self.assertEqual(len(scores["unchanged"]), 11)
        for excluded, expected in (
            (set(), (("drift", 0.971), ("ets_price", 0.974), ("drift", 0.949))),
            ({"YDDL"}, (("arima_price", 0.994), ("ets_price", 0.972), ("ets_price", 0.963))),
        ):
            with self.subTest(excluded=excluded):
                results = panel_scores(scores, exclude=excluded)
                leaders = []
                for horizon in HORIZONS:
                    winner = min(results, key=lambda method: results[method][horizon])
                    leaders.append((winner, round(results[winner][horizon], 3)))
                self.assertEqual(tuple(leaders), expected)

    def test_equal_equity_weight_and_origin_count_check(self):
        reference = {
            "A": EquityScores(19, dict.fromkeys(HORIZONS, 1.0)),
            "B": EquityScores(5, dict.fromkeys(HORIZONS, 1.0)),
        }
        candidate = {
            "A": EquityScores(19, dict.fromkeys(HORIZONS, 0.5)),
            "B": EquityScores(5, dict.fromkeys(HORIZONS, 1.5)),
        }
        scores = panel_scores({"unchanged": reference, "candidate": candidate})
        self.assertEqual(scores["candidate"], dict.fromkeys(HORIZONS, 1.0))
        candidate["B"] = EquityScores(4, candidate["B"].ratios)
        with self.assertRaisesRegex(ValueError, "Forecast count differs"):
            panel_scores({"unchanged": reference, "candidate": candidate})


class TemporalComparisonTests(unittest.TestCase):
    @staticmethod
    def supplied_window():
        levels = np.sin(np.arange(200) / 10) * 0.1 + np.arange(200) * 0.001
        return {
            "targets": [levels.tolist()],
            "past_only_covariates": [np.arange(200).tolist()],
        }

    def test_training_targets_mature_before_calibration(self):
        window = self.supplied_window()
        for horizon in HORIZONS:
            with self.subTest(horizon=horizon):
                table = supervised_table(window, horizon)
                self.assertLess(
                    table["last_training_label_position"], table["first_calibration_position"]
                )
                self.assertEqual(table["last_calibration_label_position"], 199)

    def test_later_calibration_data_cannot_change_training_rows(self):
        window = self.supplied_window()
        original = supervised_table(window, 20)
        changed = copy.deepcopy(window)
        boundary = original["first_calibration_position"]
        changed["targets"][0][boundary:] = [100.0] * (200 - boundary)
        changed["past_only_covariates"][0][boundary:] = [1000.0] * (200 - boundary)
        rerun = supervised_table(changed, 20)
        self.assertEqual(rerun["x_train"], original["x_train"])
        self.assertEqual(rerun["y_train"], original["y_train"])

    def test_block_bootstrap_preserves_pairs(self):
        reference = [1, 2, 3, 4, 5, 6]
        self.assertEqual(paired_interval(reference, reference), [1.0, 1.0])
        self.assertEqual(paired_interval([2 * error for error in reference], reference), [2.0, 2.0])
