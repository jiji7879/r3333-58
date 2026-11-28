#!/usr/bin/env python3
"""Build a deterministic, relocatable k52cc bundle; do not include run evidence."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / "tools/color-resolved-wallcc"
ARCHIVE = ROOT / ("attachments/there-s-this-paper-pajj/"
                  "R3333_K52_six_unrestricted_cases_and_circulant_exclusions.zip")
VENDOR = ROOT / "dist/k58-solver.zip"
ARCHIVE_SHA256 = "1499967aa8d146c0827859f11d137a132c45e5532bd3cded71b3a9170176e162"
MEMBER_SHA256 = "192495e42d0cd1ce68d59b47180decb4d72a74bbf740247d59635fbd8bf9ecad"
BODY_SHA256 = "1a660925135154c8557a0aa7526d5138b2aaf8d3e9939293d5e6e9d0c13601fe"
WHEELS = [
    "python_sat-1.9.dev22-cp310-cp310-manylinux_2_24_x86_64.manylinux_2_28_x86_64.whl",
    "python_sat-1.9.dev22-cp311-cp311-manylinux_2_24_x86_64.manylinux_2_28_x86_64.whl",
    "python_sat-1.9.dev22-cp312-cp312-manylinux_2_24_x86_64.manylinux_2_28_x86_64.whl",
    "python_sat-1.9.dev22-cp313-cp313-manylinux_2_24_x86_64.manylinux_2_28_x86_64.whl",
    "six-1.17.0-py2.py3-none-any.whl",
]
EXECUTABLE = {"k52cc", "setup.sh", "tools/color-resolved-wallcc/bin/cadical-2.1.2",
              "tools/color-resolved-wallcc/bin/kissat",
              "tools/color-resolved-wallcc/bin/drat-trim",
              "tools/color-resolved-wallcc/tools/drat-trim"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require_hash(data, expected, name):
    if digest(data) != expected:
        raise ValueError(f"unexpected source hash for {name}")


def source_files():
    files = {}
    for name in ("k52cc", "setup.sh"):
        files[name] = (ROOT / "tools/k52cc_packaging" / name).read_bytes()
    files["README.md"] = (SOURCES / "K52CC.md").read_bytes()
    files[str(ARCHIVE.relative_to(ROOT))] = ARCHIVE.read_bytes()
    for path in sorted(SOURCES.rglob("*")):
        relative = path.relative_to(ROOT).as_posix()
        if (path.is_dir() or path.suffix in {".cnf", ".drat", ".lrat", ".log", ".pyc"}
                or any(part in {"__pycache__", "selftest-work", ".scratch"}
                       for part in path.parts)):
            continue
        if (path.suffix in (".py", ".md") or path in
                [SOURCES / "bin/cadical-2.1.2", SOURCES / "bin/kissat",
                 SOURCES / "bin/drat-trim", SOURCES / "tools/drat-trim"]
                or relative.startswith("tools/color-resolved-wallcc/frozen/")
                or relative.startswith("tools/color-resolved-wallcc/helpers/")
                or relative.startswith("tools/color-resolved-wallcc/data/")
                or relative.startswith("tools/color-resolved-wallcc/color_cache/")):
            files[relative] = path.read_bytes()
    with zipfile.ZipFile(ARCHIVE) as archive:
        names = [item.filename for item in archive.infolist()]
        if len(names) != len(set(names)):
            raise ValueError("duplicate supplied archive member")
        hashes = {}
        for raw in archive.read("SHA256SUMS").decode().splitlines():
            match = re.fullmatch(r"([0-9a-f]{64})  (.+)", raw)
            if match is None:
                raise ValueError("unexpected supplied SHA256SUMS format")
            hashes[match.group(2)] = match.group(1)
        name = "general/52_star_0.cnf.gz"
        case = archive.read(name)
        require_hash(case, hashes[name], name)
        require_hash(case, MEMBER_SHA256, name)
        import gzip
        require_hash(gzip.decompress(case), BODY_SHA256, "uncompressed 52_star_0")
        files["cases/52_star_0.cnf.gz"] = case
    require_hash(files[str(ARCHIVE.relative_to(ROOT))], ARCHIVE_SHA256, "K52 archive")
    with zipfile.ZipFile(VENDOR) as archive:
        for name in WHEELS:
            files[f"vendor/wheels/{name}"] = archive.read(f"k58-solver/wheels/{name}")
    return files


def build(output):
    output = output.resolve()
    if output.exists():
        raise ValueError(f"refusing an existing build destination: {output}")
    bundle = output / "k52cc-solver"
    bundle.mkdir(parents=True)
    files = source_files()
    executable = {path for path in files if path in EXECUTABLE}
    for relative, data in sorted(files.items()):
        path = bundle / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        path.chmod(0o755 if relative in executable else 0o644)
        data = path.read_bytes()
        if data != files[relative] or b"/workspace/nucleus/work/projects" in data:
            raise ValueError(f"copied bytes or relocation identity changed: {relative}")
    manifest = {
        "format": "k52cc-solver-1",
        "platform": "glibc-compatible Linux x86-64",
        "python": "CPython 3.10-3.13 with venv",
        "setup_network": "disabled by PIP_NO_INDEX=1",
        "files": [{"path": path, "sha256": digest(data),
                   "bytes": len(data), "mode": "0755" if path in executable else "0644"}
                  for path, data in sorted(files.items())],
        "supplied_archive_sha256": ARCHIVE_SHA256,
        "default_case_body_sha256": BODY_SHA256,
        "validation_status": "bundle build only; freshly unpacked tests are separate",
    }
    manifest_path = bundle / "MANIFEST.json"
    manifest_path.write_bytes((json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode())
    manifest_path.chmod(0o644)
    checksum_rows = [entry for entry in manifest["files"]]
    checksum_rows.append({"path": "MANIFEST.json", "sha256": digest(manifest_path.read_bytes())})
    sums = "".join(f"{entry['sha256']}  {entry['path']}\n"
                   for entry in sorted(checksum_rows, key=lambda x: x["path"]))
    (bundle / "MANIFEST.SHA256").write_bytes(sums.encode())
    (bundle / "MANIFEST.SHA256").chmod(0o644)
    archive_path = output / "k52cc-solver.zip"
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=6) as archive:
        for path in sorted(bundle.rglob("*")):
            if path.is_file():
                relative = path.relative_to(bundle).as_posix()
                info = zipfile.ZipInfo(f"{bundle.name}/{relative}", (2026, 11, 28, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                mode = path.stat().st_mode & 0o777
                info.external_attr = (0o100000 | mode) << 16
                archive.writestr(info, path.read_bytes())
    require_hash((bundle / str(ARCHIVE.relative_to(ROOT))).read_bytes(),
                 ARCHIVE_SHA256, "packaged K52 archive")
    result = {"archive": archive_path.name, "bytes": archive_path.stat().st_size,
              "sha256": digest(archive_path.read_bytes()), "sources": len(files),
              "files": sum(1 for path in bundle.rglob("*") if path.is_file())}
    (output / "build.json").write_bytes((json.dumps(result, indent=2, sort_keys=True) + "\n").encode())
    (output / "k52cc-solver.zip.sha256").write_text(
        f"{result['sha256']}  {archive_path.name}\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True,
                        help="new directory under .scratch for the bundle and ZIP")
    build(parser.parse_args().output)
