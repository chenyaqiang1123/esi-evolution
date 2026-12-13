# Reference reproduction protocol

Run from repository root with Node.js 22.16.0 and Python 3.13.5:

    python -m unittest discover -s tests -v
    python scripts/reproduce.py

The script replays all nine listed finite reference experiments, requires existing JSON snapshots, checks object keys and array order, exact integer/boolean/string values and finite floating-point numbers (relative tolerance 1e-9, absolute tolerance 1e-12). Failures are not silently overwritten. The first exact enumeration snapshot was generated from the existing script at main commit 1b7374f in a JS runtime. Other snapshots are historical results, not regenerated here.

A GitHub Actions job is proposed with explicit runtime versions and read-only repository permission. A passing job establishes reproducibility of these reference calculations in that environment, not independence of the underlying mathematical models, empirical validation or originality. Runner images and action tags are not immutable content hashes; document exact job environment for publication-grade replication. No measured AI or physical experiments are included.
