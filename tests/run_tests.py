#!/usr/bin/env python3
"""
PhysDeck Test Runner
====================
Descubre y ejecuta toda la batería de tests con timeouts, progreso en vivo
e informe JSON final.

Uso rápido:
  cd /ruta/a/physdeck
  conda run -n physdeck python tests/run_tests.py          # todos los tests
  conda run -n physdeck python tests/run_tests.py --fast   # solo tier 1 (< 30s)
  conda run -n physdeck python tests/run_tests.py --medium # tier 1+2 (< 2 min)
  conda run -n physdeck python tests/run_tests.py --module motor_B
  conda run -n physdeck python tests/run_tests.py --id T06.B03
  conda run -n physdeck python tests/run_tests.py --list

Tiers:
  1 : Pure Python, sin deps externas  (< 30 s)
  2 : Necesita rdkit / pyscf / conda  (< 2 min)
  3 : Simulaciones largas             (hasta 10 min)
"""

import sys
import os
import time
import json
import argparse
import importlib
import traceback
from datetime import datetime
from pathlib import Path

TESTS_DIR = Path(__file__).parent
sys.path.insert(0, str(TESTS_DIR.parent))
sys.path.insert(0, str(TESTS_DIR))

# ── ANSI colours ─────────────────────────────────────────────────────────────
RED    = "\033[91m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
DIM    = "\033[2m"
BOLD   = "\033[1m"
RESET  = "\033[0m"


def _c(*args):
    """_c(text, *codes) → coloured string."""
    codes = args[1:]
    text  = str(args[0])
    return "".join(codes) + text + RESET


# ── Module registry ───────────────────────────────────────────────────────────
TEST_MODULES = [
    "test_config_motor",
    "test_motor_B",
    "test_motor_C_predictor",
    "test_motor_D",
    "test_motor_A",
    "test_motor_presets",
    "test_corsika_input",
    "test_feynman_data",
    "test_corsika_data",
    "test_qmsolve_scripts",
    "test_nuke_sim_physics",
    "test_structure_utils",
    "test_motor_A_properties",
    "test_parsers",
    "test_qm_utils",
    "test_xaos",
    "test_image_viewer",
]


def load_all_tests(module_filter=None):
    all_tests = []
    for mod_name in TEST_MODULES:
        if module_filter and module_filter.lower() not in mod_name.lower():
            continue
        try:
            mod   = importlib.import_module(mod_name)
            tests = getattr(mod, "TESTS", [])
            all_tests.extend(tests)
            print(_c(f"  ✓ {mod_name:<32} ({len(tests)} tests)", DIM))
        except Exception as exc:
            print(_c(f"  ✗ {mod_name}: {exc}", RED))
    return all_tests


# ── Test runner ───────────────────────────────────────────────────────────────

def run_test(test_dict):
    from test_helpers import run_with_timeout

    tid     = test_dict["id"]
    name    = test_dict["name"]
    timeout = test_dict.get("timeout", 30)
    func    = test_dict.get("func")

    if test_dict.get("skip"):
        return {
            "id": tid, "name": name,
            "status": "SKIP",
            "detail": test_dict.get("skip_reason", ""),
            "elapsed": 0.0,
        }

    t0 = time.monotonic()
    try:
        result_msg, err = run_with_timeout(func, timeout)
        elapsed = time.monotonic() - t0

        if err is None:
            return {"id": tid, "name": name, "status": "PASS",
                    "detail": str(result_msg or "OK"), "elapsed": elapsed}

        err_str = str(err)
        if "Excedido timeout" in err_str or "TestTimeout" in type(err).__name__:
            return {"id": tid, "name": name, "status": "TIMEOUT",
                    "detail": err_str, "elapsed": elapsed}

        return {"id": tid, "name": name, "status": "FAIL",
                "detail": err_str, "elapsed": elapsed}

    except Exception:
        return {"id": tid, "name": name, "status": "FAIL",
                "detail": traceback.format_exc(),
                "elapsed": time.monotonic() - t0}


# ── Formatting helpers ────────────────────────────────────────────────────────

def fmt_elapsed(s):
    if s < 60:
        return f"{s:5.1f}s"
    return f"{int(s // 60)}m{int(s % 60):02d}s"


STATUS_ICON = {
    "PASS":    lambda: _c("✓ PASS   ", GREEN, BOLD),
    "FAIL":    lambda: _c("✗ FAIL   ", RED, BOLD),
    "TIMEOUT": lambda: _c("⏱ TIMEOUT", YELLOW, BOLD),
    "SKIP":    lambda: _c(": SKIP   ", DIM),
}


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="PhysDeck comprehensive test runner"
    )
    parser.add_argument("--fast",   action="store_true",
                        help="Solo tier 1 (tests rápidos, < 30s)")
    parser.add_argument("--medium", action="store_true",
                        help="Tier 1 + 2 (hasta 2 min por test)")
    parser.add_argument("--module", type=str, default=None,
                        help="Filtrar por nombre de módulo (ej. motor_B)")
    parser.add_argument("--id",     type=str, default=None,
                        help="Ejecutar solo el test con este ID (ej. T06.B03)")
    parser.add_argument("--list",   action="store_true",
                        help="Listar todos los tests sin ejecutar")
    args = parser.parse_args()

    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print()
    print(_c("PhysDeck Test Suite", BOLD, CYAN))
    print(_c(f"Fecha: {ts}", DIM))
    print(_c("═" * 72, DIM))
    print()

    all_tests = load_all_tests(module_filter=args.module)
    print()

    max_tier = 3
    if args.fast:   max_tier = 1
    elif args.medium: max_tier = 2

    tests = [t for t in all_tests if t.get("tier", 1) <= max_tier]
    if args.id:
        tests = [t for t in tests if t["id"] == args.id]

    # ── List mode ────────────────────────────────────────────────────────────
    if args.list:
        tier_colors = [GREEN, YELLOW, RED]
        print(f"{'ID':<12}  {'T':<2}  {'Timeout':<8}  Nombre")
        print("─" * 72)
        for t in tests:
            tier  = t.get("tier", 1)
            tc    = tier_colors[min(tier - 1, 2)]
            skip  = " [SKIP]" if t.get("skip") else ""
            print(
                f"{_c(t['id'], CYAN):<21}  "
                f"{_c(f'T{tier}', tc):<11}  "
                f"{fmt_elapsed(t.get('timeout', 30)):<8}  "
                f"{t['name']}{_c(skip, DIM)}"
            )
        print()
        print(f"Total: {_c(len(tests), BOLD)} tests "
              f"(tier ≤ {max_tier})")
        return

    # ── Execute tests ─────────────────────────────────────────────────────────
    print(_c(f"Ejecutando {len(tests)} tests  (tier ≤ {max_tier})", BOLD))
    print()

    results = []
    counts  = {"PASS": 0, "FAIL": 0, "TIMEOUT": 0, "SKIP": 0}
    suite_t0 = time.monotonic()

    for i, test in enumerate(tests, 1):
        n      = len(tests)
        tier   = test.get("tier", 1)
        tc     = [GREEN, YELLOW, RED][min(tier - 1, 2)]
        prefix = _c(f"[{i:3d}/{n}]", DIM)
        tlabel = _c(f"T{tier}", tc)
        name   = test["name"][:52]

        print(f"{prefix} {tlabel} {name:<54}", end="", flush=True)

        r = run_test(test)
        results.append(r)
        counts[r["status"]] = counts.get(r["status"], 0) + 1

        icon    = STATUS_ICON.get(r["status"], lambda: r["status"])()
        elapsed = fmt_elapsed(r["elapsed"])
        print(f"  {icon}  {_c(elapsed, DIM)}")

        if r["status"] in ("FAIL", "TIMEOUT"):
            for line in str(r["detail"]).strip().split("\n")[-3:]:
                print(f"      {_c(line.rstrip(), RED, DIM)}")

    # ── Summary ───────────────────────────────────────────────────────────────
    total_elapsed = time.monotonic() - suite_t0
    print()
    print(_c("═" * 72, DIM))
    print(_c("RESUMEN FINAL", BOLD))
    print(
        f"  {_c(str(counts['PASS'])   + ' PASS',    GREEN,  BOLD)}   "
        f"{_c(str(counts['FAIL'])   + ' FAIL',    RED,    BOLD)}   "
        f"{_c(str(counts['TIMEOUT'])+ ' TIMEOUT', YELLOW, BOLD)}   "
        f"{_c(str(counts['SKIP'])   + ' SKIP',    DIM)}"
    )
    total = len(tests)
    pct   = (counts["PASS"] / total * 100) if total else 0
    print(f"  Aprobados: {_c(f'{pct:.1f}%', BOLD)}")
    print(f"  Tiempo total: {_c(fmt_elapsed(total_elapsed), BOLD)}")

    # Save JSON report
    reports_dir = TESTS_DIR / "reports"
    reports_dir.mkdir(exist_ok=True)
    stamp       = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = reports_dir / f"physdeck_report_{stamp}.json"

    report = {
        "timestamp":     ts,
        "total":         total,
        "counts":        counts,
        "elapsed_total": round(total_elapsed, 2),
        "max_tier":      max_tier,
        "results":       [
            {k: v for k, v in r.items() if k != "func"}
            for r in results
        ],
    }
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)

    print(f"  Informe JSON: {_c(str(report_path), CYAN)}")

    # Failure detail block
    failures = [r for r in results if r["status"] in ("FAIL", "TIMEOUT")]
    if failures:
        print()
        print(_c("─" * 72, DIM))
        print(_c("FALLOS DETALLADOS:", BOLD, RED))
        for r in failures:
            print(f"\n  {_c(r['id'], CYAN, BOLD)} : {r['name']}")
            print(f"  Estado: {STATUS_ICON.get(r['status'], lambda: r['status'])()}")
            for line in str(r["detail"]).strip().split("\n"):
                print(f"    {_c(line.rstrip(), DIM)}")

    print()
    sys.exit(0 if counts["FAIL"] == 0 and counts["TIMEOUT"] == 0 else 1)


if __name__ == "__main__":
    main()
