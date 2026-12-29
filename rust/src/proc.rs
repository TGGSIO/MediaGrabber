//! Programmes lancés par l'application (yt-dlp, ffmpeg, spotDL). Chacun a son groupe Windows : l'arrêter arrête aussi
//! ses sous-programmes, et si l'application disparaît, ils disparaissent avec elle.

use std::io::Read;
use std::os::windows::{io::AsRawHandle, process::CommandExt};
use std::process::{Child, ChildStderr, ChildStdin, ChildStdout, Command, Stdio};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Condvar, Mutex};
use std::time::Duration;
use windows::Win32::Foundation::{CloseHandle, HANDLE};
use windows::Win32::System::JobObjects::*;

/// Un drapeau qu'on peut attendre.
#[derive(Default)]
pub struct Stop { on: AtomicBool, m: Mutex<()>, c: Condvar }
impl Stop {
    pub fn is_set(&self) -> bool { self.on.load(Ordering::SeqCst) }
    pub fn set(&self) { let _m = self.m.lock(); self.on.store(true, Ordering::SeqCst); self.c.notify_all(); }
    pub fn clear(&self) { self.on.store(false, Ordering::SeqCst); }
    /// Vrai dès que le drapeau est levé, faux une fois le temps passé.
    pub fn wait(&self, ms: u64) -> bool {
        let m = self.m.lock().unwrap();
        let _ = self.c.wait_timeout_while(m, Duration::from_millis(ms), |_| !self.is_set()); self.is_set()
    }
}

struct Job(HANDLE);
unsafe impl Send for Job {}
unsafe impl Sync for Job {}
impl Drop for Job { fn drop(&mut self) { unsafe { let _ = CloseHandle(self.0); } } }

pub struct Proc { child: Mutex<Child>, job: Option<Job> }

pub fn command(exe: impl AsRef<std::ffi::OsStr>) -> Command { let mut c = Command::new(exe); c.creation_flags(0x0800_0000); c }

impl Proc {
    pub fn spawn(cmd: &mut Command) -> std::io::Result<Arc<Proc>> {
        let child = cmd.stdout(Stdio::piped()).stderr(Stdio::piped()).spawn()?;
        let job = unsafe {
            CreateJobObjectW(None, None).ok().map(Job).inspect(|j| {
                let mut i = JOBOBJECT_EXTENDED_LIMIT_INFORMATION::default(); i.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
                let _ = SetInformationJobObject(j.0, JobObjectExtendedLimitInformation, &i as *const _ as _, size_of_val(&i) as u32);
                let _ = AssignProcessToJobObject(j.0, HANDLE(child.as_raw_handle()));
            })
        };
        Ok(Arc::new(Proc { child: Mutex::new(child), job }))
    }
    pub fn stdout(&self) -> Option<ChildStdout> { self.child.lock().unwrap().stdout.take() }
    pub fn stderr(&self) -> Option<ChildStderr> { self.child.lock().unwrap().stderr.take() }
    pub fn stdin(&self) -> Option<ChildStdin> { self.child.lock().unwrap().stdin.take() }
    pub fn kill(&self) { if let Some(j) = &self.job { unsafe { let _ = TerminateJobObject(j.0, 1); } } }
    pub fn running(&self) -> bool { matches!(self.child.lock().unwrap().try_wait(), Ok(None)) }
    /// Code de sortie. L'attente ne bloque pas les autres appels.
    pub fn wait(&self) -> i32 {
        loop {
            match self.child.lock().unwrap().try_wait() { Ok(Some(s)) => return s.code().unwrap_or(1), Err(_) => return 1, Ok(None) => {} }
            std::thread::sleep(Duration::from_millis(10));
        }
    }
    /// Lit la sortie ligne à ligne (`line`), garde les erreurs. Rend (code, erreurs).
    pub fn follow(&self, mut line: impl FnMut(&str)) -> (i32, String) {
        let err = self.stderr(); let t = std::thread::spawn(move || { let mut v = vec![]; if let Some(mut e) = err { let _ = e.read_to_end(&mut v); } String::from_utf8_lossy(&v).into_owned() });
        if let Some(o) = self.stdout() {
by_line(o, &mut line);
        }
        let e = t.join().unwrap_or_default(); (self.wait(), e)
    }
    /// Toute la sortie d'un coup : (code, sortie, erreurs).
    pub fn output(&self) -> (i32, Vec<u8>, String) {
        let err = self.stderr(); let t = std::thread::spawn(move || { let mut v = vec![]; if let Some(mut e) = err { let _ = e.read_to_end(&mut v); } String::from_utf8_lossy(&v).into_owned() });
        let mut out = vec![]; if let Some(mut o) = self.stdout() { let _ = o.read_to_end(&mut out); }
        let e = t.join().unwrap_or_default(); (self.wait(), out, e)
    }
}
/// Rend chaque ligne dès qu'elle arrive. Un « \r » seul termine aussi une ligne : c'est ainsi que spotDL redessine son avancement.
fn by_line(mut o: impl Read, line: &mut impl FnMut(&str)) {
    let (mut buf, mut bytes) = (vec![], [0u8; 8192]);
    let mut send = |buf: &mut Vec<u8>| { if !buf.is_empty() { line(&String::from_utf8_lossy(buf)); buf.clear(); } };
    while let Ok(n @ 1..) = o.read(&mut bytes) { for &b in &bytes[..n] { if b == b'\n' || b == b'\r' { send(&mut buf) } else { buf.push(b) } } }
    send(&mut buf);
}
/// Lance, attend, rend (code, sortie, erreurs).
pub fn run(cmd: &mut Command) -> std::io::Result<(i32, Vec<u8>, String)> { Ok(Proc::spawn(cmd.stdin(Stdio::null()))?.output()) }

#[cfg(test)]
mod tests {
    #[test]
    fn lignes_au_fil_de_l_eau() {
        let mut got = vec![]; super::by_line("10 %\r20 %\r\nété\n\nfin".as_bytes(), &mut |l: &str| got.push(l.to_string()));
        assert_eq!(got, ["10 %", "20 %", "été", "fin"]);
    }
}
