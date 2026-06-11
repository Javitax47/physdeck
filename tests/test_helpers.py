"""Shared utilities for the PhysDeck test suite."""
import os
import sys
import time
import subprocess
import threading
from pathlib import Path

PHYSDECK_DIR = Path(__file__).parent.parent
TESTS_DIR = Path(__file__).parent
QM_SCRIPTS_DIR = TESTS_DIR / "qm_scripts"

CONDA_ENV = "physdeck"

TIMEOUT_FAST   = 30     # seconds : pure-Python, no I/O
TIMEOUT_MEDIUM = 120    # seconds : PySCF / rdkit calls
TIMEOUT_SLOW   = 600    # seconds : 10 min : full GA / QMSolve 3D


# ---------------------------------------------------------------------------
# Subprocess runner (for QMSolve scripts and module runs in conda env)
# ---------------------------------------------------------------------------

def run_in_conda(script_path, env_vars=None, timeout=TIMEOUT_SLOW, cwd=None):
    """Run *script_path* with `conda run -n physdeck python -u …`.

    Returns a dict:
        passed   bool
        stdout   str
        stderr   str
        elapsed  float (seconds)
        timed_out bool
    """
    env = {**os.environ, "MPLBACKEND": "Agg"}
    if env_vars:
        env.update({k: str(v) for k, v in env_vars.items()})

    cmd = [
        "conda", "run", "-n", CONDA_ENV,
        "python", "-u", str(script_path),
    ]

    t0 = time.monotonic()
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True, text=True,
            timeout=timeout,
            env=env,
            cwd=str(cwd or PHYSDECK_DIR),
        )
        elapsed = time.monotonic() - t0
        stdout  = proc.stdout or ""
        stderr  = proc.stderr or ""
        passed  = (
            proc.returncode == 0
            and "PHYSDECK_FAIL" not in stdout
        )
        return {
            "passed": passed,
            "stdout": stdout,
            "stderr": stderr,
            "elapsed": elapsed,
            "timed_out": False,
        }
    except subprocess.TimeoutExpired:
        return {
            "passed": False,
            "stdout": "",
            "stderr": f"Timeout después de {timeout}s",
            "elapsed": time.monotonic() - t0,
            "timed_out": True,
        }
    except Exception as exc:
        return {
            "passed": False,
            "stdout": "",
            "stderr": str(exc),
            "elapsed": time.monotonic() - t0,
            "timed_out": False,
        }


# ---------------------------------------------------------------------------
# Thread-based timeout for direct Python calls
# ---------------------------------------------------------------------------

class _TestTimeout(Exception):
    pass


def run_with_timeout(func, timeout):
    """Call *func()* in a daemon thread with *timeout* seconds.

    Returns ``(result, error)`` where *error* is ``None`` on success.
    """
    result = [None]
    exc    = [None]

    def _target():
        try:
            result[0] = func()
        except Exception as e:
            exc[0] = e

    t = threading.Thread(target=_target, daemon=True)
    t.start()
    t.join(timeout=timeout)

    if t.is_alive():
        return None, _TestTimeout(f"Excedido timeout de {timeout}s")
    if exc[0] is not None:
        return None, exc[0]
    return result[0], None


# ---------------------------------------------------------------------------
# Assertion helpers
# ---------------------------------------------------------------------------

def assert_between(value, lo, hi, msg=""):
    if not (lo <= value <= hi):
        raise AssertionError(
            f"Valor {value:.4g} fuera del rango [{lo}, {hi}]. {msg}"
        )


def assert_positive(value, msg=""):
    if not (value > 0):
        raise AssertionError(f"Esperado > 0, obtenido {value:.4g}. {msg}")


def assert_negative(value, msg=""):
    if not (value < 0):
        raise AssertionError(f"Esperado < 0, obtenido {value:.4g}. {msg}")


def assert_noexcept(func, msg=""):
    """Assert that calling func() raises no exception."""
    try:
        return func()
    except Exception as e:
        raise AssertionError(f"{msg} : excepción inesperada: {e}")
