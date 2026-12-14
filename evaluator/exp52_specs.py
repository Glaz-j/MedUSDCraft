"""Pinned input specification for Part 1 and Exp-5.2."""
import hashlib
import json
from pathlib import Path

from exp51_geometry import ROOT
from exp51_spec import read_case

DIRECTORY = ROOT / "exp5_2/specs"
MANIFEST_SHA = "6f55b5946f4a420cc497709a80f58ddab02f305caff7231ad67ffb0fe453a747"

# Explicit new acceptance limits, shared across all three rows.
MASS_LIMITS = {
    "peg": {"fixture": [.5, 2.], "pin": [.025, .09]},
    "tray": {"fixture": [.35, 4.]},
    "int_syringe_40mm": {"base": [.003, .08], "child": [.001, .035]},
    "int_sterile_box": {"base": [.12, 1.5], "child": [.065, .8]},
}


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def locked_spec(path):
    path = Path(path)
    manifest = DIRECTORY / "sha256.json"
    if digest(manifest) != MANIFEST_SHA:
        raise ValueError("SPEC_HASH_VIOLATION: manifest")
    entries = json.loads(manifest.read_text())
    sha = digest(path)
    if entries.get(path.name) != sha:
        raise ValueError("SPEC_HASH_VIOLATION: spec input")
    spec = json.loads(path.read_text())
    if path.name != spec["case_id"] + ".json":
        raise ValueError("SPEC_HASH_VIOLATION: case")
    return spec, sha


def calibrate():
    from exp51_tools import source_pieces
    from exp51_geometry import save_json
    from run_exp51 import CASES
    import numpy as np

    if (DIRECTORY / "sha256.json").exists():
        raise FileExistsError("The experiment spec is already locked")
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    entries = {}
    for case in CASES:
        spec, previous_sha = read_case(case)
        spec["exp5_1_sha256"] = previous_sha
        spec["mass_kg_by_role"] = MASS_LIMITS[spec["kind"] if spec["kind"] != "joint" else case]
        spec.setdefault("friction_range", [.1, 1.2])
        if spec["kind"] == "peg":
            spec["radial_bore_chamfer_max_mm"] = .1
        if spec["kind"] == "tray":
            measured = {}
            for tool, width in spec["instrument_slot_mm"].items():
                meshes, _, source = source_pieces(tool, spec)
                dims = (np.ptp(np.concatenate([part.vertices for part in meshes]), axis=0) * 1000).tolist()
                if not (dims[0] < 590 and max(dims[1:]) < min(width, spec["slot_depth_mm"])):
                    raise ValueError(f"{tool} does not fit proposed tray at original scale: {dims}")
                measured[tool] = {"aabb_lwh_mm": dims, "source_sha256": source["sha256"]}
            spec["source_tool_bounds"] = measured
            spec["body_mm"][0] = 600.0
            spec["slot_clear_length_mm"] = 590.0
            spec["prompt"] = spec["prompt"].replace("220 mm", "600 mm") + " The clear length of each slot is 590 mm."
        path = DIRECTORY / (case + ".json")
        save_json(path, spec)
        entries[path.name] = digest(path)
        path.chmod(0o444)
    manifest = DIRECTORY / "sha256.json"
    save_json(manifest, entries)
    manifest.chmod(0o444)
    print(digest(manifest))


if __name__ == "__main__":
    calibrate()
