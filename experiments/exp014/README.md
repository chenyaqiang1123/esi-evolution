# EXP-014 offline implementation — candidate

Source protocol: research/v0.3/EXP-014-pilot-protocol.md (merged PR #21). Code MIT; protocol CC BY 4.0. No original data redistributed or acquired by this PR. The CI runs only deterministic synthetic fixtures; it never runs the empirical CLI.

UCI 224 documents 8 ordered features per sensor: two steady-state, three rising and three falling transient features. The protocol's rising32 is the first two rising features per sensor; the code explicitly uses zero-based offsets 2 and 3. Reference: https://archive.ics.uci.edu/dataset/224/gas+sensor+array+drift+dataset and DOI https://doi.org/10.24432/C5RP6W. No test labels or empirical outcomes have been inspected by this implementation.

Python 3.12.10 and exact package version pins are proposed. These are not wheel hashes or a fully immutable OS lock. Test with:
    python -m pip install -r experiments/exp014/requirements.txt
    python -m unittest discover -s experiments/exp014 -p 'test_*.py' -v

Before any real run, independent reviewer must approve the code and data manifest, confirm corrected batch10, acquisition/license provenance, file layout and hashes, and freeze revisions. Strict parser expects 128 explicitly indexed values in order; if actual file format differs, stop and document an amendment before evaluating outcomes. The manifest must include nonempty reviewer, review_reference, protocol_commit, code_commit, source (dataset DOI URL above), acquired_on, batch10_revision_reference, rights_review_reference, sha256 mapping exactly batch1.dat through batch10.dat to SHA-256 digests. These are declarations, not cryptographic proof of independent review. Use a local reviewed archive only. The code checks versions and hashes; reviewer must separately confirm that the declared code commit is the checked-out code and the review is authentic. No network needed at evaluation.

After approval, run the offline CLI with the reviewed local directory, manifest and a new output path:
    python experiments/exp014/pilot.py --data /path/to/Dataset --review-manifest /path/to/review.json --output /path/to/new-results.json

The output records all pairs, group scores, class coverage, confusions, index hashes, fit/predict time, five batch summaries, descriptive leave-one-batch-out analysis and conservative failed-pair sensitivity bounds. No independent confidence interval, actual energy, physical structure intervention or causal drift attribution. All feature variants use the same samples per target/seed. Data row counts are matched only in the primary three conditions; runtime/memory/energy are not guaranteed matched. Centralized same-access is an equivalence check. There is no claim of independently replicated evidence; the output is not automatically an ACB v0.2 validated record. Future measured evidence requires additional review. Raw labels, features and model objects are not exported. Actual archive unavailable at authoring; synthetic tests and CI do not establish real-data compatibility or statistical conclusions.
