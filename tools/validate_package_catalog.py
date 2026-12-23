"""Validate the committed finite ACT4 and riscv-dv package catalog."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from riscv_test_runner.core.package import initial_memory
from riscv_test_runner.riscv_dv import verify_saved_package


CATALOG = ROOT / "catalog/v1/catalog.json"


def validate_catalog(root: Path = ROOT) -> dict:
    root = root.resolve()
    catalog_path = root / "catalog/v1/catalog.json"
    catalog = json.loads(catalog_path.read_text())
    if catalog.get("schema_version") != 1 or catalog.get("catalog_id") != "processorci-tests-finite-v1":
        raise ValueError("unsupported package catalog")
    entries = catalog.get("packages")
    if not isinstance(entries, list) or len(entries) != 49:
        raise ValueError("catalog needs the 49 reviewed packages")
    ids: set[str] = set()
    paths: set[Path] = set()
    counts = {"ACT4": 0, "riscv-dv": 0}
    for item in entries:
        if not isinstance(item, dict):
            raise ValueError("invalid catalog entry")
        relative = Path(item.get("path", ""))
        if (relative.is_absolute() or ".." in relative.parts or not relative.parts
                or relative.suffix != ".json"):
            raise ValueError("unsafe package path")
        path = root / relative
        if not path.is_file() or path.is_symlink() or path.resolve() != path:
            raise ValueError(f"missing or unsafe package: {relative}")
        if path in paths:
            raise ValueError(f"duplicate package path: {relative}")
        paths.add(path)
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != item.get("sha256"):
            raise ValueError(f"package digest mismatch: {relative}")
        package = json.loads(raw)
        initial_memory(package, supported_isa={package["isa"]})
        source = package["test_source"]
        if source not in counts:
            raise ValueError(f"unreviewed source: {source}")
        expected_id = ("act4/" if source == "ACT4" else "riscv-dv/") + package["test_id"]
        if item.get("id") != expected_id or expected_id in ids:
            raise ValueError(f"duplicate or mismatched package ID: {expected_id}")
        ids.add(expected_id)
        expected_target = {
            "reset_pc": package["entry"],
            "load_ranges": [{"start": segment["address"],
                             "end": segment["address"] + segment["memory_size"]}
                            for segment in package["segments"]],
            "image_loading": "sparse_load_segments",
            "tohost_address": package["oracle"]["address"],
            "tohost_pass_value": package["oracle"]["pass_value"],
            "completion": package["completion"]["type"],
            "max_cycles": package["completion"]["max_cycles"],
        }
        if (item.get("source") != source or item.get("isa") != package["isa"]
                or item.get("hardware_execution") != "pending"
                or item.get("target") != expected_target):
            raise ValueError(f"catalog metadata mismatch: {relative}")
        if source == "ACT4":
            if (not relative.is_relative_to("catalog/v1/packages/act4-rv32im")
                    or item.get("reference_status") != "sail_host_checked"
                    or package.get("provenance", {}).get("revision") != catalog["producers"]["act4"]["upstream_revision"]):
                raise ValueError(f"ACT4 provenance mismatch: {relative}")
        else:
            if (not relative.is_relative_to("examples/riscv-dv")
                    or item.get("reference_status") != "spike_reference_validated"
                    or item.get("core_requirements") != package.get("core_requirements", {})
                    or not package.get("reference_validated")):
                raise ValueError(f"riscv-dv provenance mismatch: {relative}")
            verify_saved_package(path.parent, expected_manifest_sha256=item["sha256"])
        counts[source] += 1
    actual_act = set((root / "catalog/v1/packages/act4-rv32im").glob("*.json"))
    if counts != {"ACT4": 47, "riscv-dv": 2} or actual_act != paths & actual_act:
        raise ValueError("catalog and committed package set differ")
    return {"catalog_id": catalog["catalog_id"], "counts": counts}


if __name__ == "__main__":
    print(json.dumps(validate_catalog(), sort_keys=True))
