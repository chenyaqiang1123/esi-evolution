# Answer-level calibration: fixed extractive reader

This is the next gate in the existing continuity benchmark, not a new
experiment family or an ESI claim. Retrieval of marked turns is necessary
for many questions but is not itself evidence of answer correctness.

- Same SHA-256-verified LongMemEval-S source and hash-selected 80 development
  IDs as the earlier storage calibration. Use only non-abstention
  single-session-user, single-session-assistant and knowledge-update
  questions. Exclude reasoning types requiring multi-session aggregation or
  temporal arithmetic from this first extractive calibration, and report
  rather than silently skip unsupported references. The 420 reserved cases
  are not evaluated.
- Fix the independently versioned, quantized
  [TinyRoBERTa SQuAD2 ONNX model](https://huggingface.co/onnx-community/tinyroberta-squad2-ONNX)
  (model card CC BY 4.0; revision 7c9f69b7e6228375169a4553bcfa6639152e3a69).
  Verify model SHA-256 and tokenizer Git blob digest; do not distribute weights.
  This is a specialist extractive reader, not a conversational agent or
  generative/multi-hop model. Its abilities are intentionally limited.
- Seven paired arms: empty/reset (extractive reader necessarily abstains),
  full compressed history (unmatched storage ceiling), recency and marginal
  lexical-coverage density at 32/128 KiB, and a separate oracle-marked-turn
  diagnostic (uses hidden evidence labels; not a fair competitor). Same
  fixed TF-IDF ranking for normal arms, 8 KiB serialized delivery ceiling,
  384-token windows with stride 96, at most 10 windows and 32-token answer
  spans, two CPU intra-op threads. The decoder receives only question and
  rendered delivered history, never source labels or reference answers.
- Strict normalized exact match (punctuation, signs, decimals and articles
  preserved) and lexical token F1 are reproducible surface-match proxies,
  **not semantic correctness**, and not the official LongMemEval score.
  Report literal reference span presence, abstention, marked-turn recall,
  actual storage/delivery bytes, windows, token slots and reader wall time
  separately. The latter is reader time, not end-to-end cost, energy or
  matched total inference budget. Archive only per-question derived metrics.
- An oracle with poor lexical match is evidence of an inadequate evaluator
  rather than a ceiling on general agent memory. In particular, if fewer
  than half of oracle-delivered literal-span-positive cases match exactly,
  stop using this reader as the candidate-selection gate. Do not alter
  thresholds or open the reserved split to salvage a result. Even an oracle
  that passes does not establish semantic evaluation validity. The next
  scientific comparison requires a stronger reader with answer semantics,
  dense retrieval, a typed nonexecutable candidate, same storage/delivery
  budgets, and explicit matched total resources.

Reproduce (isolated Python 3.12 environment; see the workflow for pinned
artifact URLs):

```sh
python -m pip install -r experiments/continuity/requirements-qa.txt
python -m unittest discover -s tests -p 'test_lme*.py' -v
python -m experiments.continuity.lme_qa /path/to/lme.json \
  --model /path/to/model_quantized.onnx --tokenizer /path/to/tokenizer.json \
  --output qa.json
```

Status: implementation and local inference smoke test; real-data results
must be verified and archived before making any empirical claim.


## Completed local calibration (2026-12-20)

The complete 277,383,467-byte source matched the pinned digest and actual
quantized model inference completed in Python 3.12.16. There were 31
preselected eligible questions; 29 had string references and two
knowledge-update references were integers (explicitly unscorable under the
predeclared string-only evaluator). All 203 paired result rows passed the
workflow's validation checks locally. No reserved case was evaluated.

| Arm | Exact match | Lexical F1 | Delivered literal span present |
|---|---:|---:|---:|
| Reset | 0.00% | 0.00% | 0.00% |
| Full history | 20.69% | 23.24% | 55.17% |
| Recency 32 KiB | 10.34% | 10.34% | 31.03% |
| Recency 128 KiB | 20.69% | 24.62% | 51.72% |
| Density 32 KiB | 0.00% | 0.00% | 17.24% |
| Density 128 KiB | 10.34% | 12.62% | 48.28% |
| Oracle marked turns (diagnostic) | 27.59% | 30.23% | 55.17% |

Oracle exact match is only 8/29; even restricted to the 16 oracle-delivered
literal-span-positive cases it is 8/16, exactly at the predeclared minimum.
This is a weak calibration, not a validated selection gate. Do not use it
to rank new semantic candidates. Equal exact-match counts for full and
128 KiB recency do not establish equivalence. The next fixed evaluator
must support numeric references, semantic and temporal answers and be
independently calibrated before choosing a typed representation. Both
failures and unsupported references remain in the archive.

[Exact local derived result ZIP (Base64)](../../archive/evidence/continuity-qa-local-2026-12-20.zip.b64)
and [manifest, hashes, denominators and aggregates](../../archive/evidence/continuity-qa-local-2026-12-20.json).
The independent CI run [50642076450](https://github.com/chenyaqiang1123/esi-evolution/actions/runs/50642076450)
was in progress when this local evidence was captured; it is not claimed
as an independent successful replay yet.


### Independent CI replay

All three workflows succeeded on the implementation commit. CI run
50642076450 generated 203 rows; the exact artifact ZIP hash matches the
GitHub artifact digest. Pairing local and CI rows by question ID, policy
and storage budget finds identical metadata and all non-time fields
except one lexical F1 (128 KiB recency, dev ID c6853660: local 0.153846,
CI 0.666667). Exact-match counts are unchanged. The aggregate recency
128 KiB F1 is 24.62% locally versus 26.39% in CI. This difference is
consistent with reader prediction variability across execution
environments, but its mechanism is not established; no bitwise replay
claim is made. Retain both runs instead of overwriting either result.

[Exact CI result ZIP (Base64)](../../archive/evidence/continuity-qa-ci-2026-12-20.zip.b64)
and [CI manifest with recorded field difference](../../archive/evidence/continuity-qa-ci-2026-12-20.json).
