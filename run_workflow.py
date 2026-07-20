"""Chains the three workflow stages together and reports a single pass/fail
result. Uses only the standard library so it runs the same regardless of
which chat, IDE, or CLI AI tool produced each stage's artifact.

Usage:
    python run_workflow.py
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check_stage1_spec() -> dict:
    spec_path = ROOT / "stage1-chat" / "output-spec.json"
    if not spec_path.exists():
        sys.exit(f"[stage 1] missing spec: {spec_path}")
    spec = json.loads(spec_path.read_text())
    for key in ("feature", "module", "functions", "edge_cases"):
        if key not in spec:
            sys.exit(f"[stage 1] spec is missing required key: {key}")
    print(f"[stage 1] OK - spec defines '{spec['feature']}' "
          f"({len(spec['functions'])} functions, {len(spec['edge_cases'])} edge cases)")
    return spec


def check_stage2_module(spec: dict) -> None:
    module_path = ROOT / "stage2-ide" / spec["module"]
    if not module_path.exists():
        sys.exit(f"[stage 2] missing implementation: {module_path}")
    sys.path.insert(0, str(module_path.parent))
    module_name = module_path.stem
    try:
        __import__(module_name)
    except Exception as exc:  # noqa: BLE001 — surface any import error to the user
        sys.exit(f"[stage 2] implementation failed to import: {exc}")
    for fn in spec["functions"]:
        if not hasattr(sys.modules[module_name], fn["name"]):
            sys.exit(f"[stage 2] implementation is missing function: {fn['name']}")
    print(f"[stage 2] OK - {module_path.relative_to(ROOT)} implements all spec'd functions")


def run_stage3_tests() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "stage3-cli/test_task_manager.py", "-v"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    print(result.stdout)
    if result.returncode != 0:
        print(result.stderr)
        sys.exit("[stage 3] tests FAILED — see output above")
    print("[stage 3] OK - all tests passed")


def main() -> None:
    spec = check_stage1_spec()
    check_stage2_module(spec)
    run_stage3_tests()
    print("\nWorkflow complete: Chat spec -> IDE implementation -> CLI validation, all green.")


if __name__ == "__main__":
    main()
