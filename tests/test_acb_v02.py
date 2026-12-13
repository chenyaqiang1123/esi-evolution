"""Exercise the Node-based ACB v0.2 evidence validator in the CI suite."""
from pathlib import Path
import shutil
import subprocess
import unittest

class TestACBV02(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node.js required for ACB v0.2")
    def test_validator(self):
        root = Path(__file__).resolve().parents[1]
        completed = subprocess.run(["node", str(root / "tests/test_acb_v02.mjs")],
                                   cwd=root, capture_output=True, text=True, timeout=30)
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertIn("20 ACB v0.2 checks passed", completed.stdout)
