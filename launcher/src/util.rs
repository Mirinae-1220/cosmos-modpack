use std::fs;
use std::path::Path;
use std::time::{SystemTime, UNIX_EPOCH};

pub fn parse_version(s: &str) -> Option<(u64, u64, u64)> {
    let p: Vec<u64> = s.trim().split('.').map(|x| x.parse().unwrap_or(u64::MAX)).collect();
    if p.len() < 2 || p.iter().any(|x| *x == u64::MAX) {
        return None;
    }
    Some((p[0], p[1], *p.get(2).unwrap_or(&0)))
}

pub fn own_version() -> (u64, u64, u64) {
    parse_version(env!("CARGO_PKG_VERSION")).unwrap()
}

pub fn ver_str(v: (u64, u64, u64)) -> String {
    format!("{}.{}.{}", v.0, v.1, v.2)
}

pub fn exe_version(path: &Path) -> Option<(u64, u64, u64)> {
    use std::os::windows::ffi::OsStrExt;
    use windows_sys::Win32::Storage::FileSystem::{GetFileVersionInfoSizeW, GetFileVersionInfoW, VerQueryValueW, VS_FIXEDFILEINFO};
    let wpath: Vec<u16> = path.as_os_str().encode_wide().chain(std::iter::once(0)).collect();
    unsafe {
        let size = GetFileVersionInfoSizeW(wpath.as_ptr(), std::ptr::null_mut());
        if size == 0 {
            return None;
        }
        let mut buf = vec![0u8; size as usize];
        if GetFileVersionInfoW(wpath.as_ptr(), 0, size, buf.as_mut_ptr() as *mut _) == 0 {
            return None;
        }
        let root: Vec<u16> = "\\".encode_utf16().chain(std::iter::once(0)).collect();
        let mut ptr: *mut core::ffi::c_void = std::ptr::null_mut();
        let mut len: u32 = 0;
        if VerQueryValueW(buf.as_ptr() as *const _, root.as_ptr(), &mut ptr, &mut len) == 0 || ptr.is_null() {
            return None;
        }
        let info = &*(ptr as *const VS_FIXEDFILEINFO);
        Some(((info.dwFileVersionMS >> 16) as u64, (info.dwFileVersionMS & 0xffff) as u64, (info.dwFileVersionLS >> 16) as u64))
    }
}

pub fn dotnet_ticks(t: SystemTime) -> i64 {
    let d = t.duration_since(UNIX_EPOCH).unwrap_or_default();
    (d.as_nanos() / 100) as i64 + 621_355_968_000_000_000
}

pub fn now_ticks() -> i64 {
    dotnet_ticks(SystemTime::now())
}

pub struct Ini {
    lines: Vec<String>,
}

impl Ini {
    pub fn load(path: &Path) -> Ini {
        let mut lines: Vec<String> = fs::read_to_string(path)
            .map(|s| s.trim_start_matches('\u{feff}').lines().map(|l| l.to_string()).collect())
            .unwrap_or_default();
        if !lines.iter().any(|l| l.trim() == "[General]") {
            lines.insert(0, "[General]".into());
        }
        Ini { lines }
    }

    fn find(&self, key: &str) -> Option<usize> {
        self.lines.iter().position(|l| match l.find('=') {
            Some(eq) if eq > 0 => l[..eq].trim() == key,
            _ => false,
        })
    }

    pub fn set(&mut self, key: &str, value: &str) {
        let line = format!("{}={}", key, value);
        match self.find(key) {
            Some(i) => self.lines[i] = line,
            None => {
                let g = self.lines.iter().position(|l| l.trim() == "[General]").unwrap_or(0);
                self.lines.insert(g + 1, line);
            }
        }
    }

    pub fn set_if_missing(&mut self, key: &str, value: &str) {
        if self.find(key).is_none() {
            self.set(key, value);
        }
    }

    pub fn save(&self, path: &Path) -> std::io::Result<()> {
        if let Some(d) = path.parent() {
            fs::create_dir_all(d)?;
        }
        let mut s = self.lines.join("\r\n");
        s.push_str("\r\n");
        fs::write(path, s)
    }
}

pub fn copy_tree(src: &Path, dst: &Path) -> std::io::Result<()> {
    fs::create_dir_all(dst)?;
    for e in fs::read_dir(src)? {
        let e = e?;
        let to = dst.join(e.file_name());
        if e.file_type()?.is_dir() {
            copy_tree(&e.path(), &to)?;
        } else {
            fs::copy(e.path(), to)?;
        }
    }
    Ok(())
}

pub fn find_file(dir: &Path, name: &str) -> Option<std::path::PathBuf> {
    let rd = fs::read_dir(dir).ok()?;
    let mut dirs = Vec::new();
    for e in rd.flatten() {
        let p = e.path();
        if p.is_dir() {
            dirs.push(p);
        } else if p.file_name().map(|n| n.to_string_lossy().eq_ignore_ascii_case(name)).unwrap_or(false) {
            return Some(p);
        }
    }
    for d in dirs {
        if let Some(f) = find_file(&d, name) {
            return Some(f);
        }
    }
    None
}

pub fn extract_zip(zip: &Path, dest: &Path) -> Result<(), String> {
    let f = fs::File::open(zip).map_err(|e| e.to_string())?;
    let mut a = ::zip::ZipArchive::new(f).map_err(|e| e.to_string())?;
    a.extract(dest).map_err(|e| e.to_string())
}
