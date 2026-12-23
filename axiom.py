"""Check a proposed rewrite before sending a concrete expression to exprc."""
import argparse
import json
import operator
import re
import subprocess
import time
from pathlib import Path

import z3

OPS = {"add": operator.add, "mul": operator.mul, "sub": operator.sub}
X = z3.BitVec("x", 64)


def parse(source):
    words = source.split()
    if len(words) > 128:
        raise ValueError("128 token limit")
    stack = []
    for word in words:
        if word == "x":
            stack.append(X)
        elif word == "neg" and stack:
            stack.append(-stack.pop())
        elif word in OPS and len(stack) >= 2:
            right = stack.pop()
            stack.append(OPS[word](stack.pop(), right))
        elif re.fullmatch("-?[0-9]{1,19}", word) and -(2**63) <= int(word) < 2**63:
            stack.append(z3.BitVecVal(int(word), 64))
        else:
            raise ValueError(f"invalid token or stack underflow: {word}")
    if len(stack) != 1:
        raise ValueError("expected one result")
    return stack[0]


def check(spec, candidate):
    original, proposed = parse(spec), parse(candidate)
    solver = z3.Solver()
    solver.set(timeout=5000)
    solver.add(original != proposed)
    result = solver.check()
    if result == z3.unsat:
        return {"status": "equivalent"}
    if result == z3.unknown:
        return {"status": "inconclusive", "reason": solver.reason_unknown()}
    model = solver.model()
    values = [model.eval(v, model_completion=True).as_signed_long()
              for v in (X, original, proposed)]
    return dict(status="counterexample", x=values[0], expected=values[1], actual=values[2])


def concrete(candidate, x):
    if not -(2**63) <= x < 2**63:
        raise ValueError("expected signed i64")
    parse(candidate)
    return " ".join(str(x) if t == "x" else str(int(t)) if t.lstrip("-").isdigit()
                    else t for t in candidate.split()) + "\n"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("spec")
    cli.add_argument("candidate")
    cli.add_argument("--x", type=int, default=0)
    cli.add_argument("--exprc", type=Path)
    cli.add_argument("--out", type=Path)
    args = cli.parse_args()
    start = time.perf_counter()
    try:
        report = check(args.spec, args.candidate)
        report["ms"] = round((time.perf_counter() - start) * 1000, 2)
        print(json.dumps(report))
        if report["status"] != "equivalent":
            return 1
        if args.exprc or args.out:
            if not (args.exprc and args.out):
                cli.error("supply both --exprc and --out")
            data = concrete(args.candidate, args.x).encode()
            binary = subprocess.run([args.exprc.resolve()], input=data, check=True,
                                    stdout=subprocess.PIPE, timeout=15).stdout
            if not binary.startswith(b"\x7fELF"):
                cli.error("compiler did not return ELF")
            with args.out.open("xb") as out:
                out.write(binary)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        cli.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
