import math
import unittest

from ski_rental_algorithms import AdaptiveHybridRandomAlgorithm, OptimalOfflineAlgorithm


PRICES = (2, 6, 7)
DAY_ONE_BUNDLE_BOUNDARY = (2 / 7) ** (7 / 8)
DAY_TWO_BUNDLE_BOUNDARY = (4 / 7) ** (7 / 8)


def draw_cdf(x):
    return math.expm1(x) / math.expm1(1)


class TestLegacyAdaptiveCounterexample(unittest.TestCase):
    def test_cost_on_both_sides_of_each_boundary(self):
        duration = 100
        epsilon = 1e-8
        cases = (
            (0, 9),
            (DAY_ONE_BUNDLE_BOUNDARY - epsilon, 9),
            (DAY_ONE_BUNDLE_BOUNDARY + epsilon, duration + 3),
            (0.5 - epsilon, duration + 3),
            (0.5 + epsilon, 11),
            (DAY_TWO_BUNDLE_BOUNDARY - epsilon, 11),
            (DAY_TWO_BUNDLE_BOUNDARY + epsilon, duration + 4),
            (1, duration + 4),
        )
        for x, expected in cases:
            with self.subTest(x=x):
                algorithm = AdaptiveHybridRandomAlgorithm(
                    *PRICES, 5, duration, u_value=draw_cdf(x)
                )
                self.assertEqual(algorithm.run(), expected)

    def test_expected_ratio_grows_with_second_item_duration(self):
        boundaries = (0, DAY_ONE_BUNDLE_BOUNDARY, 0.5, DAY_TWO_BUNDLE_BOUNDARY, 1)
        for duration, expected_ratio in ((100, 10.1798884721), (1000, 94.3287273760)):
            with self.subTest(duration=duration):
                expected_cost = 0
                for left, right in zip(boundaries, boundaries[1:]):
                    probability = draw_cdf(right) - draw_cdf(left)
                    algorithm = AdaptiveHybridRandomAlgorithm(
                        *PRICES, 5, duration, u_value=draw_cdf((left + right) / 2)
                    )
                    expected_cost += probability * algorithm.run()

                optimum = OptimalOfflineAlgorithm(*PRICES, 5, duration).run()
                self.assertEqual(optimum, 7)
                self.assertAlmostEqual(expected_cost / optimum, expected_ratio, places=9)

    def test_future_demand_changes_day_two_decision(self):
        u = 0.75
        shorter = AdaptiveHybridRandomAlgorithm(*PRICES, 3, 20, u_value=u)
        longer = AdaptiveHybridRandomAlgorithm(*PRICES, 5, 20, u_value=u)

        with self.assertLogs("ski_rental_algorithms", level="DEBUG") as short_logs:
            self.assertEqual(shorter.run(), 23)
        with self.assertLogs("ski_rental_algorithms", level="DEBUG") as long_logs:
            self.assertEqual(longer.run(), 24)

        self.assertIn(
            "DEBUG:ski_rental_algorithms:Guard activated: 24.0 > 23.0", short_logs.output
        )
        self.assertIn(
            "DEBUG:ski_rental_algorithms:Decision at t=2: buy_item1 with cost 24.0",
            long_logs.output,
        )
