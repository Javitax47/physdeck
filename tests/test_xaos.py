"""
T17 : XaoS utils (funciones headless, sin necesitar XaoS activo)
Tier 1: import, _running(), _launch() con binario inexistente, _xdt().
No lanza XaoS real ni necesita display.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

FAKE_EXE = "PHYSDECK_FAKE_XAOS_BINARY_THAT_DOES_NOT_EXIST"


def test_xaos_utils_import():
    import xaos_utils
    assert callable(xaos_utils._running)
    assert callable(xaos_utils._launch)
    assert callable(xaos_utils._find_xaos_wid)
    assert callable(xaos_utils._xdt)
    assert callable(xaos_utils._key)
    return "import xaos_utils y funciones accesibles OK"


def test_running_fake_process_is_false():
    from xaos_utils import _running
    result = _running(FAKE_EXE)
    assert result is False, f"_running(FAKE) debe ser False: {result}"
    return "_running('FAKE') = False OK"


def test_running_returns_bool():
    from xaos_utils import _running
    result = _running(FAKE_EXE)
    assert isinstance(result, bool), f"_running debe devolver bool: {type(result)}"
    return f"_running devuelve bool ({result}) OK"


def test_launch_fake_binary_returns_false():
    from xaos_utils import _launch
    result = _launch(FAKE_EXE)
    assert result is False, f"_launch(FAKE) debe devolver False: {result}"
    return "_launch('FAKE_EXE') = False OK"


def test_xdt_returns_tuple():
    from xaos_utils import _xdt
    stdout, ok = _xdt("version")
    assert isinstance(stdout, str), f"_xdt stdout debe ser str: {type(stdout)}"
    assert isinstance(ok, bool), f"_xdt ok debe ser bool: {type(ok)}"
    return f"_xdt('version') → (str, bool) OK (ok={ok})"


def test_xdt_invalid_command_returns_tuple():
    from xaos_utils import _xdt
    stdout, ok = _xdt("INVALID_XDOTOOL_SUBCOMMAND_999")
    assert isinstance(stdout, str)
    assert isinstance(ok, bool)
    return f"_xdt(comando inválido) → no excepción OK"


def test_find_xaos_wid_no_xaos_returns_none():
    from xaos_utils import _find_xaos_wid
    result = _find_xaos_wid(FAKE_EXE)
    assert result is None, f"_find_xaos_wid(FAKE) debe ser None: {result}"
    return "_find_xaos_wid('FAKE') = None OK"


def test_running_psutil_no_exception():
    """_running() usa psutil; no debe lanzar excepción."""
    from xaos_utils import _running
    try:
        _running(FAKE_EXE)
        return "_running() sin excepción psutil OK"
    except Exception as e:
        raise AssertionError(f"_running() lanzó excepción: {e}")


def test_xaos_exe_default_attribute():
    import xaos_utils
    assert hasattr(xaos_utils, "_xaos_exe")
    assert isinstance(xaos_utils._xaos_exe, str)
    return f"xaos_utils._xaos_exe = '{xaos_utils._xaos_exe}' OK"


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

TESTS = [
    {"id": "T17.X01", "name": "XaoS utils: import y funciones accesibles",                   "tier": 2, "timeout": 10, "func": test_xaos_utils_import},
    {"id": "T17.X02", "name": "XaoS utils: _running(FAKE) = False",                          "tier": 2, "timeout": 10, "func": test_running_fake_process_is_false},
    {"id": "T17.X03", "name": "XaoS utils: _running() devuelve bool",                        "tier": 2, "timeout": 10, "func": test_running_returns_bool},
    {"id": "T17.X04", "name": "XaoS utils: _launch(FAKE) = False (binario no existe)",       "tier": 2, "timeout": 10, "func": test_launch_fake_binary_returns_false},
    {"id": "T17.X05", "name": "XaoS utils: _xdt() devuelve (str, bool)",                     "tier": 2, "timeout": 10, "func": test_xdt_returns_tuple},
    {"id": "T17.X06", "name": "XaoS utils: _xdt(cmd inválido) sin excepción",                "tier": 2, "timeout": 10, "func": test_xdt_invalid_command_returns_tuple},
    {"id": "T17.X07", "name": "XaoS utils: _find_xaos_wid(FAKE) = None",                    "tier": 2, "timeout": 10, "func": test_find_xaos_wid_no_xaos_returns_none},
    {"id": "T17.X08", "name": "XaoS utils: _running() sin excepción de psutil",              "tier": 2, "timeout": 10, "func": test_running_psutil_no_exception},
    {"id": "T17.X09", "name": "XaoS utils: atributo _xaos_exe = 'xaos'",                    "tier": 2, "timeout": 10, "func": test_xaos_exe_default_attribute},
]
