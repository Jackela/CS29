# Two-level ski rental

The [CS29 project brief](CS29.pdf) asks how to serve requests as they arrive when the choices are to rent an item, buy it for life, or buy the entire bundle. Each rental costs one unit. Performance is measured against the cheapest strategy that knows the complete request sequence.

## Serve requests online

The shared-threshold policy serves each request using the prices, ownership and demand seen so far. It draws one threshold for the whole run. For every finite request sequence fixed before that draw, the default randomized implementation (1,024 possible thresholds) has expected cost at most **2.542 times the offline optimum**. Fixing the threshold at one gives a deterministic bound of **3**. These guarantees allow unequal positive integer purchase prices and arbitrary request order. The [competitive analysis](docs/shared-threshold-analysis.md) proves the bounds and relates the implementation to the continuous model.

Run this example from the repository root with Python 3.12. The prices are for items 1 and 2, then the bundle. Each input token is a request.

```sh
printf '1 1 2 2 2 2 2 1\n' | python3 main.py online --prices 2 6 7 --deterministic --trace
```

The policy rents on the first request, buys item 1 on the second and buys the bundle on the seventh. It spends 14 against an offline optimum of 7. Use `--seed 0` in place of `--deterministic` to replay a randomized run. Each trace line reports the action and cumulative cost immediately. The final line reports the realized ratio for that run. An empty stream costs zero and has a null ratio.

For a live source, keep one policy instance and pass each request to `step`:

```python
from random import Random
from shared_threshold import SharedThresholdPolicy

policy = SharedThresholdPolicy.randomized(2, 6, 7, rng=Random(0))
action = policy.step(1)
print(action, policy.cost)
```

## What happened to the original adaptive algorithm?

The original `AdaptiveHybridRandomAlgorithm` can use future demand when choosing its first purchase and then rent the other item indefinitely. Its worst-case expected cost divided by the offline optimum is unbounded, even with fixed prices and a discounted bundle. With prices 2 and 6 and a bundle price of 7, the offline cost stays at 7 while the algorithm's expected cost grows linearly in the second item's duration. The derivation and executable counterexample are in the [legacy analysis](docs/legacy-analysis.md).

For durations of 5 and 1,000 days in that example, the legacy ratio is 94.3287. Serving item 1 then item 2 on each common day, followed by item 2 alone, the shared-threshold policy spends 11.7631 in expectation. Its ratio on that sequence is 1.6804. The [replay data](docs/shared-threshold-results.json) records the request order and enumerates all 1,024 thresholds.

## Reproduce the results

Use Python 3.12 and its standard library. From the repository root run:

```sh
python3 scripts/verify_research.py
```

This command also checks the [online experiment results](docs/shared-threshold-results.json) against a fresh run. The experiment compares with an independent offline solver and weights every threshold on the tested grids by its sampling probability.

To replay one historical scenario after the cost-accounting fixes:

```sh
python3 main.py --experiment AdaptiveHybridExperiment --scenario MixedScenario --seed 0
```

The report is written to `logs/`. The four [reproduced estimates](docs/legacy-experiments.md) give the parameters and replay commands. These estimate the expected cost on four fixed inputs. The analytical counterexample addresses the worst case across inputs.

Older reports, plots and CSVs are preserved for comparison. See [maintenance and validation](MAINTENANCE.md) for the scope of each check.
