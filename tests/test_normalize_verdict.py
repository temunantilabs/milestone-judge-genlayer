import importlib.util
import sys
import types

# Stub the genlayer module so the deterministic helper can be unit-tested
# outside GenVM.
stub = types.ModuleType("genlayer")
def _deco(fn):
    return fn


stub.gl = types.SimpleNamespace(
    Contract=object,
    public=types.SimpleNamespace(write=_deco, view=_deco),
)
stub.Address = str
sys.modules["genlayer"] = stub

spec = importlib.util.spec_from_file_location(
    "milestone_judge", "contracts/milestone_judge.py"
)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

cases = {
    "accepted": "accepted",
    "Accepted": "accepted",
    "rejected": "rejected",
    "needs_more_evidence": "needs_more_evidence",
    '{"verdict": "accepted"}': "accepted",
    "The work is accepted.": "accepted",
    "insufficient evidence": "needs_more_evidence",
    "": "needs_more_evidence",
    "banana": "needs_more_evidence",
}
for raw, expected in cases.items():
    got = mod.normalize_verdict(raw)
    assert got == expected, (raw, got, expected)
print(f"ok {len(cases)} cases")
