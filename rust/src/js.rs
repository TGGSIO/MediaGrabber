//! Lecture commode des données JSON : une valeur absente ou d'un autre type vaut « vide ».

pub use serde_json::{json, Map, Value};

pub fn s<'a>(v: &'a Value, k: &str) -> &'a str { v.get(k).and_then(Value::as_str).unwrap_or("") }
pub fn n(v: &Value, k: &str) -> f64 { v.get(k).and_then(Value::as_f64).unwrap_or(0.0) }
pub fn b(v: &Value, k: &str) -> bool { v.get(k).and_then(Value::as_bool).unwrap_or(false) }
pub fn list<'a>(v: &'a Value, k: &str) -> &'a [Value] { v.get(k).and_then(Value::as_array).map(Vec::as_slice).unwrap_or(&[]) }
pub fn first<'a>(v: &'a Value, keys: &[&str]) -> &'a str { keys.iter().map(|k| s(v, k)).find(|x| !x.is_empty()).unwrap_or("") }

/// « Titre : {n} » avec n = 3 → « Titre : 3 ».
pub fn fill(text: &str, values: &[(&str, &str)]) -> String {
    values.iter().fold(text.to_string(), |t, (k, v)| t.replace(&format!("{{{k}}}"), v))
}
