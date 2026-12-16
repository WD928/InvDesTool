import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
import types


def init(k):
    p = dict(
        z="extend16/Zatom",
        a="sources/public_20261211/adit",
        s="extend16/SymmCD-master",
        l="sources/public_20261211/alm/src",
    )[k]
    os.environ["PROJECT_ROOT"] = os.path.abspath(p)
    sys.path[:0] = [p, "extend16/retry/lib", "extend16/lib", "deps/public_20261211", "deps/plaid"]
    if k == "l":
        sys.path.insert(0, "extend16/retry/almdep")
        sys.path.insert(0, "extend16/retry/gdep")
    if k == "s":
        sys.modules["nglview"] = types.ModuleType("nglview")
        sys.modules["symd"] = types.ModuleType("symd")
    if k in "az":
        import pymatgen.symmetry.analyzer as sym

        if not hasattr(sym, "SymmetryUndeterminedError"):

            class SymmetryUndeterminedError(Exception):
                pass

            sym.SymmetryUndeterminedError = SymmetryUndeterminedError

        class Unused:
            def __init__(self, *a, **kw):
                raise RuntimeError("MOF analysis unavailable")

        sys.modules["mofchecker"] = types.SimpleNamespace(MOFChecker=Unused)
    if k == "s":
        from pymatgen.core.operations import SymmOp

        if not hasattr(SymmOp, "from_xyz_str"):
            SymmOp.from_xyz_str = SymmOp.from_xyz_string
