//! Chaque règle doit répondre exactement comme la version Python : essais/reference.json contient ses réponses.

use crate::{deezer, history, i18n, info, js::*, utils};

fn reference() -> Value { serde_json::from_str(include_str!("../essais/reference.json")).unwrap() }
/// 5 et 5.0 sont le même nombre.
fn same(a: &Value, b: &Value) -> bool {
    match (a, b) {
        (Value::Number(x), Value::Number(y)) => (x.as_f64().unwrap() - y.as_f64().unwrap()).abs() < 1e-6,
        (Value::Array(x), Value::Array(y)) => x.len() == y.len() && x.iter().zip(y).all(|(a, b)| same(a, b)),
        (Value::Object(x), Value::Object(y)) => x.len() == y.len() && x.iter().all(|(k, v)| y.get(k).is_some_and(|w| same(v, w))),
        _ => a == b,
    }
}
#[track_caller]
fn check(what: &str, rows: &[Value], f: impl Fn(&Value) -> Vec<Value>, inputs: usize) {
    let bad: Vec<String> = rows.iter().filter_map(|r| { let got = Value::Array(f(r)); let want = Value::Array(r.as_array().unwrap()[inputs..].to_vec());
        (!same(&got, &want)).then(|| format!("{what} {} :\n  Python {want}\n  Rust   {got}", Value::Array(r.as_array().unwrap()[..inputs].to_vec()))) }).collect();
    assert!(!rows.is_empty() && bad.is_empty(), "{} écart(s) sur {}\n{}", bad.len(), rows.len(), bad.join("\n"));
}
fn t(v: &Value) -> &str { v.as_str().unwrap_or("") }

#[test] fn liens() {
    let r = reference();
    check("cache_key", list(&r, "cache_key"), |x| vec![json!(utils::cache_key(t(&x[0])))], 1);
    check("domaine", list(&r, "domain"), |x| vec![json!(utils::domain(t(&x[0])))], 1);
    check("site connu", list(&r, "media"), |x| vec![json!(utils::is_media_url(t(&x[0])))], 1);
    check("playlist", list(&r, "is_playlist"), |x| vec![json!(utils::is_playlist(t(&x[0])))], 1);
    check("lien propre", list(&r, "clean_url"), |x| vec![json!(utils::clean_url(t(&x[0])))], 1);
}
#[test] fn noms() {
    let r = reference();
    check("nom sûr", list(&r, "safe"), |x| vec![json!(utils::safe_name(t(&x[0]), 80)), json!(utils::safe_name(t(&x[0]), 150))], 1);
    check("titre", list(&r, "title"), |x| vec![json!(utils::title_name(t(&x[0])) + ".mp4")], 1);
    check("morceau", list(&r, "stem"), |x| vec![json!(utils::stem(t(&x[0])))], 1);
    check("numéros", list(&r, "ranges"), |x| vec![json!(utils::ranges(&x[0].as_array().unwrap().iter().map(|v| v.as_i64().unwrap()).collect::<Vec<_>>()))], 1);
}
#[test] fn temps_et_tailles() {
    let r = reference();
    check("temps lu", list(&r, "parse_time"), |x| vec![match info::parse_time(t(&x[0])) { Ok(v) => json!(v), Err(_) => json!("ValueError") }], 1);
    check("temps écrit", list(&r, "fmt_time"), |x| { let v = x[0].as_f64().unwrap(); vec![json!(info::fmt_time(v, ":")), json!(info::fmt_time(v, "."))] }, 1);
    check("taille", list(&r, "fmt_size"), |x| { let v = x[0].as_f64().unwrap(); vec![json!(info::fmt_size(v, "FR")), json!(info::fmt_size(v, "EN"))] }, 1);
}
#[test] fn formats() {
    let r = reference();
    check("libellé", list(&r, "label"), |x| vec![json!(i18n::format_key(t(&x[0]))), json!(i18n::format_display(t(&x[0]), "FR")), json!(i18n::format_display(t(&x[0]), "DE"))], 1);
    check("estimation", list(&r, "estimate"), |x| { let (a, b, c) = info::estimate(&r["qs"][x[0].as_u64().unwrap() as usize], t(&x[1]), x[2] == true); vec![json!([a, b, c])] }, 3);
    let opts = |a: Vec<String>| if a.is_empty() { json!({}) } else { json!({"ffmpeg_o": a}) };
    check("demande", list(&r, "format_for"), |x| { let (f, e) = (i18n::format(t(&x[0])).unwrap(), x[1] == true); let (c, d) = (info::clip_stream(f, None, e), info::clip_stream(f, Some("fr"), e));
        vec![json!(info::format_for(f, e)), json!(info::in_language(f, "fr", e)), json!(c.0), opts(c.1), json!(d.0), opts(d.1)] }, 2);
}
#[test] fn videos() {
    let r = reference(); let dir = concat!(env!("CARGO_MANIFEST_DIR"), "/essais/infos/");
    assert!(list(&r, "infos").len() >= 3);
    for x in list(&r, "infos") {
        let v: Value = serde_json::from_str(&std::fs::read_to_string(format!("{dir}{}", s(x, "file"))).unwrap()).unwrap(); let file = s(x, "file");
        check(&format!("{file} choix"), list(x, "picked"), |p| { let g = info::pick(&v, t(&p[0])); vec![if g.is_empty() { Value::Null } else { json!(g.iter().map(|f| f["format_id"].clone()).collect::<Vec<_>>()) }] }, 1);
        for (what, got, want) in [("qualité", info::quality(&v), &x["quality"]), ("images", info::film(&v), &x["film"]), ("chapitres", json!(info::chapters(&v)), &x["chapters"]),
            ("langues", json!(info::langs(&v)), &x["langs"]), ("partout", json!(info::reads_everywhere(&[&v])), &x["everywhere"])] { assert!(same(&got, want), "{file} {what}\n  Python {want}\n  Rust   {got}"); }
        check(&format!("{file} sous-titres"), list(x, "subs"), |p| vec![info::subtitles(&v, t(&p[0]), p[1] == true).map_or(Value::Null, |u| json!({u.code: u.format}))], 2);
        check(&format!("{file} place"), list(x, "space"), |p| { let c = p[1].as_array().map(|c| (c[0].as_f64().unwrap(), c[1].as_f64()));
            vec![json!(info::space_needed(&[&v], n(&v, "duration"), i18n::format(t(&p[0])).unwrap(), c))] }, 2);
    }
}
#[test] fn deezer_et_historique() {
    let r = reference();
    check("nom comparé", list(&r, "plain"), |x| vec![json!(deezer::plain(t(&x[0])))], 1);
    check("même titre", list(&r, "same"), |x| vec![json!(deezer::same_title(t(&x[0]), t(&x[1])))], 2);
    check("date", list(&r, "date"), |x| vec![json!(history::parse_date(t(&x[0])).map(|d| d.format("%Y-%m-%dT%H:%M:%S").to_string()))], 1);
    check("genre", list(&r, "kind"), |x| vec![json!(history::kind(&x[0])), json!(history::source(&x[0]))], 1);
}
#[test] fn langues_completes() {
    let fr = i18n::strings("FR").as_object().unwrap();
    for (l, _) in i18n::LANGUAGES { let o = i18n::strings(l).as_object().unwrap(); assert!(fr.keys().all(|k| o.contains_key(k)), "{l} incomplète"); }
}
