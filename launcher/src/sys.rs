use std::path::{Path, PathBuf};
use sysinfo::{ProcessRefreshKind, RefreshKind, System, UpdateKind};
use windows_sys::Win32::Foundation::{BOOL, HWND, LPARAM, WPARAM};
use windows_sys::Win32::UI::WindowsAndMessaging::{
    EnumWindows, GetWindowTextW, GetWindowThreadProcessId, IsWindowVisible, MessageBoxW, PostMessageW, IDYES, MB_ICONINFORMATION,
    MB_ICONQUESTION, MB_OK, MB_OKCANCEL, MB_SETFOREGROUND, MB_TOPMOST, MB_YESNO, IDOK, WM_CLOSE,
};

pub struct Proc {
    pub pid: u32,
    pub exe: PathBuf,
}

fn starts_with_ci(path: &Path, dir: &Path) -> bool {
    path.to_string_lossy().to_lowercase().starts_with(&dir.to_string_lossy().to_lowercase())
}

pub fn processes(names: &[&str], under: &Path) -> Vec<Proc> {
    let sys = System::new_with_specifics(RefreshKind::new().with_processes(ProcessRefreshKind::new().with_exe(UpdateKind::Always)));
    let mut out = Vec::new();
    for (pid, p) in sys.processes() {
        let name = p.name().to_lowercase();
        if !names.iter().any(|n| name == *n) {
            continue;
        }
        if let Some(exe) = p.exe() {
            if starts_with_ci(exe, under) {
                out.push(Proc { pid: pid.as_u32(), exe: exe.to_path_buf() });
            }
        }
    }
    out
}

pub fn kill(pid: u32) {
    let sys = System::new_with_specifics(RefreshKind::new().with_processes(ProcessRefreshKind::new()));
    if let Some(p) = sys.process(sysinfo::Pid::from_u32(pid)) {
        p.kill();
    }
}

pub fn alive(pid: u32) -> bool {
    let sys = System::new_with_specifics(RefreshKind::new().with_processes(ProcessRefreshKind::new()));
    sys.process(sysinfo::Pid::from_u32(pid)).is_some()
}

pub fn total_ram_mb() -> u64 {
    let mut sys = System::new();
    sys.refresh_memory();
    sys.total_memory() / (1024 * 1024)
}

pub fn available_ram_mb() -> u64 {
    let mut sys = System::new();
    sys.refresh_memory();
    sys.available_memory() / (1024 * 1024)
}

/// PC summary for the log bundle: OS, CPU, memory, every graphics card with its driver and real VRAM, screens.
/// Runs a hidden PowerShell (WMI and the display class registry key) and gives up after 20 seconds.
pub fn hardware_report() -> String {
    use std::io::Read;
    use std::os::windows::process::CommandExt;
    // WMI's AdapterRAM stops at 4 GB, so the driver's qwMemorySize in the registry is preferred
    let script = r##"
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$ErrorActionPreference = 'SilentlyContinue'
$os = Get-CimInstance Win32_OperatingSystem
"OS: $($os.Caption) $($os.Version) ($($os.OSArchitecture))"
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
"CPU: $($cpu.Name.Trim()), 코어 $($cpu.NumberOfCores)개, 스레드 $($cpu.NumberOfLogicalProcessors)개"
$mem = @(Get-CimInstance Win32_PhysicalMemory)
"메모리: {0}GB ({1}개 장착, {2}MHz)" -f [math]::Round(($mem | Measure-Object Capacity -Sum).Sum / 1GB), $mem.Count, $mem[0].ConfiguredClockSpeed
$vram = @{}
Get-ItemProperty 'HKLM:\SYSTEM\ControlSet001\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}\0*' | ForEach-Object {
    $q = $_.'HardwareInformation.qwMemorySize'
    if ($q -is [byte[]]) { $q = [BitConverter]::ToUInt64($q, 0) }
    if ($q) { $vram[$_.DriverDesc] = [double]$q }
}
foreach ($g in Get-CimInstance Win32_VideoController) {
    $v = if ($vram[$g.Name]) { $vram[$g.Name] } else { [double]$g.AdapterRAM }
    $date = if ($g.DriverDate) { $g.DriverDate.ToString('yyyy-MM-dd') } else { '?' }
    "그래픽: {0}, 드라이버 {1} ({2}), 전용 메모리 {3:N1}GB, 화면 {4}x{5} {6}Hz" -f $g.Name, $g.DriverVersion, $date, ($v / 1GB), $g.CurrentHorizontalResolution, $g.CurrentVerticalResolution, $g.CurrentRefreshRate
}
foreach ($d in Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3') { "디스크 {0} 남은 공간: {1:N0}GB / {2:N0}GB" -f $d.DeviceID, ($d.FreeSpace / 1GB), ($d.Size / 1GB) }
"##;
    let child = std::process::Command::new("powershell.exe")
        .args(["-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", script])
        .creation_flags(0x0800_0000)
        .stdin(std::process::Stdio::null())
        .stdout(std::process::Stdio::piped())
        .stderr(std::process::Stdio::null())
        .spawn();
    let mut child = match child {
        Ok(c) => c,
        Err(e) => return format!("PC 사양을 읽지 못했습니다: {}\r\n", e),
    };
    let pid = child.id();
    let mut stdout = child.stdout.take();
    let (tx, rx) = std::sync::mpsc::channel();
    std::thread::spawn(move || {
        let mut buf = Vec::new();
        if let Some(out) = stdout.as_mut() {
            let _ = out.read_to_end(&mut buf);
        }
        let _ = tx.send(buf);
    });
    match rx.recv_timeout(std::time::Duration::from_secs(20)) {
        Ok(buf) => {
            let _ = child.wait();
            String::from_utf8_lossy(&buf).replace("\r\n", "\n").replace('\n', "\r\n")
        }
        Err(_) => {
            kill(pid);
            "PC 사양을 20초 안에 읽지 못했습니다.\r\n".into()
        }
    }
}

/// Opens Explorer with the file selected.
pub fn reveal_file(path: &Path) {
    use std::os::windows::process::CommandExt;
    let _ = std::process::Command::new("explorer.exe").raw_arg(format!("/select,\"{}\"", path.display())).spawn();
}

struct Collect {
    pids: Vec<u32>,
    found: Vec<(HWND, u32, String)>,
}

unsafe extern "system" fn enum_cb(hwnd: HWND, lparam: LPARAM) -> BOOL {
    let c = &mut *(lparam as *mut Collect);
    let mut pid: u32 = 0;
    GetWindowThreadProcessId(hwnd, &mut pid);
    if c.pids.contains(&pid) && IsWindowVisible(hwnd) != 0 {
        let mut buf = [0u16; 512];
        let n = GetWindowTextW(hwnd, buf.as_mut_ptr(), buf.len() as i32);
        let title = String::from_utf16_lossy(&buf[..n.max(0) as usize]);
        c.found.push((hwnd, pid, title));
    }
    1
}

pub fn windows_of(pids: &[u32]) -> Vec<(isize, u32, String)> {
    let mut c = Collect { pids: pids.to_vec(), found: Vec::new() };
    unsafe {
        EnumWindows(Some(enum_cb), &mut c as *mut Collect as LPARAM);
    }
    c.found.into_iter().map(|(h, p, t)| (h as isize, p, t)).collect()
}

pub fn close_windows(pids: &[u32]) {
    for (h, _, _) in windows_of(pids) {
        unsafe {
            PostMessageW(h as HWND, WM_CLOSE, 0 as WPARAM, 0 as LPARAM);
        }
    }
}

fn wide(s: &str) -> Vec<u16> {
    s.encode_utf16().chain(std::iter::once(0)).collect()
}

pub fn message_info(title: &str, text: &str) {
    unsafe {
        MessageBoxW(0 as HWND, wide(text).as_ptr(), wide(title).as_ptr(), MB_OK | MB_ICONINFORMATION | MB_TOPMOST | MB_SETFOREGROUND);
    }
}

pub fn message_ok_cancel(title: &str, text: &str) -> bool {
    unsafe {
        MessageBoxW(0 as HWND, wide(text).as_ptr(), wide(title).as_ptr(), MB_OKCANCEL | MB_ICONINFORMATION | MB_TOPMOST | MB_SETFOREGROUND)
            == IDOK
    }
}

pub fn message_yes_no(title: &str, text: &str) -> bool {
    unsafe {
        MessageBoxW(0 as HWND, wide(text).as_ptr(), wide(title).as_ptr(), MB_YESNO | MB_ICONQUESTION | MB_TOPMOST | MB_SETFOREGROUND) == IDYES
    }
}

pub fn open_folder(path: &Path) {
    let _ = std::fs::create_dir_all(path);
    let _ = std::process::Command::new("explorer.exe").arg(path).spawn();
}

pub fn file_version(path: &Path) -> (u64, u64, u64) {
    crate::util::exe_version(path).unwrap_or((0, 0, 0))
}

/// Takes the launcher's single-instance lock for this home folder and keeps it until the process exits.
/// Waits up to `wait_ms` so a window that is closing (self-update restart, quick reopen) can finish first.
pub fn single_instance(key: &str, wait_ms: u32) -> bool {
    use windows_sys::Win32::Foundation::{GetLastError, ERROR_ALREADY_EXISTS, WAIT_ABANDONED, WAIT_OBJECT_0};
    use windows_sys::Win32::System::Threading::{CreateMutexW, WaitForSingleObject};
    let name = wide(&format!("Local\\cosmos-launcher-{}", key));
    unsafe {
        let h = CreateMutexW(std::ptr::null(), 1, name.as_ptr());
        if h == 0 || GetLastError() != ERROR_ALREADY_EXISTS {
            // new lock (ours), or the lock could not be made at all: never block the user on that
            return true;
        }
        let r = WaitForSingleObject(h, wait_ms);
        r == WAIT_OBJECT_0 || r == WAIT_ABANDONED
    }
}

struct Titled {
    title: String,
    me: u32,
    found: Vec<(HWND, u32)>,
}

unsafe extern "system" fn titled_cb(hwnd: HWND, lparam: LPARAM) -> BOOL {
    let c = &mut *(lparam as *mut Titled);
    let mut pid: u32 = 0;
    GetWindowThreadProcessId(hwnd, &mut pid);
    if pid != c.me && IsWindowVisible(hwnd) != 0 {
        let mut buf = [0u16; 64];
        let n = GetWindowTextW(hwnd, buf.as_mut_ptr(), buf.len() as i32);
        if String::from_utf16_lossy(&buf[..n.max(0) as usize]) == c.title {
            c.found.push((hwnd, pid));
        }
    }
    1
}

/// Brings another launcher's window to the front. False if none is visible yet.
pub fn focus_other_launcher(title: &str) -> bool {
    use windows_sys::Win32::UI::WindowsAndMessaging::{IsIconic, SetForegroundWindow, ShowWindow, SW_RESTORE};
    let mut c = Titled { title: title.to_string(), me: std::process::id(), found: Vec::new() };
    unsafe {
        EnumWindows(Some(titled_cb), &mut c as *mut Titled as LPARAM);
    }
    let sys = System::new_with_specifics(RefreshKind::new().with_processes(ProcessRefreshKind::new()));
    for (h, pid) in c.found {
        // only our launcher (any copy, e.g. "cosmos (1).exe" in Downloads), not some other "COSMOS" window
        let ours = sys.process(sysinfo::Pid::from_u32(pid)).map(|p| p.name().to_lowercase().starts_with("cosmos")).unwrap_or(false);
        if ours {
            unsafe {
                if IsIconic(h) != 0 {
                    ShowWindow(h, SW_RESTORE);
                }
                SetForegroundWindow(h);
            }
            return true;
        }
    }
    false
}
