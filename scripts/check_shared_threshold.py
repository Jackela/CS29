"""Replay bounded checks of the shared-threshold policy using exact weights."""

import argparse
import json
import sys
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import product
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs" / "shared-threshold-results.json"
sys.path.insert(0, str(ROOT))

from shared_threshold import SharedThresholdPolicy


SMALL_GRID = 4
DEFAULT_GRID = 1024
MAX_REQUESTS = 7
ITEMS = (1, 2)
EXTRA_PRICES = ((2, 6, 7), (6, 2, 7))


def offline_optimum(requests, prices):
    """Minimize cost request by request over the four ownership masks."""
    costs = {0: 0}
    for item in requests:
        next_costs = {}
        for owned, paid in costs.items():
            if owned & item:
                choices = ((owned, paid),)
            else:
                choices = (
                    (owned, paid + 1),
                    (owned | item, paid + prices[item - 1]),
                    (3, paid + prices[2]),
                )
            for new_owned, new_paid in choices:
                next_costs[new_owned] = min(next_costs.get(new_owned, new_paid), new_paid)
        costs = next_costs
    return min(costs.values())


def replay(prices, requests, threshold):
    policy = SharedThresholdPolicy(*prices, threshold=threshold)
    for item in requests:
        policy.step(item)
    return policy.cost


def threshold_grid(size):
    """Build the theoretical discrete law independently of the policy sampler."""
    base = 2 * size
    weights = tuple((base + 1) ** (j - 1) * base ** (size - j) for j in range(1, size + 1))
    bound_numerator = (base + 1) ** size
    normalizer = bound_numerator - base**size
    if sum(weights) != normalizer:
        raise AssertionError(f"Invalid weight normalization for grid {size}")
    thresholds = tuple(Fraction(j, size) for j in range(1, size + 1))
    return tuple(zip(thresholds, weights, strict=True)), normalizer, bound_numerator


def check_trace(prices, requests, grid):
    thresholds, normalizer, bound_numerator = grid
    optimum = offline_optimum(requests, prices)
    b1, b2, bundle = prices
    formula = min(bundle, min(requests.count(1), b1) + min(requests.count(2), b2))
    if optimum != formula:
        raise AssertionError(f"Offline costs differ for {prices}, {requests}: {optimum} != {formula}")

    costs = [replay(prices, requests, threshold) for threshold, _ in thresholds]
    weighted_cost = 0
    for (threshold, weight), cost in zip(thresholds, costs, strict=True):
        if type(cost) is not int or cost < optimum:
            raise AssertionError(f"Invalid cost for {prices}, {requests}, threshold {threshold}: {cost}")
        weighted_cost += weight * cost

    deterministic = costs[-1]  # The final grid threshold is exactly 1.
    if deterministic > 3 * optimum:
        raise AssertionError(f"Deterministic bound failed for {prices}, {requests}: {deterministic}")
    if weighted_cost > bound_numerator * optimum:
        raise AssertionError(f"Expected bound failed for {prices}, {requests}")

    return optimum, deterministic, Fraction(weighted_cost, normalizer)


def decimal(value):
    """Report a fixed decimal precision after all checks have used exact arithmetic."""
    value = Fraction(value)
    with localcontext() as context:
        context.prec = 40
        return format(Decimal(value.numerator) / Decimal(value.denominator), ".12f")


def check_exhaustive():
    grid = threshold_grid(SMALL_GRID)
    prices_to_check = (*product(range(1, 5), range(1, 5), range(1, 7)), *EXTRA_PRICES)
    traces = [
        requests
        for length in range(MAX_REQUESTS + 1)
        for requests in product(ITEMS, repeat=length)
    ]
    counts = {"zero_demand": 0, "one_item_requested": 0, "both_items_requested": 0}
    maximum_deterministic = maximum_expected = Fraction(-1)

    for prices in prices_to_check:
        for requests in traces:
            optimum, deterministic, expected = check_trace(prices, requests, grid)
            if not requests:
                counts["zero_demand"] += 1
                continue
            if 1 in requests and 2 in requests:
                counts["both_items_requested"] += 1
            else:
                counts["one_item_requested"] += 1
            deterministic_ratio = Fraction(deterministic, optimum)
            expected_ratio = expected / optimum
            if deterministic_ratio > maximum_deterministic:
                maximum_deterministic = deterministic_ratio
                deterministic_example = {"prices": prices, "requests": requests}
            if expected_ratio > maximum_expected:
                maximum_expected = expected_ratio
                expected_example = {"prices": prices, "requests": requests}

    checked = sum(counts.values())
    return {
        "grid_size": SMALL_GRID,
        "expected_ratio_bound": decimal(Fraction(grid[2], grid[1])),
        "price_grid_inclusive": {"first_item": [1, 4], "second_item": [1, 4], "bundle": [1, 6]},
        "additional_price_triples": EXTRA_PRICES,
        "maximum_request_count": MAX_REQUESTS,
        "price_triples": len(prices_to_check),
        "price_and_trace_pairs_checked": checked,
        "fixed_threshold_replays": SMALL_GRID * checked,
        **counts,
        "maximum_deterministic_ratio": {"ratio": decimal(maximum_deterministic), **deterministic_example},
        "maximum_expected_ratio": {"ratio": decimal(maximum_expected), **expected_example},
    }


def check_hand_traces():
    cases = (
        (
            (3, 5, 4), (1, 1, 1, 2, 2),
            ("rent", "rent", "buy_item", "buy_bundle", "covered"), 4, 9,
        ),
        (
            (2, 6, 7), (1, 2, 2, 2, 2, 2, 2),
            ("rent",) * 6 + ("buy_bundle",), 7, 13,
        ),
        (
            (2, 3, 7), (1, 1, 2, 2, 2, 1, 2),
            ("rent", "buy_item", "rent", "rent", "buy_item", "covered", "covered"), 5, 8,
        ),
    )
    results = []
    for prices, requests, expected_actions, optimum, expected_cost in cases:
        policy = SharedThresholdPolicy(*prices)
        actions = tuple(policy.step(item) for item in requests)
        actual = (actions, offline_optimum(requests, prices), policy.cost)
        expected = (expected_actions, optimum, expected_cost)
        if actual != expected:
            raise AssertionError(f"Hand trace for {prices}, {requests}: expected {expected}, got {actual}")
        results.append({
            "prices": prices,
            "requests": requests,
            "actions": actions,
            "optimum": optimum,
            "cost": policy.cost,
        })
    return results


def check_default_grid(hand_traces):
    grid = threshold_grid(DEFAULT_GRID)
    cases = [("zero_demand", (2, 6, 7), ())]
    for number, hand_trace in enumerate(hand_traces, start=1):
        cases.append((f"hand_trace_{number}", hand_trace["prices"], ((hand_trace["requests"], 1),)))
    for length in (8, 100, 1000):
        blocks = (((1, 2), 5), ((2,), length - 5))
        cases.append((f"legacy_demand_{length}", (2, 6, 7), blocks))
    for length in (3, 30, 300, DEFAULT_GRID + 1):
        blocks = (((1,), length - 1), ((2,), 1))
        cases.append((f"approaching_bound_{length}", (length - 1, length - 1, length), blocks))

    results = {}
    for name, prices, blocks in cases:
        requests = tuple(item for pattern, count in blocks for item in pattern * count)
        optimum, deterministic, expected = check_trace(prices, requests, grid)
        results[name] = {
            "prices": prices,
            "request_blocks": [{"pattern": pattern, "repeat": count} for pattern, count in blocks],
            "request_count": len(requests),
            "optimum": optimum,
            "deterministic_cost": deterministic,
            "deterministic_ratio": decimal(Fraction(deterministic, optimum)) if optimum else None,
            "expected_cost": decimal(expected),
            "expected_ratio": decimal(expected / optimum) if optimum else None,
        }
    return {
        "grid_size": DEFAULT_GRID,
        "expected_ratio_bound": decimal(Fraction(grid[2], grid[1])),
        "fixed_threshold_replays": DEFAULT_GRID * len(results),
        "traces": results,
    }


def make_evidence():
    hand_traces = check_hand_traces()
    return {
        "status": "passed",
        "price_order": ["first_item", "second_item", "bundle"],
        "deterministic_ratio_bound": 3,
        "zero_demand": "Both costs are zero. Ratios are undefined and omitted from maxima.",
        "request_blocks": "Concatenate each block's pattern the stated number of times, in order.",
        "rounding": "Decimals are shown to 12 places. All bound checks use exact integers.",
        "hand_traces_at_threshold_one": hand_traces,
        "exhaustive_checks": check_exhaustive(),
        "default_grid_checks": check_default_grid(hand_traces),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--refresh", action="store_true", help="regenerate the checked-in evidence file")
    mode.add_argument("--stdout", action="store_true", help="print the regenerated evidence without writing it")
    args = parser.parse_args()

    evidence = make_evidence()
    rendered = json.dumps(evidence, indent=2) + "\n"
    if args.stdout:
        print(rendered, end="")
        return
    if args.refresh:
        EVIDENCE.write_text(rendered, encoding="utf-8")
    elif not EVIDENCE.is_file() or EVIDENCE.read_text(encoding="utf-8") != rendered:
        raise SystemExit("Shared-threshold evidence differs. Review --stdout, then update with --refresh.")

    exhaustive = evidence["exhaustive_checks"]["price_and_trace_pairs_checked"]
    representative = len(evidence["default_grid_checks"]["traces"])
    print(f"Shared-threshold evidence verified ({exhaustive} exhaustive pairs, {representative} default-grid traces).")


if __name__ == "__main__":
    main()
