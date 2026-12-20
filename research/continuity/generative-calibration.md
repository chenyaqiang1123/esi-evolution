# Generative reader calibration

PR #34 established that the fixed extractive reader was a weak evaluation
instrument: local strict exact match was 8/29 with oracle-marked turns and
8/16 with an oracle-delivered literal answer span. This follow-up evaluates
a different, instruction-tuned encoder-decoder family, not a new knowledge
transmission candidate.

## Fixed calibration protocol

- Same digest-verified LongMemEval-S and same hash-selected 80 development IDs.
  Same 31 eligible questions; now score JSON integers by their canonical
  signed decimal string as well as nonempty string references. Do not change
  prior results or inspect/evaluate the 420 reserved questions. Report
  the common 29 string-reference cohort separately.
- Reader: [Xenova/flan-t5-base](https://huggingface.co/Xenova/flan-t5-base),
  quantized ONNX encoder/decoder, revision
  `c6a1b98a4a35e1063d88edaceef4dc52cf3b2784`, derived from
  [google/flan-t5-base](https://huggingface.co/google/flan-t5-base).
  Pinned SHA-256 of both weights and tokenizer Git-blob digest checked by
  the reader. No model files redistributed.
- Three arms: reset (no memory but actual generative inference), full
  compressed history, and oracle-marked-turn diagnostic. Full history uses
  the existing TF-IDF retrieval and 8 KiB wire delivery cap; oracle uses
  the same cap but evaluator-only marked turns. Prompt is fixed; input
  ceiling 2048 tokens, removing lowest-ranked tail whole turns if needed;
  question never truncated. Oracle is not a fair competitor. Greedy
  generation, at most 48 new tokens, including EOS if emitted; no cache
  or generation state shared across questions. Record delivered bytes,
  tokens, decoder-prefix slots, cap flags, evidence recall and reader time.
- No source evidence labels or reference answers in the reader prompt;
  no prediction or conversation text in derived result files. Exact
  match and lexical F1 remain surface-form proxies, not a semantic
  evaluation or the official benchmark score. Integer support avoids
  silently ignoring the two previously unsupported items. Reset may
  produce guesses or a prior-knowledge answer, not a forced zero.
- Predeclare a calibration minimum: oracle strict exact match at least
  50% of all 31 items and at least 75% on nonempty oracle-delivered
  literal-span-positive items. The latter must have at least one item.
  Negative results are valid; CI must not fail just because the
  scientific gate fails. Do not select a new memory representation on
  these scores, even if the gate passes, without validating answer
  equivalence and resource-matched comparisons. This small development
  sample and fixed prompt do not establish general model superiority.

The three-arm design isolates decoding failure before spending compute
on representation comparisons. Model architecture, tokenizer, prompt
and input ceiling differ from the extractive reader; this is not a
compute-matched architecture comparison. Reader time is not total energy.

Run with the pinned model files and the existing isolated QA requirements:

```sh
python -m experiments.continuity.lme_generative /path/to/lme.json \
  --encoder /path/to/encoder.onnx --decoder /path/to/decoder.onnx \
  --tokenizer /path/to/tokenizer.json --output generative.json
```
