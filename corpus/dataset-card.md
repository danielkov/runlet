---
license: mit
language: [en]
tags: [code, runlet, code-generation, synthetic]
size_categories: [n<1K]
configs:
- config_name: instruction
  default: true
  data_files:
  - split: train
    path: instruction.jsonl
- config_name: source
  data_files:
  - split: train
    path: source.jsonl
---

# Runlet golden corpus

@TASKS@ English programming tasks with working [Runlet](https://github.com/danielkov/runlet)
@VERSION@ solutions and @FIXTURES@ executable test cases. The examples are original,
AI-assisted exercises, including Python and Lua translations, compiler repairs and
workflows using deterministic in-memory tools. No production transcripts are included.

Both configurations have `id`, `category`, `language` and `version` columns.
`instruction` includes `prompt`, `solution` and `fixtures_json`. Decode the last with
`json.loads` to get a list of input/expected pairs. `source` contains just the same
solutions in `text` plus metadata. Choose one representation to avoid double counting.

These examples are intended for instruction tuning, continued pretraining and
executable documentation. They are public training data, not a held-out benchmark.
Passing the supplied cases does not prove correctness on arbitrary inputs.

For the source, mock tool implementations and cookbook, see the
[Runlet corpus](https://github.com/danielkov/runlet/tree/main/corpus). Run
`cargo test --locked --test golden_corpus` from the repository root to check all
solutions without syntax repair. `input.mock` is reserved for workflow fixtures;
the runtime removes it before binding `input`.
