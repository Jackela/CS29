"""Shared-threshold policy for two-item online ski rental with unit requests."""

import random
from fractions import Fraction


class SharedThresholdPolicy:
    """Rent at unit cost or buy at the given positive integer prices.

    Fix an exact threshold in (0, 1] before the first request. Each request
    updates the current item's capped demand before testing the bundle and
    individual purchase thresholds. A purchase covers the triggering request.
    """

    def __init__(
        self, b1: int, b2: int, bundle: int, *, threshold: Fraction | int = Fraction(1)
    ) -> None:
        for name, price in (("b1", b1), ("b2", b2), ("bundle", bundle)):
            if type(price) is not int or price <= 0:
                raise ValueError(f"{name} must be a positive integer")
        if isinstance(threshold, bool) or not isinstance(threshold, (int, Fraction)):
            raise ValueError("threshold must be an integer or Fraction in (0, 1]")
        if not 0 < threshold <= 1:
            raise ValueError("threshold must be in (0, 1]")

        self._prices = (b1, b2)
        self._bundle_price = bundle
        self._threshold = Fraction(threshold)
        self._scaled_capped_counts = [0, 0]
        self._items_owned = [False, False]
        self._bundle_owned = False
        self._cost = 0

    @classmethod
    def randomized(
        cls, b1: int, b2: int, bundle: int, *, rng=None, grid_size: int = 1024
    ) -> "SharedThresholdPolicy":
        """Sample one exact grid threshold using a source with randrange(stop)."""
        policy = cls(b1, b2, bundle)
        policy._threshold = _sample_threshold(grid_size, random if rng is None else rng)
        return policy

    @property
    def threshold(self) -> Fraction:
        return self._threshold

    @property
    def cost(self) -> int:
        return self._cost

    def step(self, item: int) -> str:
        """Serve one request and return rent, buy_item, buy_bundle, or covered."""
        if type(item) is not int or item not in (1, 2):
            raise ValueError("item must be the integer 1 or 2")

        index = item - 1
        if self._bundle_owned or self._items_owned[index]:
            return "covered"

        numerator = self._threshold.numerator
        denominator = self._threshold.denominator
        item_target = numerator * self._prices[index]
        # Multiply demand and both thresholds by the common denominator.
        self._scaled_capped_counts[index] = min(
            self._scaled_capped_counts[index] + denominator, item_target
        )

        if sum(self._scaled_capped_counts) >= numerator * self._bundle_price:
            self._bundle_owned = True
            self._cost += self._bundle_price
            return "buy_bundle"
        if self._scaled_capped_counts[index] == item_target:
            self._items_owned[index] = True
            self._cost += self._prices[index]
            return "buy_item"

        self._cost += 1
        return "rent"


def _sample_threshold(grid_size: int, rng) -> Fraction:
    if type(grid_size) is not int or grid_size <= 0:
        raise ValueError("grid_size must be a positive integer")
    randrange = getattr(rng, "randrange", None)
    if not callable(randrange):
        raise ValueError("rng must provide randrange(stop)")

    b = 2 * grid_size
    a = b + 1
    base_power = b**grid_size
    total = a**grid_size - base_power
    draw = randrange(total)
    if type(draw) is not int or not 0 <= draw < total:
        raise ValueError("rng.randrange(stop) must return an integer in [0, stop)")

    # Summing the first j weights telescopes to a**j * b**(M-j) - b**M.
    # Find the first index whose cumulative weight strictly exceeds the draw.
    low, high = 1, grid_size
    target = draw + base_power
    while low < high:
        middle = (low + high) // 2
        if a**middle * b ** (grid_size - middle) > target:
            high = middle
        else:
            low = middle + 1
    return Fraction(low, grid_size)
