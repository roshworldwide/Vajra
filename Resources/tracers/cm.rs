
#[allow(dead_code, unused, non_snake_case, clippy::all)]
#[doc(hidden)]
pub mod cm_ {
    use std::{cell::RefCell, collections::HashMap, fmt::{self, Debug, Write as W}, fs::File, io::Write, os::fd::FromRawFd};
    pub struct St { file: File, depth: i32, frames: u32, count: u32, cap: u32, last: u32, stack: Vec<(u32, &'static str)>, pending: String, ids: HashMap<usize, u32> }
    thread_local! { static S: RefCell<Option<St>> = const { RefCell::new(None) }; }
    extern "C" { fn dup2(a: i32, b: i32) -> i32; fn lseek(f: i32, o: i64, w: i32) -> i64; fn pthread_main_np() -> i32; }
    struct Lim(String);
    impl W for Lim { fn write_str(&mut self, s: &str) -> fmt::Result { if self.0.len() > 1300 { return Err(fmt::Error); } self.0.push_str(s); Ok(()) } }
    pub struct V<'a, T: ?Sized>(pub &'a T);
    pub trait Shown { fn cm_text(&self) -> String; }
    impl<T: Debug + ?Sized> Shown for V<'_, T> { fn cm_text(&self) -> String { let mut l = Lim(String::new()); if write!(l, "{:?}", self.0).is_err() { l.0.push('…'); } l.0 } }
    pub trait Hidden { fn cm_text(&self) -> String; }
    impl<T: ?Sized> Hidden for &V<'_, T> { fn cm_text(&self) -> String { "…".into() } }
    pub fn at<T: ?Sized>(x: &T) -> usize { x as *const T as *const u8 as usize }
    pub fn kind<T: ?Sized>(_: &T) -> String { let n = std::any::type_name::<T>(); let mut o = String::new(); let mut w = String::new(); for c in n.chars() { if c.is_alphanumeric() || c == '_' { w.push(c) } else if c == ':' { w.clear() } else { o.push_str(&w); w.clear(); o.push(c) } } o.push_str(&w); if o.len() > 40 { o.split('<').next().unwrap_or("").into() } else { o } }
    fn json(s: &str) -> String { let mut o = String::from("\""); for c in s.chars() { match c { '"' => o.push_str("\\\""), '\\' => o.push_str("\\\\"), '\n' => o.push_str("\\n"), c if (c as u32) < 32 => o.push(' '), c => o.push(c) } } o.push('"'); o }
    fn with<R>(f: impl FnOnce(&mut St) -> R) -> Option<R> {
        if unsafe { pthread_main_np() } == 0 { return None; }
        S.try_with(|s| { let mut s = s.try_borrow_mut().ok()?; let st = s.get_or_insert_with(|| { if let Ok(p) = std::env::var("CM_OUT") { if let Ok(f) = std::fs::OpenOptions::new().create(true).append(true).open(p) { use std::os::fd::AsRawFd; unsafe { dup2(f.as_raw_fd(), 1); } } }
            St { file: unsafe { File::from_raw_fd(4) }, depth: -1, frames: 0, count: 0, cap: std::env::var("CM_CAP").ok().and_then(|c| c.parse().ok()).unwrap_or(3000), last: 0, stack: vec![], pending: String::new(), ids: HashMap::new() } }); Some(f(st)) }).ok().flatten()
    }
    fn send(s: &mut St, e: &str, p: u32, line: u32, v: &str, extra: &str) {
        let Some(&(fr, name)) = s.stack.last() else { return }; let _ = std::io::stdout().flush(); s.last = line;
        let _ = s.file.write_all(format!("{{\"e\":\"{e}\",\"p\":{p},\"l\":{line},\"d\":{},\"f\":\"{name}\",\"fr\":{fr},\"v\":[{v}],\"o\":{}{extra}}}\n", s.depth, unsafe { lseek(1, 0, 2) }).as_bytes()); s.count += 1;
        if s.count >= s.cap { let _ = s.file.write_all(b"{\"e\":\"cut\"}\n"); std::process::exit(0); }
    }
    fn list(s: &mut St, v: &[(&str, String, String, usize)]) -> String { v.iter().map(|(n, k, t, a)| { let l = s.ids.len() as u32 + 1; let i = if t.starts_with(['[', '{', '&']) || t.contains(" {") { *s.ids.entry(*a).or_insert(l) } else { 0 }; format!("[\"{n}\",{},{},{i}]", json(k), json(t)) }).collect::<Vec<_>>().join(",") }
    pub fn line(p: u32, l: u32, v: &[(&str, String, String, usize)]) { with(|s| { let t = list(s, v); send(s, "line", p, l, &t, "") }); }
    pub struct F(bool);
    pub fn enter(n: &'static str, p: u32, l: u32, v: &[(&str, String, String, usize)]) -> F { F(with(|s| { s.depth += 1; s.frames += 1; s.stack.push((s.frames, n)); if s.depth > 0 { let t = list(s, v); send(s, "call", p, l, &t, "") } }).is_some()) }
    impl Drop for F { fn drop(&mut self) { if self.0 { let bad = std::thread::panicking(); with(|s| { let l = s.last; if bad { send(s, "exception", 0, l, "", ",\"x\":\"The program panics here.\"") } else { let r = if s.pending.is_empty() { String::new() } else { format!(",\"r\":{}", s.pending) }; send(s, "return", 0, l, "", &r) } s.pending.clear(); s.depth -= 1; s.stack.pop(); }); } } }
    pub fn ret(l: u32, k: String, t: String) { if k != "()" { with(|s| { s.last = l; s.pending = format!("[{},{}]", json(&k), json(&t)) }); } }
}
#[macro_export] #[doc(hidden)] macro_rules! cm_v { ($($n:literal, $x:expr;)*) => { &[$({ #[allow(unused_imports)] use $crate::cm_::{Shown as _, Hidden as _}; let r = $x; ($n, $crate::cm_::kind(r), (&$crate::cm_::V(r)).cm_text(), $crate::cm_::at(r)) }),*] } }
#[macro_export] #[doc(hidden)] macro_rules! cm_r { ($l:expr, $x:expr) => { { let r = $x; { #[allow(unused_imports)] use $crate::cm_::{Shown as _, Hidden as _}; $crate::cm_::ret($l, $crate::cm_::kind(&r), (&$crate::cm_::V(&r)).cm_text()); } r } } }
