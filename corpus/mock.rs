//! In-memory tools for workflow exercises. The host consumes `input.mock`;
//! programs see only the remaining task inputs. Each fixture gets a fresh store.
use runlet::{
    CallSchema, CanonicalValue as V, ExecutionPolicy, Runtime, Schema, ToolDescriptor, ToolError,
    ToolRegistry,
};
use serde::Deserialize;
use serde_json::Value;
use std::collections::BTreeMap;
use std::sync::{Arc, Mutex};

#[derive(Default, Deserialize)]
#[serde(default, deny_unknown_fields)]
struct Mock {
    pages: Vec<Vec<Value>>,
    cursors: BTreeMap<String, Value>,
    records: BTreeMap<String, Value>,
    failures: BTreeMap<String, u32>,
    store: BTreeMap<String, Value>,
}

fn key(args: &[V]) -> &str {
    let V::String(id) = &args[0] else {
        unreachable!("validated string argument")
    };
    id
}

pub fn runtime(mut input: V) -> Runtime {
    let mock: Mock = match &mut input {
        V::Object(fields) if fields.contains_key("mock") => {
            let config = fields.remove("mock").unwrap().to_json().unwrap();
            serde_json::from_value(config).expect("invalid mock fixture")
        }
        _ => Mock::default(),
    };
    let store = Arc::new(Mutex::new(BTreeMap::from_iter(
        mock.store
            .into_iter()
            .map(|(k, v)| (k, V::from_json(v).unwrap())),
    )));
    let writes = Arc::clone(&store);
    let mut tools = ToolRegistry::new();
    use ExecutionPolicy::{Pure, Unsafe};
    for (name, parameters, execution) in [
        ("api.page", vec![Schema::INTEGER], Pure),
        ("api.scan", vec![Schema::string()], Pure),
        ("api.get", vec![Schema::string()], Pure),
        ("store.put", vec![Schema::string(), Schema::Any], Unsafe),
        ("store.snapshot", vec![], Unsafe),
    ] {
        tools
            .register(ToolDescriptor {
                name: name.into(),
                summary: String::new(),
                input: CallSchema::positional(parameters),
                output: Schema::Any,
                execution,
                schema_version: "1".into(),
            })
            .unwrap();
    }
    Runtime::builder()
        .registry(tools)
        .with_prelude()
        .input("input", Schema::Any, input)
        .tool("api.page", move |args, _| {
            let V::Integer(page) = args[0] else {
                unreachable!()
            };
            let items = page
                .checked_sub(1)
                .and_then(|n| usize::try_from(n).ok())
                .and_then(|index| mock.pages.get(index))
                .ok_or_else(|| ToolError::new("BAD_PAGE", page.to_string()))?;
            Ok(V::Object(
                [
                    (
                        "items".into(),
                        V::from_json(Value::Array(items.clone())).unwrap(),
                    ),
                    ("total_pages".into(), V::Integer(mock.pages.len() as i64)),
                ]
                .into(),
            ))
        })
        .tool("api.scan", move |args, _| {
            let cursor = key(args);
            mock.cursors
                .get(cursor)
                .cloned()
                .map(|v| V::from_json(v).unwrap())
                .ok_or_else(|| ToolError::new("BAD_CURSOR", cursor))
        })
        .tool("api.get", move |args, context| {
            let id = key(args);
            // Count attempts per retry boundary, never across concurrent readers.
            if context.attempt < mock.failures.get(id).copied().unwrap_or(0) {
                return Err(ToolError::new("BUSY", id).retryable(true));
            }
            mock.records
                .get(id)
                .cloned()
                .map(|v| V::from_json(v).unwrap())
                .ok_or_else(|| ToolError::new("NOT_FOUND", id))
        })
        .tool("store.put", move |args, _| {
            let previous = writes
                .lock()
                .unwrap()
                .insert(key(args).into(), args[1].clone());
            Ok(previous.unwrap_or(V::Null))
        })
        .tool("store.snapshot", move |_, _| {
            Ok(V::Object(store.lock().unwrap().clone()))
        })
        .build()
        .expect("valid corpus tool registry")
}
