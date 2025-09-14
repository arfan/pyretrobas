import os
import sys
import subprocess

SAMPLE_DIR = os.path.join(os.path.dirname(__file__), 'sample')
INTERPRETER_PATH = os.path.join(os.path.dirname(__file__), 'pyretrobas.py')


def run_interpreter_on_file(bas_path):
    """Run interpreter with 5-second timeout to catch infinite loops."""
    try:
        result = subprocess.run(
            [sys.executable, INTERPRETER_PATH, bas_path],
            cwd=os.path.dirname(__file__),
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        return result.stdout.strip(), result.stderr.strip(), result.returncode
    except subprocess.TimeoutExpired:
        return "TIMEOUT_ERROR", "", -1


def test_sample_scripts():
    passed = 0
    failed = 0
    timeout_count = 0

    for fname in sorted(os.listdir(SAMPLE_DIR)):
        if not fname.endswith('.bas'):
            continue
        bas_path = os.path.join(SAMPLE_DIR, fname)
        expected_path = bas_path + '.expected'
        if not os.path.exists(expected_path):
            print(f"[SKIP] No expected output for {fname}")
            continue

        with open(expected_path) as f:
            expected = f.read().strip()

        actual, err, code = run_interpreter_on_file(bas_path)

        if actual == "TIMEOUT_ERROR":
            print(f"[TIMEOUT] {fname} - Script ran for more than 5 seconds (infinite loop)")
            timeout_count += 1
            failed += 1
            continue

        if code != 0:
            print(f"[ERROR] {fname} - Interpreter exited with code {code}")
            if err:
                print(f"  Stderr: {err.strip()}")
            failed += 1
            continue

        if actual == expected:
            print(f"[PASS] {fname}")
            passed += 1
        else:
            print(f"[FAIL] {fname}")
            print(f"  Expected: {expected!r}")
            print(f"  Actual:   {actual!r}")
            failed += 1

    print(f"\nSummary: {passed} passed, {failed} failed ({timeout_count} timeouts).")


if __name__ == "__main__":
    test_sample_scripts()
