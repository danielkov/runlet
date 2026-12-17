#[path = "../corpus/mock.rs"]
mod mock;

use runlet::CanonicalValue;
use serde::Deserialize;
use serde_json::Value;
use std::collections::HashSet;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Task {
    id: String,
    category: String,
    prompt: String,
    solution: String,
    fixtures: Vec<Fixture>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Fixture {
    input: Value,
    expected: Value,
}

#[test]
fn golden_solutions_compile_without_repair_and_match_all_fixtures() {
    let corpus = include_str!("../corpus/golden-v1.jsonl");
    let selected = std::env::var("RUNLET_CASE").ok();
    let mut tested = 0;
    let mut ids = HashSet::new();
    for (line, record) in corpus.lines().enumerate() {
        let task: Task = serde_json::from_str(record)
            .unwrap_or_else(|err| panic!("golden corpus line {}: {err}", line + 1));
        let id = task.id;
        assert!(!id.is_empty() && ids.insert(id.clone()), "invalid id: {id}");
        if selected.as_ref().is_some_and(|name| *name != id) {
            continue;
        }
        tested += 1;
        assert!(!task.prompt.trim().is_empty(), "{id}: missing prompt");
        assert!(task.fixtures.len() >= 2, "{id}: include an edge case");
        for (index, fixture) in task.fixtures.into_iter().enumerate() {
            let input = CanonicalValue::from_json(fixture.input).unwrap();
            let runtime = mock::runtime(input);
            if task.category == "diagnostics" && index == 0 {
                let code = task.prompt.split('`').nth(1).expect("diagnostic code");
                let (_, snippet) = task
                    .prompt
                    .split_once("```runlet\n")
                    .expect("broken example");
                let (broken, _) = snippet.split_once("```").expect("end of example");
                let diagnostics = runtime.compile(broken).err().expect("example must fail");
                assert_eq!(diagnostics[0].code, code, "{id}: stale compiler diagnostic");
            }
            let compiled = runtime
                .compile(&task.solution)
                .unwrap_or_else(|err| panic!("{id}: {err:#?}"));
            let execution = runtime
                .run(&compiled)
                .unwrap_or_else(|err| panic!("{id} fixture {index}: {err}"));
            assert_eq!(
                execution.value.to_json().unwrap(),
                fixture.expected,
                "{id} fixture {index}"
            );
        }
    }
    assert!(tested > 0, "no golden tasks matched {selected:?}");
}
