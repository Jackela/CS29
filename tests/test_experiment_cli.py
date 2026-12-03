import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONFIG = """[General]
num_simulations = 100

[AdversarialScenario]
b1 = 10
b2 = 100
B = 11
d1 = 10
d2 = 100
alpha_values = 0.5, 1.0

[ZeroDemand]
b1 = 10
b2 = 100
B = 11
d1 = 0
d2 = 0
"""


class TestExperimentCLI(unittest.TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.directory = Path(temporary_directory.name)
        (self.directory / "config.ini").write_text(CONFIG, encoding="utf-8")

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "main.py"), *args],
            cwd=self.directory,
            capture_output=True,
            text=True,
        )

    def test_seed_zero_replays_alpha_sweep(self):
        filename = "log_AdversarialScenario_alpha_sweep.md"
        results = []
        for directory, seed in (("first/run", "0"), ("second/run", "0"), ("third/run", "1")):
            run = self.run_cli(
                "--experiment", "AdversarialScenario",
                "--seed", seed, "--output-dir", directory,
            )
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            results.append((self.directory / directory / filename).read_bytes())
        self.assertIn(b"- `seed`: 0", results[0])
        self.assertEqual(results[0], results[1])
        self.assertNotEqual(
            results[0].split(b"| Alpha Value", 1)[1],
            results[2].split(b"| Alpha Value", 1)[1],
        )
        self.assertFalse((self.directory / filename).exists())

    def test_default_output_directory_preserves_old_report(self):
        filename = "log_AdaptiveHybrid_ZeroDemand.md"
        historical = self.directory / filename
        historical.write_text("historical report", encoding="utf-8")
        run = self.run_cli("--experiment", "AdaptiveHybridExperiment", "--scenario", "ZeroDemand")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        report = (self.directory / "logs" / filename).read_text(encoding="utf-8")
        self.assertEqual(historical.read_text(encoding="utf-8"), "historical report")
        self.assertIn("Optimal Offline Cost: 0.0", report)
        self.assertIn("Simulated Average Cost (Adaptive HybridRandomAlgorithm): 0.0000", report)
        self.assertIn("undefined (zero offline cost)", report)
        self.assertNotIn("Competitive Ratio", report)

    def test_output_path_that_is_a_file_fails_without_replacing_it(self):
        path = self.directory / "blocked"
        path.write_text("existing file", encoding="utf-8")
        run = self.run_cli("--experiment", "AdversarialScenario", "--output-dir", str(path))
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn("Output error", run.stdout + run.stderr)
        self.assertEqual(path.read_text(encoding="utf-8"), "existing file")

    def test_unknown_scenario_fails_without_creating_output(self):
        run = self.run_cli(
            "--experiment", "AdaptiveHybridExperiment", "--scenario", "Missing",
            "--output-dir", "unused",
        )
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn("Scenario 'Missing' not found", run.stdout + run.stderr)
        self.assertFalse((self.directory / "unused").exists())
