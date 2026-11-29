#!/usr/bin/env python3
"""Package bounded k58-nested without modifying the original massive bundle."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import zipfile

ROOT = Path(__file__).resolve().parent.parent.parent
BASE = ROOT / "dist/k58-massive-solver.zip"
BASE_SHA256 = "cc78f1d9f6f7901615b264c9ceaa3319bd152cd4caccc381a74ed742538bdb6a"
NEW_SOURCE = ROOT / "tools/k58-nested"
RUNTIME = ROOT / "tools/color-resolved-wallcc"
SOLVER_SHA256 = "a4a6dc61458f4fbb86cd4084e0249b0e93aae239816d58c3fb707a0a0bc7e48b"
CHECKER_SHA256 = "48891f3f9dfccbbebfc6a21fa9e6daa6b674900a3f65b16a0b0f7f21d8a03bce"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe_entry(info):
    name = info.filename
    path = PurePosixPath(name)
    require(name and not path.is_absolute() and "\\" not in name
            and not re.match(r"^[A-Za-z]:", name) and ".." not in path.parts,
            f"unsafe package path: {name}")
    kind = stat.S_IFMT(info.external_attr >> 16)
    require(info.is_dir() or kind in (0, stat.S_IFREG), f"non-regular entry: {name}")
    require(info.file_size <= 256 * 1024 * 1024, f"oversized entry: {name}")
    require(info.file_size / max(1, info.compress_size) <= 500, f"high ratio: {name}")


def require(value, message):
    if not value:
        raise ValueError(message)


def added_files():
    out = {}
    for path in sorted(NEW_SOURCE.iterdir()):
        if path.is_file() and (path.suffix in (".py", ".md") or path.name == "k58-nested"):
            out["tools/k58-nested/" + path.name] = path.read_bytes()
    k52_entry_files = {"k52cc.py", "palette_cc.py", "test_k52cc.py", "K52CC.md"}
    for path in sorted(RUNTIME.rglob("*")):
        relative = Path("tools/color-resolved-wallcc") / path.relative_to(RUNTIME)
        if (not path.is_file() or path.name in k52_entry_files
                or any(part in ("__pycache__", "selftest-work", ".scratch")
                       for part in path.parts)
                or path.suffix in (".drat", ".lrat", ".pyc", ".log")):
            continue
        if (path.suffix in (".py", ".md")
                or relative.parts[:3] == ("tools", "color-resolved-wallcc", "frozen")
                or relative.parts[:3] == ("tools", "color-resolved-wallcc", "helpers")
                or relative.parts[:3] == ("tools", "color-resolved-wallcc", "data")
                or relative.parts[:3] == ("tools", "color-resolved-wallcc", "color_cache")
                or relative in [Path("tools/color-resolved-wallcc/bin/kissat"),
                                 Path("tools/color-resolved-wallcc/bin/cadical-2.1.2"),
                                 Path("tools/color-resolved-wallcc/bin/drat-trim"),
                                 Path("tools/color-resolved-wallcc/tools/drat-trim")]):
            out[relative.as_posix()] = path.read_bytes()
    out["K58_NESTED.md"] = (NEW_SOURCE / "K58_NESTED.md").read_bytes()
    out["k58-nested"] = (NEW_SOURCE / "k58-nested").read_bytes()
    return out


def executable(name):
    return (name == "k58-nested" or name.endswith("/bin/kissat")
            or name.endswith("/bin/cadical-2.1.2") or name.endswith("/bin/drat-trim")
            or name.endswith("/tools/drat-trim") or name.endswith(".sh"))


def build(output, base):
    require(base.stat().st_size == BASE.stat().st_size and digest(base.read_bytes()) == BASE_SHA256,
            "baseline archive is not the validated massive-solver input")
    output = output.resolve()
    require(not output.exists(), f"refusing existing destination: {output}")
    output.mkdir(parents=True)
    archive = output / "k58-nested-solver.zip"
    additions = added_files()
    require(digest(additions["tools/color-resolved-wallcc/bin/cadical-2.1.2"]) == SOLVER_SHA256,
            "unexpected native CaDiCaL payload")
    require(digest(additions["tools/color-resolved-wallcc/tools/drat-trim"]) == CHECKER_SHA256,
            "unexpected drat-trim payload")
    original = []
    duplicated = set()
    with zipfile.ZipFile(base) as source, zipfile.ZipFile(
            archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as destination:
        for info in source.infolist():
            safe_entry(info)
            require(info.filename not in duplicated, "duplicate source ZIP name")
            duplicated.add(info.filename)
            require(info.filename.startswith("k58-solver/"), "unexpected source archive root")
            if info.is_dir():
                continue
            relative = info.filename[len("k58-solver/"):]
            data = source.read(info)
            require(len(data) == info.file_size, f"wrong source size: {info.filename}")
            destination.writestr(info, data)
            original.append({"path": relative, "bytes": len(data), "sha256": digest(data)})
            if relative in additions:
                require(data == additions[relative],
                        f"shared file unexpectedly differs: {relative}")
        for name, data in sorted(additions.items()):
            require(name not in duplicated, f"overwrote an original file: {name}")
            info = zipfile.ZipInfo("k58-solver/" + name, (2026, 11, 29, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            # Every copied blob above remains byte-identical. Only permissions of
            # newly added files need to be established deterministically here.
            info.external_attr = (stat.S_IFREG | (0o755 if executable(name) else 0o644)) << 16
            require(b"/" + b"workspace/nucleus/work/projects" not in data,
                    f"workspace-local path embedded in {name}")
            destination.writestr(info, data)
    manifest = {
        "format": "k58-nested-hash-frontier-1",
        "baseline_archive_sha256": BASE_SHA256,
        "changed_original_files": [],
        "original_files_unchanged": len(original),
        "original_hashes": original,
        "added_hashes": [{"path": name, "bytes": len(data), "sha256": digest(data),
                          "executable": executable(name)} for name, data in sorted(additions.items())],
        "validation_status": "see K58_NESTED validation report outside this package",
        "target_platform": "glibc-compatible Linux x86-64, CPython 3.10-3.13",
        "raw_pilot_outputs_included": False,
    }
    raw_manifest = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode()
    rows = original + manifest["added_hashes"]
    with zipfile.ZipFile(archive, "a", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as destination:
        manifest_info = zipfile.ZipInfo("k58-solver/NESTED_MANIFEST.json", (2026, 11, 29, 0, 0, 0))
        manifest_info.create_system = 3
        manifest_info.external_attr = (stat.S_IFREG | 0o644) << 16
        destination.writestr(manifest_info, raw_manifest)
        rows.append({"path": "NESTED_MANIFEST.json", "sha256": digest(raw_manifest)})
        sums = "".join(f"{entry['sha256']}  {entry['path']}\n"
                       for entry in sorted(rows, key=lambda entry: entry["path"]))
        info = zipfile.ZipInfo("k58-solver/NESTED_SHA256SUMS", (2026, 11, 29, 0, 0, 0))
        info.create_system = 3
        info.external_attr = (stat.S_IFREG | 0o644) << 16
        destination.writestr(info, sums.encode())
    result = {"archive": archive.name, "bytes": archive.stat().st_size,
              "sha256": digest(archive.read_bytes()),
              "original_files": len(original), "added_files": len(additions) + 2}
    (output / "k58-nested-solver.zip.sha256").write_text(
        result["sha256"] + "  k58-nested-solver.zip\n")
    (output / "build.json").write_bytes((json.dumps(result, indent=2, sort_keys=True) + "\n").encode())
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base", type=Path, default=BASE)
    p.add_argument("--out", type=Path, required=True, help="new directory under .scratch")
    args = p.parse_args()
    build(args.out, args.base.resolve())
