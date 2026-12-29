# Axiom

Check proposed arithmetic rewrites with Z3 and pass accepted expressions to the Rattle exprc compiler.

> Don't just generate code. Prove it.

## Try a rewrite

Use a Python virtual environment and run these from the checkout.

    pip install -r requirements.txt
    python -m unittest
    python axiom.py "x x add" "x 2 mul"
    python axiom.py "x 1 sub" "x 1 add"

The second rewrite deliberately fails. Inspect the JSON counterexample and timings. The solver asks whether any 64-bit x makes the two results differ. Arithmetic wraps mod 2⁶⁴. Write expressions in postfix using signed decimal constants, x, add, mul, sub and neg. A timeout blocks compilation.

## Rattle integration • experimental

Build [Anthropic's exprc](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/exprc) with Bazel on x86-64 Linux. From the upstream rattle/ directory run bazel build //examples/exprc/cli and point EXPRC at the absolute path of bazel-bin/examples/exprc/cli/cli.

    python axiom.py "x x add" "x 2 mul" --x 7 --exprc "$EXPRC" --out twice.elf

The Python front end substitutes one concrete input after checking the rewrite for every input. It never executes the output. The external Rattle compiler, Python translation and parser are outside the Z3 equivalence check. Local tests cover the front end only. No claim of end-to-end verified compilation.

## Community

[Join the Discord](https://discord.gg/yzRuSd8bgT) for setup help, troubleshooting and ideas. Mention **Axiom** in **#app-support**. Use GitHub Issues for reproducible bugs and report security concerns privately.
