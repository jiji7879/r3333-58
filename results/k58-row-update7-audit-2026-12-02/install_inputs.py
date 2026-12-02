#!/usr/bin/env python3
"""Install the archive's untracked inputs into an explicitly chosen checkout.

This is a deliberate, fail-closed installation, not part of verification.
Existing identical files are accepted; mismatched files are never overwritten.
No tracked project source is included here or written by this tool.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--inputs", type=Path, required=True,
                    help="the extracted archive's inputs directory")
    args = ap.parse_args()
    repo = args.repo.resolve()
    inputs = args.inputs.resolve()
    assert repo.is_dir(), repo
    assert inputs.is_dir(), inputs
    installed = []
    for source in sorted(p for p in inputs.rglob("*") if p.is_file()):
        relative = source.relative_to(inputs)
        assert ".." not in relative.parts and not relative.is_absolute()
        destination = repo / relative
        source_hash = sha(source)
        if destination.exists():
            assert destination.is_file(), destination
            assert sha(destination) == source_hash, (
                "REFUSING TO OVERWRITE MISMATCHED INPUT", str(destination),
                source_hash, sha(destination))
            action = "already_identical"
        else:
            destination.parent.mkdir(parents=True, exist_ok=True)
            temporary = destination.with_name(destination.name + ".tmp-install-" + str(os.getpid()))
            assert not temporary.exists(), temporary
            try:
                temporary.write_bytes(source.read_bytes())
                assert sha(temporary) == source_hash
                temporary.rename(destination)
            finally:
                if temporary.exists():
                    temporary.unlink()
            action = "installed"
        assert sha(destination) == source_hash
        installed.append({"path": relative.as_posix(), "sha256": source_hash, "action": action})
    print(json.dumps({"repo": str(repo), "inputs": len(installed), "files": installed}, indent=2))


if __name__ == "__main__":
    main()
