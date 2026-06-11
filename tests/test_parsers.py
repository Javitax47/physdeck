"""
T15 : Parsers QE: parse_qe_vc_relax_output y parse_qe_bands_output
Tier 1: todo puro Python (regex + I/O sobre ficheros temporales).
"""
import sys
import os
import tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from motor_computacional.utils.parsers import parse_qe_vc_relax_output, parse_qe_bands_output

# ---------------------------------------------------------------------------
# Fixtures de salida QE sintéticos pero realistas
# ---------------------------------------------------------------------------

_VCRELAX_VALID = """\
     atomic species   valence    mass     pseudo
        Al    13.00   26.98200  Al.pbe-n-kjpaw_psl.1.0.0.UPF

CELL_PARAMETERS (angstrom):
   4.065000   0.000000   0.000000
   0.000000   4.065000   0.000000
   0.000000   0.000000   4.065000

ATOMIC_POSITIONS (crystal)
Al   0.000000000   0.000000000   0.000000000

!    total energy              =     -56.12345678 Ry

JOB DONE.
"""

_VCRELAX_MULTI_ATOM = """\
     atomic species   valence    mass     pseudo
        Si     4.00   28.08600  Si.pbe.upf
        O      6.00   16.00000  O.pbe.upf

CELL_PARAMETERS (angstrom):
   4.920000   0.000000   0.000000
   0.000000   4.920000   0.000000
   0.000000   0.000000   5.410000

ATOMIC_POSITIONS (crystal)
Si   0.000000   0.000000   0.000000
Si   0.500000   0.500000   0.500000
O    0.300000   0.300000   0.000000
O    0.700000   0.700000   0.000000
O    0.200000   0.800000   0.500000
O    0.800000   0.200000   0.500000

!    total energy              =    -145.67890123 Ry

JOB DONE.
"""

_NSCF_SEMICONDUCTOR = """\
     highest occupied level (ev):     1.2345
     lowest unoccupied level (ev):     4.5678

JOB DONE.
"""

_NSCF_METAL = """\
     the Fermi energy is     5.1234 eV

JOB DONE.
"""

_NSCF_NO_DONE = """\
     highest occupied level (ev):     1.2345
     lowest unoccupied level (ev):     4.5678
"""

_SCF_WITH_ENERGY = """\
!    total energy              =    -145.67890123 Ry
     estimated scf accuracy    <          1.2E-10 Ry

JOB DONE.
"""


def _write_tmp(content):
    f = tempfile.NamedTemporaryFile(mode="w", suffix=".out", delete=False)
    f.write(content)
    f.close()
    return f.name


# ---------------------------------------------------------------------------
# Tests: parse_qe_vc_relax_output
# ---------------------------------------------------------------------------

def test_vcrelax_missing_file():
    r = parse_qe_vc_relax_output("/nonexistent/path/output.out", "/tmp/test.poscar")
    assert r["status"] == "error"
    assert "no encontrado" in r["error_message"].lower() or "not found" in r["error_message"].lower()
    return "parse_qe_vc_relax_output archivo inexistente → error OK"


def test_vcrelax_no_job_done():
    content = _VCRELAX_VALID.replace("JOB DONE.", "CALCULATION STOPPED")
    tmp = _write_tmp(content)
    try:
        r = parse_qe_vc_relax_output(tmp, "/tmp/test_nojob.poscar")
        assert r["status"] == "error"
        assert "JOB DONE" in r["error_message"] or "finalizó" in r["error_message"].lower()
        return "parse_qe_vc_relax_output sin JOB DONE → error OK"
    finally:
        os.unlink(tmp)


def test_vcrelax_energy_extracted():
    tmp = _write_tmp(_VCRELAX_VALID)
    poscar_tmp = tempfile.mktemp(suffix=".poscar")
    try:
        r = parse_qe_vc_relax_output(tmp, poscar_tmp)
        assert r["final_energy_ry"] is not None, "Energía no extraída"
        assert abs(r["final_energy_ry"] - (-56.12345678)) < 1e-6, \
            f"Energía incorrecta: {r['final_energy_ry']}"
        return f"parse_qe_vc_relax_output energía = {r['final_energy_ry']:.6f} Ry OK"
    finally:
        os.unlink(tmp)
        if os.path.exists(poscar_tmp): os.unlink(poscar_tmp)


def test_vcrelax_success_status():
    tmp = _write_tmp(_VCRELAX_VALID)
    poscar_tmp = tempfile.mktemp(suffix=".poscar")
    try:
        r = parse_qe_vc_relax_output(tmp, poscar_tmp)
        assert r["status"] == "success", f"Estado esperado 'success': {r}"
        return "parse_qe_vc_relax_output status='success' OK"
    finally:
        os.unlink(tmp)
        if os.path.exists(poscar_tmp): os.unlink(poscar_tmp)


def test_vcrelax_poscar_written():
    tmp = _write_tmp(_VCRELAX_VALID)
    poscar_tmp = tempfile.mktemp(suffix=".poscar")
    try:
        r = parse_qe_vc_relax_output(tmp, poscar_tmp)
        if r["status"] == "success":
            assert r["final_structure_poscar_path"] == poscar_tmp
            assert os.path.exists(poscar_tmp), "Archivo POSCAR no creado"
            content = open(poscar_tmp).read()
            assert "Al" in content, "POSCAR no contiene Al"
            return "parse_qe_vc_relax_output POSCAR escrito con Al OK"
        else:
            return f"POSCAR no escrito (estado={r['status']}): {r['error_message']}"
    finally:
        os.unlink(tmp)
        if os.path.exists(poscar_tmp): os.unlink(poscar_tmp)


def test_vcrelax_multi_atom_energy():
    tmp = _write_tmp(_VCRELAX_MULTI_ATOM)
    poscar_tmp = tempfile.mktemp(suffix=".poscar")
    try:
        r = parse_qe_vc_relax_output(tmp, poscar_tmp)
        assert r["final_energy_ry"] is not None
        assert abs(r["final_energy_ry"] - (-145.67890123)) < 1e-6
        return f"parse_qe_vc_relax_output SiO2 energía = {r['final_energy_ry']:.5f} Ry OK"
    finally:
        os.unlink(tmp)
        if os.path.exists(poscar_tmp): os.unlink(poscar_tmp)


# ---------------------------------------------------------------------------
# Tests: parse_qe_bands_output
# ---------------------------------------------------------------------------

def test_bands_missing_nscf_file():
    r = parse_qe_bands_output("/nonexistent/nscf.out", "/nonexistent/scf.out")
    assert r["status"] == "error"
    return "parse_qe_bands_output nscf inexistente → error OK"


def test_bands_nscf_no_job_done():
    nscf_tmp = _write_tmp(_NSCF_NO_DONE)
    scf_tmp  = _write_tmp(_SCF_WITH_ENERGY)
    try:
        r = parse_qe_bands_output(nscf_tmp, scf_tmp)
        assert r["status"] == "error"
        return "parse_qe_bands_output NSCF sin JOB DONE → error OK"
    finally:
        os.unlink(nscf_tmp); os.unlink(scf_tmp)


def test_bands_semiconductor_gap():
    nscf_tmp = _write_tmp(_NSCF_SEMICONDUCTOR)
    scf_tmp  = _write_tmp(_SCF_WITH_ENERGY)
    try:
        r = parse_qe_bands_output(nscf_tmp, scf_tmp)
        assert r["band_gap_ev"] is not None, "Band gap no extraído"
        expected = 4.5678 - 1.2345
        assert abs(r["band_gap_ev"] - expected) < 1e-4, \
            f"Band gap incorrecto: {r['band_gap_ev']:.4f} (esperado {expected:.4f})"
        return f"parse_qe_bands_output semiconductor: Eg={r['band_gap_ev']:.4f} eV OK"
    finally:
        os.unlink(nscf_tmp); os.unlink(scf_tmp)


def test_bands_metal_gap_zero():
    nscf_tmp = _write_tmp(_NSCF_METAL)
    scf_tmp  = _write_tmp(_SCF_WITH_ENERGY)
    try:
        r = parse_qe_bands_output(nscf_tmp, scf_tmp)
        assert r["band_gap_ev"] == 0.0, f"Metal debe tener Eg=0: {r['band_gap_ev']}"
        return f"parse_qe_bands_output metal: Eg=0.0 eV OK"
    finally:
        os.unlink(nscf_tmp); os.unlink(scf_tmp)


def test_bands_total_energy_from_scf():
    nscf_tmp = _write_tmp(_NSCF_SEMICONDUCTOR)
    scf_tmp  = _write_tmp(_SCF_WITH_ENERGY)
    try:
        r = parse_qe_bands_output(nscf_tmp, scf_tmp)
        assert r["total_energy_ry"] is not None, "Energía total no extraída del SCF"
        assert abs(r["total_energy_ry"] - (-145.67890123)) < 1e-6
        return f"parse_qe_bands_output energía SCF = {r['total_energy_ry']:.6f} Ry OK"
    finally:
        os.unlink(nscf_tmp); os.unlink(scf_tmp)


def test_bands_success_status():
    nscf_tmp = _write_tmp(_NSCF_SEMICONDUCTOR)
    scf_tmp  = _write_tmp(_SCF_WITH_ENERGY)
    try:
        r = parse_qe_bands_output(nscf_tmp, scf_tmp)
        assert r["status"] == "success", f"Estado esperado 'success': {r}"
        return "parse_qe_bands_output status='success' OK"
    finally:
        os.unlink(nscf_tmp); os.unlink(scf_tmp)


def test_bands_missing_scf_file():
    nscf_tmp = _write_tmp(_NSCF_SEMICONDUCTOR)
    try:
        r = parse_qe_bands_output(nscf_tmp, "/nonexistent/scf.out")
        assert r["status"] == "error" or r["total_energy_ry"] is None
        return "parse_qe_bands_output SCF inexistente → error/None OK"
    finally:
        os.unlink(nscf_tmp)


# ---------------------------------------------------------------------------
# TESTS list
# ---------------------------------------------------------------------------

TESTS = [
    # vc-relax parser
    {"id": "T15.P01", "name": "Parser QE: vc-relax archivo inexistente → error",          "tier": 1, "timeout": 10, "func": test_vcrelax_missing_file},
    {"id": "T15.P02", "name": "Parser QE: vc-relax sin JOB DONE → error",                 "tier": 1, "timeout": 10, "func": test_vcrelax_no_job_done},
    {"id": "T15.P03", "name": "Parser QE: vc-relax extrae energía = -56.1235 Ry",         "tier": 1, "timeout": 10, "func": test_vcrelax_energy_extracted},
    {"id": "T15.P04", "name": "Parser QE: vc-relax status='success'",                     "tier": 1, "timeout": 10, "func": test_vcrelax_success_status},
    {"id": "T15.P05", "name": "Parser QE: vc-relax escribe POSCAR con Al",                "tier": 1, "timeout": 10, "func": test_vcrelax_poscar_written},
    {"id": "T15.P06", "name": "Parser QE: vc-relax multi-átomo SiO2 energía",             "tier": 1, "timeout": 10, "func": test_vcrelax_multi_atom_energy},
    # bands parser
    {"id": "T15.P07", "name": "Parser QE: bands NSCF inexistente → error",                "tier": 1, "timeout": 10, "func": test_bands_missing_nscf_file},
    {"id": "T15.P08", "name": "Parser QE: bands NSCF sin JOB DONE → error",               "tier": 1, "timeout": 10, "func": test_bands_nscf_no_job_done},
    {"id": "T15.P09", "name": "Parser QE: bands semiconductor Eg = CBM-VBM",              "tier": 1, "timeout": 10, "func": test_bands_semiconductor_gap},
    {"id": "T15.P10", "name": "Parser QE: bands metal Eg = 0.0 eV",                      "tier": 1, "timeout": 10, "func": test_bands_metal_gap_zero},
    {"id": "T15.P11", "name": "Parser QE: bands energía total del SCF",                   "tier": 1, "timeout": 10, "func": test_bands_total_energy_from_scf},
    {"id": "T15.P12", "name": "Parser QE: bands status='success' completo",               "tier": 1, "timeout": 10, "func": test_bands_success_status},
    {"id": "T15.P13", "name": "Parser QE: bands SCF inexistente → error/None",            "tier": 1, "timeout": 10, "func": test_bands_missing_scf_file},
]
