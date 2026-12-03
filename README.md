# Two-level ski rental

The [CS29 project brief](CS29.pdf) asks how to serve requests as they arrive when the choices are to rent an item, buy it for life, or buy the entire bundle. Each rental costs one unit. Performance is measured against the cheapest strategy that knows the complete request sequence.

## What happened to the original adaptive algorithm?

The original `AdaptiveHybridRandomAlgorithm` can use future demand when choosing its first purchase and then rent the other item indefinitely. Its worst-case expected cost divided by the offline optimum is unbounded, even with fixed prices and a discounted bundle. With prices 2 and 6 and a bundle price of 7, the offline cost stays at 7 while the algorithm's expected cost grows linearly in the second item's duration. The derivation and executable counterexample are in the [legacy analysis](docs/legacy-analysis.md).

## Reproduce the results

Use Python 3.12 and its standard library. From the repository root run:

```sh
python3 scripts/verify_research.py
```

To replay one historical scenario after the cost-accounting fixes:

```sh
python3 main.py --experiment AdaptiveHybridExperiment --scenario MixedScenario --seed 0
```

The report is written to `logs/`. The four [reproduced estimates](docs/legacy-experiments.md) give the parameters and replay commands. These estimate the expected cost on four fixed inputs. The analytical counterexample addresses the worst case across inputs.

Older reports, plots and CSVs are preserved for comparison. See [maintenance and validation](MAINTENANCE.md) for the scope of each check.
