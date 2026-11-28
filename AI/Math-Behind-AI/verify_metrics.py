"""Compare fresh reference-run metrics, without requiring identical SVG bytes."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def compare(expected, actual, path=()):
    if isinstance(expected, dict):
        if not isinstance(actual, dict) or expected.keys() != actual.keys():
            raise ValueError(f"{'.'.join(path)}: metric keys differ")
        for key in expected:
            compare(expected[key], actual[key], (*path, key))
    elif isinstance(expected, float) and path[-1] != "held_out_accuracy":
        rel = .03 if path[0] == "diffusion" else .005
        if type(actual) not in (int, float) or not math.isfinite(actual) or not math.isclose(
            expected, actual, rel_tol=rel, abs_tol=1e-8
        ):
            raise ValueError(f"{'.'.join(path)}: expected {expected}, got {actual} (relative tolerance {rel})")
    elif type(expected) is not type(actual) or expected != actual:
        raise ValueError(f"{'.'.join(path)}: expected {expected!r}, got {actual!r}")

if __name__ == "__main__":
    expected = json.loads((ROOT / "metrics.json").read_text())
    actual = json.loads((ROOT / "output" / "metrics.json").read_text())
    compare(expected, actual)
    print("Regenerated metrics match the documented reference tolerances.")
