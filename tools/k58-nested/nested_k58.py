#!/usr/bin/env python3
"""Bounded, parallel recursive cube-and-conquer for frozen K58 wall rows.

This is a new frontend, not an existing k58 command. It inherits fresh native
leaf evidence and parent composition from NestedRun but never uses a binary
path string as a filesystem name. OPEN is not a refutation, and only a fully
replayed root tree may emit parent.drat.
"""
from __future__ import annotations

import argparse
from collections import Counter, deque
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from contextlib import contextmanager
import fcntl
import hashlib
import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
# Retained NestedRun probe helpers use argparse-like policy objects internally.
import time

from campaign import check_trace
from native_leaf import BINARY
from nested_cc import NestedRun, atomic_json, find_row_cube, read_json
from problem import file_hash, lookup, require

TOOLS = Path(__file__).resolve().parent.parent / "color-resolved-wallcc"
CHECKER = TOOLS / "tools/drat-trim"
SCHEMA = "k58-nested-hash-frontier-1"
EXPECTED_SOLVER = "a4a6dc61458f4fbb86cd4084e0249b0e93aae239816d58c3fb707a0a0bc7e48b"
EXPECTED_CHECKER = "48891f3f9dfccbbebfc6a21fa9e6daa6b674900a3f65b16a0b0f7f21d8a03bce"


def path_identity(node, plan_id):
    """An injective logical path/cube record, with a bounded filesystem key."""
    context = json.dumps({"plan_id": plan_id, "node": node["node"], "cube": node["cube"]},
                         sort_keys=True, separators=(",", ":")).encode()
    # A hash-name collision fails when the saved full record disagrees; it never
    # silently aliases separate nodes. Existing evidence already uses SHA-256 pins.
    return "r" + hashlib.sha256(context).hexdigest()


@contextmanager
def writer_lock(out):
    out.mkdir(parents=True, exist_ok=True)
    with (out / ".writer.lock").open("a+b") as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError("another k58-nested writer holds this output directory") from exc
        stream.write(f"pid={os.getpid()} time={time.time()}\n".encode())
        stream.flush()
        yield


class HashedNestedRun(NestedRun):
    """NestedRun with filesystem-safe node paths and bounded parallel breadth."""

    def __init__(self, out, spec):
        require(spec.get("schema", SCHEMA) == SCHEMA, "plan schema mismatch")
        super().__init__(out, dict(spec, schema=SCHEMA))

    @classmethod
    def new_external(cls, source, out, spec, cube=()):
        return super().new_external(source, out, dict(spec, schema=SCHEMA), cube)

    def node_dir(self, node):
        return self._root / path_identity(node, self.spec["plan_id"])

    def receipt_inventory(self):
        result = Counter()
        for path in self._root.glob("r*/receipt.json"):
            result[read_json(path)["status"]] += 1
        return dict(sorted(result.items()))

    def frontier(self):
        pending = []
        def visit(node):
            path = self.receipt_path(node)
            if not path.exists():
                pending.append(dict(node=node["node"], cube=node["cube"], status="NOT_RUN"))
                return
            rec = read_json(path)
            if rec["status"] == "SPLIT":
                for child in self.rec_children(node, rec):
                    visit(child)
            elif rec["status"] != "CHECKED_UNSAT":
                pending.append(dict(node=node["node"], cube=node["cube"], status=rec["status"]))
        visit(dict(node="r", cube=[]))
        return pending

    def run_metadata(self):
        return {"schema": SCHEMA, "limits": {key: self.spec[key] for key in
                ("depth", "frontier", "max_nodes", "workers", "storage_gb")},
                "receipts": self.receipt_inventory(),
                "accounted_wall_s": round(self.spent_records(), 3),
                "storage_bytes": storage_bytes(self)}

    def report(self, model_rec, queue):
        report = super().report(model_rec, queue)
        # NestedRun published its core result before subclass metadata is added.
        # Preserve the extended view atomically; it never alters the proof context.
        report.update(self.run_metadata())
        report["pending"] = self.frontier()
        atomic_json(self.out / "result.json", report)
        return report

    def execute(self):
        """Breadth wave with real subprocesses, reservations and serialization.

        A task produces at most one newly written receipt. Parallel time
        reservations bound planned leaf attempts, while recorded split/check
        costs remain additional accounting, not an exact CPU or wall deadline.
        """
        import threading
        lock = threading.Lock()
        reserved = [0]
        planned = {rec["node"] for rec in self._logical_receipts()}
        queue = deque([dict(node="r", cube=[])])
        deferred = []
        stop_new = None
        model = None
        started = time.monotonic()

        def consume(node):
            rec = self.probe(node, int(self.spec["seconds"]))
            if rec["status"] == "OPEN":
                rec["_children"] = self.split(node) if len(node["cube"]) < self.spec["depth"] else []
                rec["_depth_blocked"] = len(node["cube"]) >= self.spec["depth"]
            return rec

        def run_task(node):
            try:
                return node, consume(node)
            finally:
                with lock:
                    reserved[0] -= self.spec["seconds"]

        with ThreadPoolExecutor(max_workers=self.spec["workers"]) as pool:
            futures = {}
            while queue or futures:
                if stop_new is None:
                    if not self.storage_ok():
                        stop_new = "storage_gb"
                    elif len(queue) + len(futures) + len(deferred) > self.spec["frontier"]:
                        # Stop rather than explode a breadth wave beyond its stated bound.
                        while queue:
                            deferred.append(queue.popleft())
                        stop_new = "frontier"
                        atomic_json(self.out / "blocked.json", {
                            "schema": SCHEMA, "reason": stop_new,
                            "nodes": deferred, "time": time.time()})
                while (queue and stop_new is None and len(futures) < self.spec["workers"]
                       and planned_room(self, planned, queue[0]
                                        ) and reserve_room(self, reserved[0])):
                    node = queue.popleft()
                    old = planned
                    planned = set(old)
                    if self.receipt_path(node).exists():
                        rec = read_json(self.receipt_path(node))
                        if rec["status"] == "SPLIT":
                            # No need to reserve an expensive leaf attempt for a cached split.
                            if self.remaining() < self.spec["seconds"] and reserved[0]:
                                queue.appendleft(node)
                                break
                        planned.add(node["node"])
                    else:
                        planned.add(node["node"])
                    with lock:
                        reserved[0] += self.spec["seconds"]
                    futures[pool.submit(run_task, node)] = node
                if not futures:
                    if queue and stop_new is None:
                        # Only after a submission pass with no worker available is
                        # this a genuine cap, never merely a completed worker whose
                        # newly produced children have not yet been submitted.
                        stop_new = ("max_nodes" if not planned_room(self, planned, queue[0])
                                    else "attempt_budget")
                    break
                done, unused = wait(tuple(futures), timeout=0.2,
                                    return_when=FIRST_COMPLETED)
                if not done:
                    continue
                for future in sorted(done, key=lambda f: futures[f]["node"]):
                    node = futures.pop(future)
                    node, rec = future.result()
                    self.log(dict(node=node["node"], status=rec["status"],
                                  cube_depth=len(node["cube"]),
                                  spent_wall_s=round(self.spent_records(), 3),
                                  directory=str(self.node_dir(node).relative_to(self.out))))
                    if rec["status"] in ("CHECKED_SAT", "CHECK_FAILED"):
                        model = rec
                        stop_new = rec["status"]
                        for pending in futures:
                            pending.cancel()
                        while queue:
                            deferred.append(queue.popleft())
                        break
                    if rec["status"] in ("OPEN", "SPLIT"):
                        children = rec.pop("_children", None)
                        if children is None and rec["status"] == "SPLIT":
                            children = self.rec_children(node, rec)
                        if children:
                            if len(queue) + len(futures) + len(deferred) + len(children) > self.spec["frontier"]:
                                deferred.extend(children)
                                stop_new = "frontier"
                            else:
                                queue.extend(children)
                        else:
                            node["block_reason"] = ("depth" if rec.pop("_depth_blocked", False)
                                                    else "no_fresh_split")
                            deferred.append(node)
                    rec.pop("_children", None)
                    rec.pop("_depth_blocked", None)
                # Newly queued children are submitted on the next loop iteration.
            if queue:
                deferred.extend(queue)
        if stop_new == "frontier" or deferred:
            atomic_json(self.out / "blocked.json", {
                "schema": SCHEMA, "reason": stop_new or "depth_or_budget_or_node_cap",
                "nodes": deferred, "time": time.time(),
                "elapsed_wall_s": time.monotonic() - started})
        result = self.report(model, list(deferred))
        result["stop_reason"] = stop_new or "frontier_empty"
        return result

    def _logical_receipts(self):
        return [read_json(path) for path in sorted(self._root.glob("r*/receipt.json"))]

    def storage_ok(self):
        limit = self.spec["storage_gb"]
        if limit is None:
            return True
        used = storage_bytes(self)
        return used < limit * (1024 ** 3)


def storage_bytes(run):
    """Sample metadata while native temporary directories may be cleaned up."""
    total = 0
    for directory, subdirs, files in os.walk(run.out, onerror=lambda unused: None):
        for name in files:
            try:
                total += (Path(directory) / name).stat().st_size
            except FileNotFoundError:
                pass  # A transient native/check sample is no longer present.
    return total


def planned_room(run, planned, node):
    if node["node"] in planned or run.receipt_path(node).exists():
        return True
    return len(planned) < run.spec["max_nodes"]


def reserve_room(run, reserved):
    return run.remaining() - reserved >= run.spec["seconds"]


def parser():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("run", "resume", "verify", "status", "smoke", "doctor"):
        q = sub.add_parser(name)
        if name != "doctor":
            q.add_argument("--out", type=Path, required=True)
        if name == "run":
            q.add_argument("--row", required=True, help="full or unique frozen K58 wall-row prefix")
            q.add_argument("--tier", choices=("first", "retry"), default="first")
            q.add_argument("--cube", default="", help="explicit initial assumptions, not derived units")
        if name in ("run", "resume", "verify", "status"):
            q.add_argument("--outer-seconds", type=int)
        if name in ("run", "resume"):
            for option, default in (("seconds", 60), ("total-seconds", 240),
                                    ("conflicts", 100000), ("check-seconds", 120),
                                    ("lookahead", 12), ("max-nodes", 32),
                                    ("depth", 4), ("frontier", 64), ("workers", 2),
                                    ("storage-gb", 16)):
                q.add_argument("--" + option, type=float if option == "storage-gb" else int,
                               default=default if name == "run" else None)
            q.add_argument("--method", choices=("isolated", "compact"),
                           default="isolated" if name == "run" else None)
    return ap


def doctor():
    require(file_hash(BINARY) == EXPECTED_SOLVER and file_hash(CHECKER) == EXPECTED_CHECKER,
            "native binary identity mismatch")
    scratch = TOOLS.parent.parent / ".scratch"
    scratch.mkdir(parents=True, exist_ok=True)
    import tempfile
    with tempfile.TemporaryDirectory(prefix=".nested-doctor-", dir=scratch) as name:
        cnf = Path(name) / "contradiction.cnf"
        proof = Path(name) / "empty.drat"
        cnf.write_bytes(b"p cnf 1 2\n1 0\n-1 0\n")
        proof.write_bytes(b"")
        ok, log = check_trace(cnf, proof, CHECKER, 30)
        require(ok, log)
    import pysat
    result = {"status": "PASS", "python_sat": pysat.__version__,
              "cadical_sha256": file_hash(BINARY), "drat_trim_sha256": file_hash(CHECKER)}
    print(json.dumps(result, indent=2, sort_keys=True))
    return result


def toy_forbidden(nv=3):
    clauses = [[sign * (i + 1) for i, sign in enumerate(signs)]
               for signs in itertools.product((1, -1), repeat=nv)]
    return (f"p cnf {nv} {len(clauses)}\n".encode()
            + b"".join(" ".join(map(str, c)).encode() + b" 0\n" for c in clauses))


def smoke(out):
    """Complete small control; only bounded-depth driver attempts are forced OPEN."""
    with writer_lock(out):
        spec = dict(seconds=5, total_seconds=60, conflicts=1000,
                    check_seconds=30, lookahead=4, max_nodes=31,
                    depth=3, frontier=16, workers=2, storage_gb=1,
                    method="isolated", native_policy="default", again=False,
                    checker=str(CHECKER))
        (out / "toy.cnf").write_bytes(toy_forbidden())
        run = HashedNestedRun.new_external(out / "toy.cnf", out, spec)
        normal = run.probe
        def forced(node, remaining):
            if len(node["cube"]) < run.spec["depth"] and not run.receipt_path(node).exists():
                # Do not use the solver result here, even though the toy root is easy.
                directory = run.node_dir(node)
                directory.mkdir(parents=True, exist_ok=True)
                from native_leaf import BINARY as solver
                from nested_cc import SCHEMA as RECEIPT
                rec = dict(schema=RECEIPT, status="OPEN", node=node["node"], cube=node["cube"],
                           plan_id=run.spec["plan_id"],
                           policy=dict(engine="native", native_policy="default",
                                       solver_sha256=file_hash(solver), conflicts=spec["conflicts"],
                                       checker_sha256=file_hash(CHECKER)),
                           allocated_seconds=remaining, elapsed_wall_s=0.01,
                           accounted_wall_s=0.01, reason="DRIVER_CONTROL: forced bounded-depth OPEN")
                atomic_json(run.receipt_path(node), rec)
                return rec
            return normal(node, remaining)
        run.probe = forced
        from nested_cc import SCHEMA as RECEIPT, inner_coverage
        def prescribed_split(node):
            # Explicitly choose 1,2,3 so the smoke tree depth is deterministic.
            # No production heuristic or condition is patched in this project.
            assert len(node["cube"]) < 3
            split = len(node["cube"]) + 1
            children = [dict(node=node["node"] + "1", cube=node["cube"] + [split]),
                        dict(node=node["node"] + "0", cube=node["cube"] + [-split])]
            started = time.monotonic()
            coverage = inner_coverage([c["cube"] for c in children], run.base,
                                      run.node_dir(node) / "cover",
                                      parent_cube=node["cube"], seconds=5)
            require(coverage["exhaustive"], "smoke split coverage failed")
            rec = dict(schema=RECEIPT, status="SPLIT", node=node["node"], cube=node["cube"],
                       plan_id=run.spec["plan_id"], split=split,
                       children=[c["node"] for c in children], cover=coverage,
                       split_wall_s=time.monotonic() - started,
                       policy=dict(engine="native", native_policy="default",
                                   solver_sha256=file_hash(BINARY), conflicts=spec["conflicts"],
                                   checker_sha256=file_hash(CHECKER)))
            run.store_split_receipt(node, rec)
            return children
        run.split = prescribed_split
        report = run.execute()
        require(report["status"] == "VERIFIED_UNSAT", report)
        require(report["receipts"] == {"CHECKED_UNSAT": 8, "SPLIT": 7}, report["receipts"])
        require(len(report["pending"]) == 0, report["pending"])
        assert max(len(path.name) for path in run.out.rglob("*")) < 256
        saved = run.out / "parent.drat"
        raw = saved.read_bytes()
        saved.write_bytes(raw[:-1])
        assert saved.stat().st_size == len(raw) - 1, "corrupt control did not change proof"
        ok, log = check_trace(run.base, saved, CHECKER, 30)
        require(not ok, f"truncated parent proof was accepted: {log}")
        saved.write_bytes(raw)
        replay = HashedNestedRun.resume(out).rerun_verification()
        require(replay["status"] == "VERIFIED_UNSAT", replay)
        return {"status": "PASS", "complete_parent_replayed": True,
                "truncated_parent_rejected": True, "receipts": dict(report["receipts"]),
                "parent_drat_sha256": file_hash(saved),
                "query_sha256": file_hash(run.base), "path_components_bounded": True}


def outer_deadline(argv):
    early = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    early.add_argument("--outer-seconds", type=int)
    known, unused = early.parse_known_args(argv)
    seconds = known.outer_seconds
    if seconds is None or os.environ.get("K58_NESTED_INNER_TIMEOUT") == "1":
        return None
    require(seconds > 0, "outer-seconds must be positive")
    timeout = shutil.which("timeout")
    require(timeout, "GNU timeout is required for --outer-seconds")
    command = [timeout, "--kill-after=5s", str(seconds), sys.executable,
               str(Path(__file__).resolve()), *argv]
    completed = subprocess.run(command, env=dict(os.environ, K58_NESTED_INNER_TIMEOUT="1"),
                               check=False)
    if completed.returncode in (124, 137):
        print("outer deadline reached; saved receipts remain OPEN", file=sys.stderr)
    return completed.returncode


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    outer = outer_deadline(argv)
    if outer is not None:
        return outer
    args = parser().parse_args(argv)
    if args.cmd == "doctor":
        return doctor()
    out = args.out.resolve()
    if args.cmd == "smoke":
        result = smoke(out)
    elif args.cmd == "run":
        for key in ("seconds", "total_seconds", "conflicts", "check_seconds", "lookahead",
                    "max_nodes", "depth", "frontier", "workers"):
            require(getattr(args, key) > 0, f"{key} must be positive")
        require(args.storage_gb > 0 and args.total_seconds >= args.seconds, "invalid budgets")
        with writer_lock(out):
            row = lookup(args.row)
            spec = dict(seconds=args.seconds, total_seconds=args.total_seconds,
                        conflicts=args.conflicts, check_seconds=args.check_seconds,
                        lookahead=args.lookahead, max_nodes=args.max_nodes,
                        depth=args.depth, frontier=args.frontier, workers=args.workers,
                        storage_gb=args.storage_gb, method=args.method, native_policy="default",
                        again=False, row=row, tier=args.tier, checker=str(CHECKER), schema=SCHEMA)
            run = HashedNestedRun.new(row, find_row_cube(args.cube), out, spec)
            result = run.execute()
    else:
        overrides = {"total_seconds": getattr(args, "total_seconds", None)}
        with writer_lock(out):
            require((out / "plan.json").is_file(), "no k58-nested plan found")
            saved = read_json(out / "plan.json")
            require(saved.get("schema") == SCHEMA, "not a k58-nested plan")
            if args.cmd != "status":
                for option in ("seconds", "conflicts", "check_seconds", "lookahead", "max_nodes",
                               "depth", "frontier", "workers", "storage_gb"):
                    value = getattr(args, option, None)
                    if value is not None:
                        require(value > 0, f"{option} must be positive")
                        if option in ("max_nodes", "depth", "frontier"):
                            require(value >= saved.get(option, value),
                                    f"cannot reduce existing {option}")
                        elif option != "workers":
                            require(value == saved.get(option),
                                    f"changing {option} requires a new run directory")
            if getattr(args, "method", None) is not None:
                require(args.method == saved.get("method"), "composition method is pinned")
            if args.outer_seconds is not None:
                require(args.outer_seconds > 0, "outer-seconds must be positive")
            run = HashedNestedRun.resume(out, overrides)
            if args.cmd == "status":
                result = {"status": "OPEN" if run.frontier() else
                          run.rerun_verification()["status"],
                          "counts": run.receipt_inventory(), "pending": run.frontier(),
                          "query_sha256": file_hash(run.base), "origin": saved["origin"]}
            else:
                for option in ("max_nodes", "depth", "frontier", "workers"):
                    value = getattr(args, option, None)
                    if value is not None:
                        run.spec[option] = value
                result = run.rerun_verification() if args.cmd == "verify" else run.execute()
                result.update(origin=saved["origin"], query_sha256=file_hash(run.base),
                              **run.run_metadata())
                if result["status"] == "OPEN":
                    result["pending"] = run.frontier()
    if args.cmd in ("run", "resume", "verify"):
        atomic_json(out / "report.json", result)
    print(json.dumps(result, indent=2, sort_keys=True))
    return result


if __name__ == "__main__":
    outcome = main()
    if isinstance(outcome, int):
        raise SystemExit(outcome)
