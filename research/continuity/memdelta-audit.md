# MemDelta: cross-reader and judge-confound audit on the same LongMemEval-S corpus

**Evidence status:** secondary audit of already-public model judgments; no new
inference, model qualification, cross-generation transmission test, or ESI law.

We inspected [MemDelta (arXiv:2606.29914)](https://arxiv.org/abs/2606.29914)
and its [published results and harness](https://huggingface.co/datasets/memdelta-bench/memdelta-benchmark/tree/a8f77cf96340fc79af9a7c6ba24bae9dbd964be8).
It is directly relevant prior art, rather than a new ESI benchmark: it
compares full context, retrieval, self-memory and other conventional
methods while varying models and trying to isolate confounds. Its authors
already recompute the common-100 marginal result and disclose/correct
mixed judges in their
[uniform judge analysis](https://huggingface.co/datasets/memdelta-bench/memdelta-benchmark/blob/a8f77cf96340fc79af9a7c6ba24bae9dbd964be8/code/scripts/uniform_judge_analysis.py).
We reproduce their coverage and use additional joint-across-reader success
counts and paired joint transitions as descriptive portability diagnostics.

## Integrity and known limitations

- Four original Parquet tables contain 4,788 distinct (answer model,
  strategy, question ID) records. All 500 IDs, question types and reference
  answers match the pinned canonical cleaned LongMemEval-S file already
  acquired by our baseline CI. Thirty-two integer reference answers are
  compared after lossless decimal string conversion; no fuzzy normalization.
- All 4,788 Haiku rejudge keys and the 1,500 GPT-uniform correction keys
  match the original records exactly, including the original verdict.
  The upstream correction script documents that Sonnet S0/S4/random
  retrieval initially used Haiku, and that the file named GPT-uniform
  carries fresh GPT labels in the misleadingly named `score_haiku`
  field. The audit uses this mapping, not the initial mixed verdicts as
  a single judge. It changes 65 of those 1,500 verdicts. The two uniform
  judges disagree on 270/4,788 records; neither is independent ground truth.
- All three models share exactly 100 questions under both S1 (full
  context) and S4 (verbatim retrieval). These contain only 70
  single-session-user and 30 multi-session questions, including six
  abstentions; not a random, representative sample of the six types.
  The common subset intersects our fixed 80 development questions in
  13 IDs and our 420 reserved questions in 87. Public historical evidence
  is analyzed descriptively, not used to choose or tune a new method on
  the reserved questions. Holdout remains unchanged.
- The released outputs are third-party runs with LLM-as-judge labels.
  They do not contain complete persisted artifacts or writer costs,
  do not verify identical raw memory payloads across model/tokenizer
  families, are not matched at a fixed UTF-8 byte budget and are not
  evidence about a new ESI writer. Do not treat joint success as verified
  semantic equivalence. No published raw answers or source histories
  are redistributed.

## Result: shared 100 questions

Marginal successes after uniform GPT scoring (reproducing upstream
comparison), followed by the joint condition requiring all three
published answer models to be correct for the *same* question.

| Criterion | Full context | Verbatim retrieval |
|---|---:|---:|
| GPT-4o-mini, uniform GPT | 56/100 | 57/100 |
| Claude Sonnet, uniform GPT | 18/100 | 63/100 |
| Gemini 2.5 Flash, uniform GPT | 70/100 | 56/100 |
| **All three, uniform GPT** | **12/100** | **52/100** |
| All three, uniform Haiku | 7/100 | 53/100 |
| All three, both uniform judges correct | 6/100 | 48/100 |

Under uniform GPT, retrieval-only joint success occurs on 43 questions,
full-context-only joint success on 3, both succeed on 9 and neither on
45. The two-judge conjunction gives 44, 2, 4 and 50 respectively. The
direction is unchanged excluding six abstention questions (94
answerable). These are exhaustive paired descriptive counts, not
statistical claims for an independent deployment distribution.
The result shows why an average across models, or the largest model
alone, can hide incompatibility among readers; retrieval actually
reduces Gemini's marginal score while improving joint success.

Reported input tokens over the 100 common questions are 10,404,679 vs
110,480 (GPT), 11,734,280 vs 121,910 (Sonnet), 10,973,223 vs 116,670
(Gemini), full versus retrieval. They are answer-call usage only,
approximately 94–96x lower for retrieval per model, **not** matched
persistence/storage/total cost, physical energy or measured bytes.
Do not pool token counts across tokenizer families as a resource unit.

## Consequence for the single ESI/CST/CIL track

Preserve the existing DC-Bench reader qualification gate and held-out
roster from PR #40: these historical LongMemEval results do not qualify
any model on DC-Bench. Keep exact serialized delivered/persistent bytes,
fixed retrieval embedder, provenance and explicit state-validity boundaries
(CST), and per-reader paired task outcomes (CIL). Full history remains
an unmatched access reference, not a guaranteed accuracy ceiling.
Verbatim retrieval and DC-Ledger remain strong controls; do not replace
them with random retrieval. For the already predeclared equal-byte
typed-state hypothesis, require the per-reader effect separately in
both qualified readers and report, additionally, the fraction of the
same held-out question pairs that both readers solve. A pooled gain
cannot compensate for failed transfer in one reader. This diagnostic
does not replace the primary paired task loss or its uncertainty.
No new candidate selection, learned encoder or claim of novelty is
made using these public outcome records.

## Reproduce

Python 3.12; optional `pyarrow==22.0.0` only to decode the released
Parquet. The existing LongMemEval-S workflow reuses the original pinned
download, validates the lock, recomputes the aggregate and compares it
byte-for-byte to the archive. CI does not query model APIs or rerun judges.

```sh
python -m unittest discover -s tests -p test_memdelta_audit.py -v
python -m experiments.continuity.memdelta_audit /tmp/memdelta /path/to/pinned/lme.json \
  --download --output memdelta.json
cmp memdelta.json archive/evidence/continuity-memdelta-local-2026-12-21.json
```

[Derived aggregate](../../archive/evidence/continuity-memdelta-local-2026-12-21.json)
and [fixed input lock](../../experiments/continuity/memdelta_inputs.json).
