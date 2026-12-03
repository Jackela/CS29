# Maintenance and validation

Run `python3 scripts/verify_research.py` from a checkout with Python 3.12. It runs the full unit suite and prints a JSON summary. The workflow runs the same command for pull requests and pushes to `main`.

## Reading the evidence

- The [counterexample](docs/legacy-analysis.md) resolves the original adaptive rule's worst-case question analytically. Regression tests exercise the cost intervals on the original implementation and compare its actions on inputs with identical demand through day two.
- The verifier compares the offline implementation with the minimum of bundle purchase and the sum of the best individual choices. It also checks repeatability, finite costs and the offline lower bound for two historical classes on four price triples, 25 demand pairs and five fixed draws. These 1,000 comparisons check the implementation on a bounded grid.
- The [replayed experiments](docs/legacy-experiments.md) give the seed, parameters, number of runs, Python version and observed outputs. When changing cost accounting or sampling, replay the affected commands into a fresh output directory before updating this table.
- The other root-level reports, figures, CSVs and `validation_results/` preserve earlier studies. `maintenance-evidence.json` records the earlier repair in PR #1. The incomplete comprehensive validation report ended at section 2.1. Its sample-size, accuracy and confidence targets were proposed in that draft.

The original simulator models integer durations starting on the first day. Its `PurelyLocalAlgorithm` computes the cheaper individual alternative after learning total demand. Its guards and enhanced variants should be interpreted in the context of the information they receive. Fractional durations and historical statistical claims fall outside the current checks.

Open changes against `main` and run the verifier before submitting. The `research` job uses read-only repository contents. Dependabot checks the action pins weekly. Keep historical outputs intact and record new results under distinct names, with the code revision or a source link that identifies the implementation.
