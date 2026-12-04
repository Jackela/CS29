# Maintenance and validation

Run `python3 scripts/verify_research.py` from a checkout with Python 3.12. It runs the full unit suite and prints a JSON summary. The workflow runs the same command for pull requests and pushes to `main`.

## Reading the evidence

- The [shared-threshold proof](docs/shared-threshold-analysis.md) states separate bounds for the deterministic rule, a continuous idealization and the finite distribution used by the program. When changing purchase order, the handling of ties, or the sampling distribution, check the proof against the new behavior.
- The [checked-in results](docs/shared-threshold-results.json) can be replayed with `python3 scripts/check_shared_threshold.py`. On small grids it enumerates request orders and random thresholds. A four-state dynamic program computes the offline optimum from the actions available at each request. Unit tests also exercise the sampling boundaries and the streaming CLI before end of input.
- The [counterexample](docs/legacy-analysis.md) resolves the original adaptive rule's worst-case question analytically. Regression tests exercise the cost intervals on the original implementation and compare its actions on inputs with identical demand through day two.
- The verifier compares the offline implementation with the minimum of bundle purchase and the sum of the best individual choices. It also checks repeatability, finite costs and the offline lower bound for two historical classes on four price triples, 25 demand pairs and five fixed draws. These 1,000 comparisons check the implementation on a bounded grid.
- The [replayed experiments](docs/legacy-experiments.md) give the seed, parameters, number of runs, Python version and observed outputs. When changing cost accounting or sampling, replay the affected commands into a fresh output directory before updating this table.
- The other root-level reports, figures, CSVs and `validation_results/` preserve earlier studies. `maintenance-evidence.json` records the earlier repair in PR #1. The incomplete comprehensive validation report ended at section 2.1. Its sample-size, accuracy and confidence targets were proposed in that draft.

The original simulator models integer durations starting on the first day. Its `PurelyLocalAlgorithm` computes the cheaper individual alternative after learning total demand. Its guards and enhanced variants should be interpreted in the context of the information they receive. Fractional durations and historical statistical claims fall outside the current checks.

Open changes against `main` and run the verifier before submitting. The `research` job uses read-only repository contents. Dependabot checks the action pins weekly. Keep historical outputs intact and record new results under distinct names, with the code revision or a source link that identifies the implementation.

## Apply the GitHub branch rules

The [default-branch ruleset](.github/rulesets/default-branch.json) is the request body for the GitHub REST API. An administrator must apply it to activate the rules on GitHub. From the repository root, check whether the named ruleset exists:

```sh
gh api --paginate repos/Jackela/CS29/rulesets --jq '.[] | select(.name == "Protect the default branch") | .id'
```

For the first installation, run:

```sh
gh api --method POST repos/Jackela/CS29/rulesets --input .github/rulesets/default-branch.json
```

For an existing ruleset, inspect it with `gh api repos/Jackela/CS29/rulesets/ID` before applying a reviewed change with `gh api --method PUT repos/Jackela/CS29/rulesets/ID --input .github/rulesets/default-branch.json`. Replace `ID` with the matching repository ruleset ID. Verify the effective rules with `gh api repos/Jackela/CS29/rules/branches/main`. The expected configuration requires a pull request, resolved review threads and the up-to-date GitHub Actions `research` check, and blocks deletion and force-pushes. Zero mandatory approvals lets a sole maintainer merge after the check passes.
