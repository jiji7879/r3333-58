#!/usr/bin/env python3
"""Run the separate nested-C&C prototype on a supplied DIMACS formula.

This does not use the K58 wall-row recipe, its marked literals, or its physical
variable limit. The input is frozen by hash; the default root has no extra cube.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from native_leaf import BINARY
from nested_cc import NestedRun, atomic_json, find_row_cube


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("run", "resume", "verify"):
        q = sub.add_parser(name)
        q.add_argument("--out", type=Path, required=True, help="one writer only in this run directory")
        if name == "run":
            q.add_argument("source", type=Path, help="ordinary DIMACS, optionally .gz")
            q.add_argument("--cube", default="", help="optional explicit assumptions, comma-separated")
        q.add_argument("--seconds", type=int, default=None)
        q.add_argument("--total-seconds", type=int, default=None)
        q.add_argument("--conflicts", type=int, default=None)
        q.add_argument("--check-seconds", type=int, default=None)
        q.add_argument("--lookahead", type=int, default=None)
        q.add_argument("--max-nodes", type=int, default=None)
        q.add_argument("--method", choices=("isolated", "compact"), default=None)
        q.add_argument("--native-policy", choices=("default", "search-only"), default=None)
        q.add_argument("--again", action="store_true")
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    if args.cmd == "run":
        values = dict(seconds=60, total_seconds=240, conflicts=100000,
                      check_seconds=120, lookahead=12, max_nodes=32,
                      method="isolated", native_policy="default")
        for key in values:
            if getattr(args, key) is not None:
                values[key] = getattr(args, key)
        require_seconds(args, values)
        root = Path(__file__).resolve().parent
        spec = dict(values, checker=str(root / "tools" / "drat-trim"), again=args.again)
        run = NestedRun.new_external(args.source, args.out, spec,
                                     find_row_cube(args.cube))
    else:
        run = NestedRun.resume(args.out, {"total_seconds": args.total_seconds})
        for key in ("seconds", "conflicts", "check_seconds", "lookahead"):
            value = getattr(args, key)
            if value is not None:
                require_seconds(args, {key: value})
                run.spec[key] = value
        if args.max_nodes is not None:
            old = run.spec.get("max_nodes")
            if old is not None and args.max_nodes < old:
                raise ValueError("cannot reduce the existing node cap")
            require_seconds(args, {"max_nodes": args.max_nodes})
            run.spec["max_nodes"] = args.max_nodes
        for key in ("method", "native_policy"):
            value = getattr(args, key)
            if value is not None:
                default = "isolated" if key == "method" else "default"
                if value != run.spec.get(key, default):
                    raise ValueError(f"{key} is bound to the plan; use a fresh run directory")
        if args.again:
            run.spec["again"] = True
    if args.cmd == "verify":
        result = run.rerun_verification()
    else:
        result = run.execute()
        atomic_json(run.out / "report.json", result)
    print(json.dumps(result, indent=2, sort_keys=True))
    return result


def require_seconds(args, values):
    if args.cmd == "run":
        if not (values["seconds"] > 0 and values["total_seconds"] >= values["seconds"] > 0):
            raise ValueError("invalid per-leaf or cumulative time budget")
        if not (values["conflicts"] > 0 and values["check_seconds"] > 0):
            raise ValueError("conflict and checker caps must be positive")
        if not (values["lookahead"] > 0 and values["max_nodes"] > 0):
            raise ValueError("lookahead and max_nodes must be positive")
    for key, value in values.items():
        if type(value) is int and value <= 0:
            raise ValueError(f"{key} must be positive")


if __name__ == "__main__":
    main()
