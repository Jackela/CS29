"""Run the repository's tests and bounded checks using the standard library."""
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from ski_rental_algorithms import (
    AdaptiveHybridRandomAlgorithm,
    CorrelatedRandomAlgorithm,
    OptimalOfflineAlgorithm,
)


def check_legacy_grid():
    checked = 0
    for prices in [(10, 100, 11), (10, 50, 100), (50, 100, 80), (20, 40, 55)]:
        b1, b2, bundle = prices
        for d1 in (0, 1, 5, 20, 60):
            for d2 in (0, 1, 10, 30, 100):
                optimum = min(bundle, min(d1, b1) + min(d2, b2))
                args = (*prices, d1, d2)
                if OptimalOfflineAlgorithm(*args).run() != optimum:
                    raise AssertionError(f"Incorrect offline cost for {args}")
                for u in (0.0, 0.1, 0.5, 0.9, 1.0):
                    for algorithm, kwargs in (
                        (AdaptiveHybridRandomAlgorithm, {"u_value": u}),
                        (CorrelatedRandomAlgorithm, {"x_value": u}),
                    ):
                        cost = algorithm(*args, **kwargs).run()
                        replay = algorithm(*args, **kwargs).run()
                        if cost != replay or not math.isfinite(cost) or cost < optimum:
                            raise AssertionError(f"{algorithm.__name__}: {args}, draw {u}, costs {cost}, {replay}, OPT {optimum}")
                        checked += 1
    return checked


if __name__ == "__main__":
    subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=ROOT,
        check=True,
    )
    subprocess.run(
        [sys.executable, "scripts/check_shared_threshold.py"],
        cwd=ROOT, stdout=sys.stderr, check=True,
    )
    print(json.dumps({
        "status": "passed",
        "legacy_fixed_input_checks": check_legacy_grid(),
        "legacy_counterexample": "docs/legacy-analysis.md",
        "online_evidence": "docs/shared-threshold-results.json",
    }, indent=2))
