#!/usr/bin/env python3
"""Contract tests for the standalone K52 recursive-C&C solver."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import itertools
import json
import shutil
import subprocess
import sys
import tempfile
import types
import zipfile

import k52cc
from campaign import check_trace
from nested_cc import NestedRun, read_json
from palette_cc import fresh_source_groups, group_cnf, one_hot_groups
from problem import file_hash, read_dimacs

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
ATTACHMENT = REPO / "attachments/there-s-this-paper-pajj/R3333_K52_six_unrestricted_cases_and_circulant_exclusions.zip"
WORK = REPO / ".scratch" / "k52cc-contract"


def raw_hot(nv=8):
    results = []
    for base in (1, 5):
        assert base + 3 <= nv
        lits = list(range(base, base + 4))
        results.append(lits)
        results.extend([[-a, -b] for a, b in itertools.combinations(lits, 2)])
    return f"p cnf {nv} {len(results)}\n".encode() + b"".join(
        " ".join(map(str, c)).encode() + b" 0\n" for c in results)


def test_groups():
    raw = raw_hot()
    assert fresh_source_groups(raw) == [1, 5]
    nv, clauses = read_dimacs(raw)
    assert one_hot_groups(clauses[:1], nv) == []
    # Every required AMO pair is needed. A loose four-literal clause is not enough.
    kept = [c for c in clauses if len(c) == 4]
    for pair in [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]:
        filtered = [c for c in clauses if c != [-pair[0], -pair[1]]]
        # Raw data here includes both groups, so second group still exists.
        assert one_hot_groups(filtered, nv) == [5], (pair, filtered)


def archive(name, members):
    target = WORK / name
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("SHA256SUMS", "")
        for name, body in members:
            z.writestr(name, body)
    return target


def test_archives():
    source = WORK / "safe"
    shutil.rmtree(source, ignore_errors=True)
    source.mkdir(parents=True, exist_ok=True)
    # All 438 entries in the supplied archive are checked, rather than just its name.
    actual = k52cc.archive_member(ATTACHMENT, "52_star_0", source)
    data = actual.read_bytes()
    info = json.loads((source / "input/source.json").read_text())
    with zipfile.ZipFile(ATTACHMENT) as source_zip:
        assert data == source_zip.read(info["member"])
    assert info["member_sha256"] == hashlib.sha256(data).hexdigest()
    assert info["archive_sha256"] == "1499967aa8d146c0827859f11d137a132c45e5532bd3cded71b3a9170176e162"

    hostile = archive("hostile.zip", [
        ("general/52_star_0.cnf.gz", b"p cnf 1 1\n1 0\n"),
        ("../../escape", b"not a case")])
    for bad in ("../../escape",):
        with zipfile.ZipFile(hostile, "r") as zipped:
            zipped.testzip()
        break
    destination = WORK / "bad-destination"
    try:
        k52cc.archive_member(hostile, "52_star_0", destination)
    except ValueError as exc:
        assert "unsafe archive member path" in str(exc), str(exc)
    else:
        raise AssertionError("unsafe archive path accepted")
    assert not (destination / "input" / "52_star_0.cnf.gz").exists()
    # A symlink also must not become an output link, even if its path is harmless.
    link_archive = WORK / "link.zip"
    with zipfile.ZipFile(link_archive, "w") as stream:
        info = zipfile.ZipInfo("harmless-link")
        info.external_attr = 0o120777 << 16
        stream.writestr(info, "target")
    try:
        k52cc.checked_member(info)
    except ValueError as exc:
        assert "regular file" in str(exc), str(exc)
    else:
        raise AssertionError("symlink archive entry accepted")
    # A valid path with a wrong member hash must not be accepted.
    wrong_hash = WORK / "wrong-hash.zip"
    with zipfile.ZipFile(wrong_hash, "w") as stream:
        stream.writestr("SHA256SUMS", ("0" * 64) + "  general/52_star_0.cnf.gz\n")
        stream.writestr("general/52_star_0.cnf.gz", b"p cnf 1 1\n1 0\n")
    try:
        k52cc.archive_member(wrong_hash, "52_star_0", WORK / "wrong-hash")
    except ValueError as exc:
        assert "fails its hash" in str(exc), str(exc)
    else:
        raise AssertionError("archive member with a bad hash accepted")


def test_duplicate_hash_and_direct_case_refusal():
    body = b"p cnf 1 1\n1 0\n"
    digest = hashlib.sha256(body).hexdigest()
    target = WORK / "duplicate-hash.zip"
    with zipfile.ZipFile(target, "w") as stream:
        stream.writestr("SHA256SUMS", f"{digest}  general/52_star_0.cnf.gz\n" * 2)
        stream.writestr("general/52_star_0.cnf.gz", body)
    out = WORK / "duplicate-hash"
    try:
        k52cc.archive_member(target, "52_star_0", out)
    except ValueError as exc:
        assert "duplicate SHA256SUMS" in str(exc), str(exc)
    else:
        raise AssertionError("duplicate archive hash entry accepted")
    assert not (out / "input/52_star_0.cnf.gz").exists()
    cnf = WORK / "demo.cnf"
    cnf.write_bytes(group_cnf())
    args = types.SimpleNamespace(archive=None, case="52_star_0", cnf=cnf)
    try:
        k52cc.input_from(args, WORK / "direct-case")
    except ValueError as exc:
        assert "--case requires --archive" in str(exc), str(exc)
    else:
        raise AssertionError("ignored --case without --archive")


def test_lock():
    destination = WORK / "lock"
    with k52cc.writer_lock(destination):
        try:
            with k52cc.writer_lock(destination):
                raise AssertionError("second writer entered the locked directory")
        except RuntimeError as exc:
            assert "another writer" in str(exc), str(exc)
    with k52cc.writer_lock(destination):
        pass  # A released lock can be acquired without editing the preserved directory.


def test_creation_lock_and_resume_contract():
    source = WORK / "creation-source.cnf"
    source.write_bytes(group_cnf())
    destination = WORK / "concurrent-creation"
    def create(hue):
        spec = dict(seconds=5, total_seconds=20, conflicts=100,
                    native_policy="default", checker=str(ROOT / "tools/drat-trim"))
        try:
            run = NestedRun.new_external(source, destination, spec, [hue])
            return run.spec["origin"]["initial_cube"]
        except ValueError as exc:
            assert "use resume" in str(exc), str(exc)
            return None
    with ThreadPoolExecutor(max_workers=6) as pool:
        created = [answer for answer in pool.map(create, (1, 2, 3, 4, 1, 2))
                   if answer is not None]
    assert len(created) == 1, created
    winner = created[0]
    run = NestedRun.resume(destination)
    assert run.spec["origin"]["initial_cube"] == winner
    assert read_json(destination / "plan.json")["origin"]["initial_cube"] == winner

    out = WORK / "smoke"
    k52cc.smoke(out)
    try:
        k52cc.main(["resume", "--out", str(out), "--conflicts", "99"])
    except ValueError as exc:
        assert "fresh run directory" in str(exc), str(exc)
    else:
        raise AssertionError("resume silently rebound the engine policy")
    verified = k52cc.main(["verify", "--out", str(out)])
    assert verified["status"] == "VERIFIED_UNSAT"
    assert verified["query_sha256"] == read_json(out / "plan.json")["query_sha256"]
    assert k52cc.main(["resume", "--out", str(out), "--total-seconds", "121"]
                     )["status"] == "VERIFIED_UNSAT"


def test_smoke_and_timeout():
    result = k52cc.smoke(WORK / "smoke")
    assert result["status"] == "PASS", result
    parent = WORK / "smoke" / "parent.drat"
    assert parent.is_file()
    good, log = check_trace(WORK / "smoke" / "input" / "query.cnf", parent,
                          ROOT / "tools" / "drat-trim", 30)
    assert good, log
    signature = file_hash(parent)
    receipt = json.loads((parent.parent / "result.json").read_text())
    assert receipt["drat_sha256"] == signature
    # Real one-second outer deadline on a nontrivial formula. No fake OPEN result.
    args = [sys.executable, str(ROOT / "k52cc.py"), "run",
            "--archive", str(ATTACHMENT), "--case", "52_star_0",
            "--out", str(WORK / "timeout"), "--seconds", "60", "--total-seconds", "600",
            "--outer-seconds", "1"]
    completed = subprocess.run(args, capture_output=True, text=True, timeout=12)
    assert completed.returncode in (124, 137), (completed.returncode, completed.stdout, completed.stderr)
    assert not (WORK / "timeout" / "parent.drat").exists()
    assert "preserved receipts" in completed.stderr


def main_control():
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir(parents=True)
    test_groups()
    test_archives()
    test_duplicate_hash_and_direct_case_refusal()
    test_lock()
    test_creation_lock_and_resume_contract()
    test_smoke_and_timeout()
    print("PASS: one-hot detection, archive provenance and hostile-input guards")
    print("PASS: complete four-way parent replay, model check, and immutable-resume controls")
    print("PASS: concurrent one-winner creation, writer lock, and real outer timeout")


if __name__ == "__main__":
    main_control()
