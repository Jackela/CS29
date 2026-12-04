import random
import unittest
from fractions import Fraction

from shared_threshold import SharedThresholdPolicy


class FixedDraw:
    def __init__(self, draw):
        self.draw = draw
        self.stops = []

    def randrange(self, stop):
        self.stops.append(stop)
        return self.draw


class SharedThresholdPolicyTests(unittest.TestCase):
    def test_bundle_has_priority_when_both_thresholds_are_met(self):
        policy = SharedThresholdPolicy(2, 2, 4)

        self.assertEqual(policy.threshold, Fraction(1))
        self.assertEqual(policy.cost, 0)
        self.assertEqual(
            [policy.step(item) for item in (1, 1, 2, 2, 1, 2)],
            ["rent", "buy_item", "rent", "buy_bundle", "covered", "covered"],
        )
        self.assertEqual(policy.cost, 8)

    def test_fractional_cap_survives_free_covered_requests(self):
        policy = SharedThresholdPolicy(3, 7, 6, threshold=Fraction(1, 2))

        self.assertEqual([policy.step(1), policy.step(1)], ["rent", "buy_item"])
        self.assertEqual(policy.cost, 4)
        for _ in range(4):
            self.assertEqual(policy.step(1), "covered")
        self.assertEqual(policy.cost, 4)
        self.assertEqual(policy.step(2), "rent")
        self.assertEqual(policy.step(2), "buy_bundle")
        self.assertEqual(policy.cost, 11)

    def test_common_prefix_produces_same_actions_before_divergent_suffixes(self):
        first = SharedThresholdPolicy(3, 6, 5)
        second = SharedThresholdPolicy(3, 6, 5)

        for item in (1, 2, 1):
            self.assertEqual(first.step(item), "rent")
            self.assertEqual(second.step(item), "rent")
            self.assertEqual(first.cost, second.cost)
        self.assertEqual([first.step(1), first.step(1)], ["buy_item", "covered"])
        self.assertEqual([second.step(2), second.step(2)], ["rent", "buy_bundle"])
        self.assertEqual((first.cost, second.cost), (6, 9))

    def test_undiscounted_and_more_expensive_bundles(self):
        for bundle, fourth_action, final_cost in (
            (4, "buy_bundle", 8),
            (5, "buy_item", 6),
        ):
            with self.subTest(bundle=bundle):
                policy = SharedThresholdPolicy(2, 2, bundle)
                self.assertEqual(
                    [policy.step(item) for item in (1, 2, 1, 2, 1, 2)],
                    ["rent", "rent", "buy_item", fourth_action, "covered", "covered"],
                )
                self.assertEqual(policy.cost, final_cost)

    def test_large_integer_prices_and_nearly_integral_thresholds(self):
        denominator = 2**64 + 1
        price = denominator + 1
        policy = SharedThresholdPolicy(
            price, 2 * denominator + 1, 100 * denominator,
            threshold=Fraction(1, denominator),
        )

        self.assertEqual([policy.step(1) for _ in range(3)], ["rent", "buy_item", "covered"])
        self.assertIs(type(policy.cost), int)
        self.assertEqual(policy.cost, 1 + price)

    def test_every_draw_on_small_grids_has_exact_weight(self):
        for weights in ((1,), (4, 5), (36, 42, 49)):
            grid_size = len(weights)
            expected = [
                Fraction(index, grid_size)
                for index, weight in enumerate(weights, start=1)
                for _ in range(weight)
            ]
            for draw, threshold in enumerate(expected):
                with self.subTest(grid_size=grid_size, draw=draw):
                    rng = FixedDraw(draw)
                    policy = SharedThresholdPolicy.randomized(
                        2, 3, 4, rng=rng, grid_size=grid_size
                    )
                    self.assertEqual(policy.threshold, threshold)
                    self.assertEqual(rng.stops, [len(expected)])

    def test_seed_zero_replays_default_grid_and_request_history(self):
        first = SharedThresholdPolicy.randomized(6, 7, 10, rng=random.Random(0))
        second = SharedThresholdPolicy.randomized(6, 7, 10, rng=random.Random(0))

        self.assertIsInstance(first.threshold, Fraction)
        self.assertIn(first.threshold * 1024, range(1, 1025))
        self.assertEqual(first.threshold, second.threshold)
        for item in (1, 1, 2, 1, 2, 2, 1, 2, 1):
            self.assertEqual(first.step(item), second.step(item))
            self.assertEqual(first.cost, second.cost)

    def test_invalid_prices_thresholds_grid_sizes_and_rngs(self):
        source = FixedDraw(0)
        for invalid_price in (0, -1, 1.0, Fraction(1), True, "1", None):
            for index in range(3):
                with self.subTest(invalid_price=invalid_price, index=index):
                    prices = [1, 1, 1]
                    prices[index] = invalid_price
                    with self.assertRaises(ValueError):
                        SharedThresholdPolicy(*prices)
                    with self.assertRaises(ValueError):
                        SharedThresholdPolicy.randomized(*prices, rng=source)
        for threshold in (0, Fraction(-1, 2), Fraction(3, 2), 1.0, True, "1/2", None):
            with self.subTest(threshold=threshold), self.assertRaises(ValueError):
                SharedThresholdPolicy(1, 1, 1, threshold=threshold)
        for grid_size in (0, -1, 2.0, True, "2", None):
            with self.subTest(grid_size=grid_size), self.assertRaises(ValueError):
                SharedThresholdPolicy.randomized(1, 1, 1, rng=source, grid_size=grid_size)
        self.assertEqual(source.stops, [])
        for rng in (object(), FixedDraw(-1), FixedDraw(1), FixedDraw(0.0), FixedDraw(False)):
            with self.subTest(rng=rng), self.assertRaises(ValueError):
                SharedThresholdPolicy.randomized(1, 1, 1, rng=rng, grid_size=1)

    def test_invalid_requests_leave_the_policy_state_unchanged(self):
        policy = SharedThresholdPolicy(3, 3, 4)
        for item, action, cost in (
            (1, "rent", 1),
            (1, "rent", 2),
            (1, "buy_item", 5),
            (2, "buy_bundle", 9),
            (2, "covered", 9),
        ):
            previous_cost = policy.cost
            for invalid_item in (0, -1, 3, 1.0, Fraction(1), True, "2", None):
                with self.subTest(invalid_item=invalid_item), self.assertRaises(ValueError):
                    policy.step(invalid_item)
                self.assertEqual(policy.cost, previous_cost)
            self.assertEqual(policy.step(item), action)
            self.assertEqual(policy.cost, cost)
