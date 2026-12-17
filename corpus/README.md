# Runlet cookbook and golden corpus

Browse [the recipes](tasks) or download [the complete JSONL](golden-v1.jsonl).
The examples are public training material, not a held-out benchmark.

## Run a recipe

From the repository root, with Rust and Python 3.11 or newer:

```sh
python3 corpus/cookbook.py --serve
```

Open <http://127.0.0.1:8000/#open-invoices> and select **Run fixtures** to compile
that solution and check its results. The local server runs only the recipes in
the corpus. Omit `--serve` for a standalone `target/cookbook/index.html`.
The equivalent command for a single recipe is:

```sh
RUNLET_CASE=open-invoices cargo test --locked --test golden_corpus
```

## Add a recipe

Use a unique kebab-case ID in `corpus/tasks/<category>/<id>/`. Include:

- `task.md`: a self-contained prompt describing the inputs and expected behaviour.
- `solution.rnlt`: the program, without Markdown fences.
- `fixtures.json`: a list of `{ "input": ..., "expected": ... }` pairs. Include
  a typical case and at least one edge case.

The test host binds `input` as `Any` and enables the prelude. For workflow tasks,
`input.mock` configures the in-memory [mock tools](mock.rs). It's removed before
execution. Each fixture gets a fresh store. See [open invoices](tasks/pagination/open-invoices)
for page-based APIs and [the recovery recipes](tasks/recovery) for transient failures.
For compiler repairs, include the original diagnostic in backticks followed by the
broken program in a `runlet` fence. Tests check the first diagnostic as well as the fix.

```sh
python3 corpus/build.py
cargo test --locked --test golden_corpus
```

Commit the recipe and regenerated `golden-v1.jsonl` together. CI checks that the
JSONL matches the source folders and runs each solution without automatic repair.
The `v1` refers to the record format. Pin a Git revision for a particular snapshot.

## Export for Hugging Face

`python3 corpus/build.py --check` prepares `target/huggingface/` with the dataset
card, MIT license and two train configurations. `instruction` includes fixtures as
JSON strings so that heterogeneous inputs don't conflict in Arrow. `source` contains
the same solutions as plain program text. Both include the Runlet crate version.
After verification, a maintainer can publish the export to an existing dataset:

```sh
hf upload <owner>/runlet target/huggingface . --repo-type dataset
```
