import json
import queue
import subprocess
import sys
import threading
import unittest
from pathlib import Path

MAIN = str(Path(__file__).resolve().parents[1] / "main.py")
COMMAND = [sys.executable, MAIN, "online", "--prices", "2", "6", "7"]


class OnlineCLITests(unittest.TestCase):
    def test_trace_emits_first_action_before_next_request_or_eof(self):
        process = subprocess.Popen(
            [*COMMAND, "--deterministic", "--trace"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        with process:
            try:
                first_line = queue.Queue()
                reader = threading.Thread(target=lambda: first_line.put(process.stdout.readline()), daemon=True)
                reader.start()
                process.stdin.write("1 ")
                process.stdin.flush()
                self.assertEqual(json.loads(first_line.get(timeout=5)), {"item": 1, "action": "rent", "cost": 1})
                reader.join()
                rest, errors = process.communicate("1 2 2 2 2 2 1\n", timeout=5)
            finally:
                if process.poll() is None:
                    process.kill()
        self.assertEqual(process.returncode, 0, errors)
        records = [json.loads(line) for line in rest.splitlines()]
        self.assertEqual(records[0], {"item": 1, "action": "buy_item", "cost": 3})
        self.assertEqual(records[-1], {
            "threshold": "1", "request_counts": [3, 5], "cost": 14,
            "offline_optimum": 7, "realized_ratio": "2",
        })

    def test_empty_stream_and_seeded_replay(self):
        def run(stream):
            proc = subprocess.run([*COMMAND, "--seed", "0"], input=stream, text=True,
                                  capture_output=True, timeout=5, check=True)
            return json.loads(proc.stdout)

        empty = run("")
        self.assertEqual((empty["cost"], empty["offline_optimum"], empty["realized_ratio"]), (0, 0, None))
        self.assertEqual(run("1 1 2 2"), run("1\n1\n2\n2"))

    def test_invalid_item_exits_with_line_number(self):
        proc = subprocess.run(COMMAND, input="2\n3", text=True, capture_output=True, timeout=5)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("line 2", proc.stderr)
        self.assertEqual(proc.stdout, "")
