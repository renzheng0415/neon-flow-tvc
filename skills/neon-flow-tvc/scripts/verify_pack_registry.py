#!/usr/bin/env python3
"""Verify neon-flow-tvc pluggable edit pack registry and brand-neutrality."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

FORBIDDEN_PACK_BRAND_TOKENS = [
    "喜茶",
    "HEYTEA",
    "瑞幸",
    "luckin",
    "霸王茶姬",
    "CHAGEE",
    "茶百道",
    "ChaPanda",
    "Manner",
    "好利来",
    "Holiland",
    "杨枝甘露",
    "西米",
    "海盐坚果",
    "太妃榛香",
    "初雪苹果糖",
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate assets/packs/registry.json and brand-neutral edit packs.")
    parser.add_argument("--packs-dir", required=True, help="Path to assets/packs directory")
    args = parser.parse_args()

    packs_dir = Path(args.packs_dir).expanduser().resolve()
    reg_path = packs_dir / "registry.json"
    if not reg_path.is_file():
        sys.stderr.write(f"ERROR: registry.json not found at {reg_path}\n")
        return 1

    try:
        reg = json.loads(reg_path.read_text(encoding="utf-8"))
    except Exception as exc:
        sys.stderr.write(f"ERROR: invalid registry.json: {exc}\n")
        return 1

    errors: list[str] = []
    packs = reg.get("packs", [])
    if not isinstance(packs, list) or not packs:
        errors.append("registry.json must define a non-empty 'packs' list")

    ids = set()
    for p in packs:
        pid = p.get("id", "")
        if not pid:
            errors.append("Pack entry missing 'id'")
            continue
        if pid in ids:
            errors.append(f"Duplicate pack id: {pid}")
        ids.add(pid)

        for key in ("spec_path", "schema_path"):
            rel = p.get(key)
            if not rel:
                errors.append(f"Pack {pid} missing {key}")
                continue
            fp = (packs_dir / rel).resolve()
            if packs_dir not in fp.parents:
                errors.append(f"Pack {pid} {key} escapes packs_dir: {rel}")
                continue
            if not fp.is_file():
                errors.append(f"Pack {pid} {key} does not exist: {rel}")
                continue
            txt = fp.read_text(encoding="utf-8")
            if key == "schema_path":
                try:
                    json.loads(txt)
                except Exception as exc:
                    errors.append(f"Pack {pid} schema JSON invalid: {exc}")
            low = txt.lower()
            for tok in FORBIDDEN_PACK_BRAND_TOKENS:
                if tok.lower() in low:
                    errors.append(f"Pack {pid} file '{rel}' contains hardcoded brand/ingredient residue: '{tok}'")

    default_pack = reg.get("default_pack")
    if default_pack not in ids:
        errors.append(f"default_pack '{default_pack}' is not registered in packs[]")

    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        print(f"PACK REGISTRY CHECK FAILED: {len(errors)} error(s)")
        return 1

    print(f"PACK REGISTRY CHECK PASSED: {len(packs)} pack(s) verified ({', '.join(sorted(ids))}), default={default_pack}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
