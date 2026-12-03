# Replaying the legacy adaptive experiment

These four scenario results were regenerated through `main.py` from the repository's [`config.ini`](../config.ini), using Python 3.14.7, seed `0` and 100,000 Monte Carlo trials per scenario. The last column divides the simulated mean cost by the offline optimum for the same demand. Each estimate applies to its listed scenario. See the [legacy analysis](legacy-analysis.md) for the rule's behavior over unrestricted inputs.

| Scenario | Individual prices `(b1, b2)` | Bundle price `B` | Demand `(d1, d2)` | Offline optimum | Simulated mean cost | Estimated expected-cost ratio |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| `AdversarialScenario` | (10, 100) | 11 | (10, 100) | 11 | 14.0603 | 1.2782 |
| `IndependentPurchaseScenario` | (10, 50) | 100 | (20, 60) | 60 | 76.3044 | 1.2717 |
| `PureRentalScenario` | (100, 100) | 150 | (10, 10) | 20 | 20.0000 | 1.0000 |
| `MixedScenario` | (20, 30) | 40 | (15, 25) | 40 | 40.0000 | 1.0000 |

Run this block from the repository root to replay all four scenarios in a fresh directory. The legacy adaptive rule uses `alpha = (b1 + b2) / B` and starts a new pseudorandom stream for each invocation.

```sh
legacy_output=$(mktemp -d)
for scenario in AdversarialScenario IndependentPurchaseScenario PureRentalScenario MixedScenario; do
  python3 main.py --experiment AdaptiveHybridExperiment --scenario "$scenario" \
    --config config.ini --seed 0 --output-dir "$legacy_output" || exit 1
done
printf 'Reports: %s\n' "$legacy_output"
```

The same flags work for the alpha sweeps, which use `--experiment AdversarialScenario` or `--experiment IndependentPurchaseScenario` and draw 100,000 samples per alpha. If you omit `--seed`, the run uses the process's default random stream. Reports go to `logs/` when you omit `--output-dir`. Choose a fresh directory each time you want to retain an earlier result with the same filename.

When both demand durations are zero, the adaptive report shows zero simulated and offline cost and leaves the ratio undefined.
