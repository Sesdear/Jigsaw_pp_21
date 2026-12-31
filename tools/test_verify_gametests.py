import tempfile
import unittest
from pathlib import Path

from verify_gametests import expected_tests, verify

PREFIX = "[12:00:00] [Server thread/INFO] [minecraft/GameTestServer]: "


def summary(count, passed=None):
    text = PREFIX + f"========= {count} GAME TESTS COMPLETE IN 23.31 s ======================\n"
    if passed is not None:
        text += PREFIX + f"All {passed} required tests passed :)\n"
    return text


class GameTestVerifierTests(unittest.TestCase):
    def test_complete_run(self):
        verify(summary(18, 18), 18)

    def test_loader_error_even_when_gradle_succeeds(self):
        with self.assertRaises(ValueError):
            verify("Illegal version number specified Beta-0.3x\nMod loading has failed\nBUILD SUCCESSFUL", 18)

    def test_failed_required_test(self):
        with self.assertRaises(ValueError):
            verify(summary(18) + "1 required test failed\nBUILD SUCCESSFUL", 18)

    def test_incomplete_registration(self):
        with self.assertRaises(ValueError):
            verify(summary(12, 12), 18)

    def test_partial_pass(self):
        with self.assertRaises(ValueError):
            verify(summary(18, 17), 18)

    def test_zero_discovery(self):
        with self.assertRaises(ValueError):
            verify(summary(0, 0), 18)

    def test_ambiguous_multiple_runs(self):
        with self.assertRaises(ValueError):
            verify(summary(18, 18) * 2, 18)

    def test_wrong_logger(self):
        with self.assertRaises(ValueError):
            verify(summary(18, 18).replace("GameTestServer", "Main"), 18)

    def test_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Example.java").write_text(
                '@GameTestHolder("example")\n    @GameTest(template="arena")\n'
                '    @GameTest(template="arena")\n', encoding="utf-8")
            self.assertEqual(expected_tests(root), 2)
            (root / "Example.java").unlink()
            with self.assertRaises(ValueError):
                expected_tests(root)


if __name__ == "__main__":
    unittest.main()
