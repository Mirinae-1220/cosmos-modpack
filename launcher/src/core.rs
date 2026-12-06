use crate::net::{self, Algo};
use crate::sys;
use crate::util::{self, Ini};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};
use sha1::Digest;
use std::collections::{HashMap, HashSet};
use std::fs;
use std::io::Write;
use std::os::windows::process::CommandExt;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicI64, AtomicUsize, Ordering};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

pub const INSTANCE: &str = "cosmos";
const CREATE_NO_WINDOW: u32 = 0x0800_0000;

#[derive(Serialize, Deserialize, Clone)]
#[serde(rename_all = "PascalCase")]
pub struct Settings {
    #[serde(rename = "MemoryGB", default)]
    pub memory_gb: u64,
    #[serde(default = "default_window")]
    pub window: String,
    #[serde(default = "yes")]
    pub auto_join: bool,
    #[serde(default)]
    pub shaders: bool,
    #[serde(default = "yes")]
    pub keep_open: bool,
}

fn default_window() -> String {
    "default".into()
}
fn yes() -> bool {
    true
}

impl Default for Settings {
    fn default() -> Self {
        Settings { memory_gb: 0, window: "default".into(), auto_join: true, shaders: false, keep_open: true }
    }
}

impl Settings {
    pub fn load(home: &Path) -> Settings {
        fs::read_to_string(home.join("settings.json"))
            .ok()
            .and_then(|s| serde_json::from_str::<Settings>(s.trim_start_matches('\u{feff}')).ok())
            .map(|mut s| {
                if s.window.is_empty() {
                    s.window = "default".into();
                }
                s
            })
            .unwrap_or_default()
    }

    pub fn save(&self, home: &Path) -> std::io::Result<()> {
        fs::create_dir_all(home)?;
        fs::write(home.join("settings.json"), serde_json::to_string(self).unwrap())
    }
}

#[derive(Default, Clone)]
pub struct Info {
    pub mc: String,
    pub neoforge: String,
    pub pack_version: String,
    pub server: String,
    pub notice: String,
    pub changelog: Vec<Value>,
    pub mod_count: usize,
}

#[derive(Default)]
pub struct Shared {
    pub status: String,
    pub status_error: bool,
    pub progress: f64,
    pub log: Vec<String>,
}

#[derive(Clone, Default)]
pub struct UpdateInfo {
    pub launcher: Option<String>,
    pub pack: Option<String>,
}

impl UpdateInfo {
    pub fn any(&self) -> bool {
        self.launcher.is_some() || self.pack.is_some()
    }
    pub fn describe(&self) -> String {
        let mut parts = Vec::new();
        if let Some(l) = &self.launcher {
            parts.push(format!("런처 {}", l));
        }
        if let Some(p) = &self.pack {
            parts.push(format!("모드팩 {}", p));
        }
        parts.join(", ")
    }
}

#[derive(PartialEq)]
pub enum LaunchResult {
    Started,
    Failed,
    Timeout,
}

#[derive(Default)]
struct State {
    info: Info,
    synced_stamp: String,
    javaw: Option<PathBuf>,
    last_manifest: Option<Value>,
    last_want_mem: u64,
}

pub struct Core {
    pub home: PathBuf,
    pub manifest_source: String,
    pub prism_dir: PathBuf,
    pub instance_dir: PathBuf,
    pub game_dir: PathBuf,
    pub ram_mb: u64,
    pub shared: Mutex<Shared>,
    pub settings: Mutex<Settings>,
    state: Mutex<State>,
    pub pending_self_update: std::sync::atomic::AtomicBool,
    pub swap_on_exit: std::sync::atomic::AtomicBool,
    pub deferred_sync: std::sync::atomic::AtomicBool,
}

fn s(v: &Value, k: &str) -> String {
    match v.get(k) {
        Some(Value::String(x)) => x.clone(),
        Some(Value::Null) | None => String::new(),
        Some(o) => o.to_string(),
    }
}

pub fn jstr(v: &Value, k: &str) -> String {
    s(v, k)
}

fn obj<'a>(v: &'a Value, k: &str) -> Option<&'a Value> {
    v.get(k).filter(|x| x.is_object())
}

pub fn pack_stamp(m: &Value) -> String {
    let mut parts = vec![s(m, "minecraft"), s(m, "neoforge")];
    if let Some(files) = m.get("files").and_then(|f| f.as_array()) {
        for d in files {
            if s(d, "side") == "server" {
                continue;
            }
            parts.push(format!("{}|{}", s(d, "path"), s(d, "sha1")));
        }
    }
    parts.sort();
    let mut h = sha1::Sha1::new();
    h.update(parts.join("\n").as_bytes());
    format!("v2:{}", hex::encode(h.finalize()))
}

impl Core {
    pub fn new(home: PathBuf, manifest_source: String) -> Arc<Core> {
        let prism_dir = home.join("prism");
        let instance_dir = prism_dir.join("instances").join(INSTANCE);
        let game_dir = instance_dir.join("minecraft");
        let settings = Settings::load(&home);
        let mut st = State { last_want_mem: 8192, ..Default::default() };
        st.synced_stamp = fs::read_to_string(home.join("synced.txt")).map(|s| s.trim().to_string()).unwrap_or_default();
        let core = Core {
            home: home.clone(),
            manifest_source,
            prism_dir,
            instance_dir,
            game_dir,
            ram_mb: sys::total_ram_mb(),
            shared: Mutex::new(Shared { status: "준비 중".into(), progress: -1.0, ..Default::default() }),
            settings: Mutex::new(settings),
            state: Mutex::new(st),
            pending_self_update: Default::default(),
            swap_on_exit: Default::default(),
            deferred_sync: Default::default(),
        };
        if let Ok(text) = fs::read_to_string(home.join("manifest.json")) {
            if let Ok(m) = serde_json::from_str::<Value>(text.trim_start_matches('\u{feff}')) {
                core.read_info(&m);
                let mut stl = core.state.lock().unwrap();
                if !stl.synced_stamp.starts_with("v2:") {
                    stl.synced_stamp = pack_stamp(&m);
                }
            }
        }
        Arc::new(core)
    }

    pub fn log(&self, line: impl Into<String>) {
        let line = line.into();
        let now = chrono_like_now();
        let mut sh = self.shared.lock().unwrap();
        sh.log.push(format!("{} {}", &now[11..], line));
        let _ = fs::create_dir_all(&self.home);
        if let Ok(mut f) = fs::OpenOptions::new().create(true).append(true).open(self.home.join("cosmos.log")) {
            let _ = writeln!(f, "{} {}", now, line);
        }
    }

    pub fn status(&self, s: impl Into<String>) {
        let mut sh = self.shared.lock().unwrap();
        sh.status = s.into();
        sh.status_error = false;
    }

    pub fn status_err(&self, s: impl Into<String>) {
        let mut sh = self.shared.lock().unwrap();
        sh.status = s.into();
        sh.status_error = true;
    }

    pub fn progress(&self, p: f64) {
        self.shared.lock().unwrap().progress = p;
    }

    pub fn info(&self) -> Info {
        self.state.lock().unwrap().info.clone()
    }

    fn read_info(&self, m: &Value) {
        let mut info = Info {
            mc: s(m, "minecraft"),
            neoforge: s(m, "neoforge"),
            pack_version: s(m, "packVersion"),
            server: s(m, "server"),
            notice: s(m, "notice"),
            ..Default::default()
        };
        if let Some(files) = m.get("files").and_then(|f| f.as_array()) {
            info.mod_count = files.iter().filter(|d| s(d, "kind") == "mod" && s(d, "side") != "server").count();
        }
        if let Some(cl) = m.get("changelog").and_then(|c| c.as_array()) {
            info.changelog = cl.iter().filter(|x| x.is_object()).cloned().collect();
        }
        self.state.lock().unwrap().info = info;
    }

    // ---------- 자기 설치
    pub fn self_install(&self) {
        let selfp = std::env::current_exe().unwrap_or_default();
        let target = self.home.join("cosmos.exe");
        let _ = fs::create_dir_all(&self.home);
        if !same_path(&selfp, &target) {
            let same = target.exists()
                && net::file_hash(Algo::Sha256, &target).ok() == net::file_hash(Algo::Sha256, &selfp).ok();
            let older = target.exists() && sys::file_version(&selfp) < sys::file_version(&target);
            if !same && !older {
                match fs::copy(&selfp, &target) {
                    Ok(_) => self.log(format!("cosmos 런처를 설치했습니다: {}", target.display())),
                    Err(e) => {
                        self.log(format!("런처를 복사하지 못했습니다. 계속 진행합니다: {}", e));
                        return;
                    }
                }
            }
        }
        let mut links = Vec::new();
        if let Some(d) = dirs::desktop_dir() {
            links.push(d.join("cosmos.lnk"));
        }
        if let Some(d) = dirs::data_dir() {
            links.push(d.join("Microsoft").join("Windows").join("Start Menu").join("Programs").join("cosmos.lnk"));
        }
        for lnk in links {
            if lnk.exists() {
                continue;
            }
            match mslnk::ShellLink::new(&target) {
                Ok(mut sl) => {
                    sl.set_working_dir(Some(self.home.to_string_lossy().to_string()));
                    sl.set_name(Some("COSMOS 마인크래프트".into()));
                    if let Err(e) = sl.create_lnk(&lnk) {
                        self.log(format!("바로 가기를 만들지 못했습니다. 계속 진행합니다: {}", e));
                    }
                }
                Err(e) => self.log(format!("바로 가기를 만들지 못했습니다. 계속 진행합니다: {}", e)),
            }
        }
    }

    // ---------- 전체 동기화
    pub fn sync(&self, full: bool) -> Result<bool, String> {
        let _ = fs::create_dir_all(&self.home);
        self.status("팩 정보 확인 중");
        self.progress(0.0);
        let m = self.load_manifest()?;
        self.read_info(&m);
        self.state.lock().unwrap().last_manifest = Some(m.clone());
        let info = self.info();
        self.log(format!("팩 '{}' 버전 {} (Minecraft {}, NeoForge {})", s(&m, "name"), info.pack_version, info.mc, info.neoforge));

        if self.check_self_update(obj(&m, "launcher"))? {
            return Ok(false);
        }
        if self.game_running() {
            let ver = obj(&m, "java").map(|j| s(j, "version")).unwrap_or_default().replace('+', "_");
            self.state.lock().unwrap().javaw = util::find_file(&self.home.join("java").join(ver), "javaw.exe");
            self.deferred_sync.store(true, Ordering::SeqCst);
            self.log("게임이 켜져 있어서 모드 확인은 게임을 끈 뒤에 합니다.");
            self.progress(-1.0);
            self.status("모드 확인 대기 (게임 종료 후)");
            return Ok(true);
        }
        self.deferred_sync.store(false, Ordering::SeqCst);

        self.ensure_prism(obj(&m, "prism").ok_or("팩 정보가 잘못되었습니다. 서버 관리자에게 알려 주십시오.")?)?;
        self.ensure_java(obj(&m, "java").ok_or("팩 정보가 잘못되었습니다. 서버 관리자에게 알려 주십시오.")?)?;
        let want = m.get("memoryMB").and_then(|x| x.as_u64()).unwrap_or(8192);
        self.state.lock().unwrap().last_want_mem = want;
        let mem = self.pick_memory(want);
        self.write_prism_config(mem)?;
        self.write_instance(&m, mem)?;
        self.sync_files(&m, full)?;
        self.migrate_keys();
        let stamp = pack_stamp(&m);
        let _ = fs::write(self.home.join("synced.txt"), &stamp);
        self.state.lock().unwrap().synced_stamp = stamp;

        self.progress(1.0);
        self.status("준비 완료");
        Ok(true)
    }

    pub fn check_remote(&self) -> Result<UpdateInfo, String> {
        let text = net::fetch_manifest(&self.manifest_source, &|l| self.log(l))?;
        let m: Value = serde_json::from_str(&text).map_err(|e| e.to_string())?;
        let mut info = UpdateInfo::default();
        if let Some(l) = obj(&m, "launcher") {
            if let Some(want) = util::parse_version(&s(l, "version")) {
                if want > util::own_version() {
                    info.launcher = Some(util::ver_str(want));
                }
            }
        }
        if pack_stamp(&m) != self.state.lock().unwrap().synced_stamp {
            info.pack = Some(s(&m, "packVersion"));
        }
        Ok(info)
    }

    fn load_manifest(&self) -> Result<Value, String> {
        let cache = self.home.join("manifest.json");
        match net::fetch_manifest(&self.manifest_source, &|l| self.log(l))
            .and_then(|t| serde_json::from_str::<Value>(&t).map(|v| (t, v)).map_err(|e| e.to_string()))
        {
            Ok((text, v)) => {
                let _ = fs::write(&cache, text);
                Ok(v)
            }
            Err(e) => {
                if !cache.exists() {
                    return Err(format!("팩 정보를 받지 못했습니다. 인터넷 연결을 확인해 주십시오. ({})", e));
                }
                self.log(format!("팩 정보를 받지 못해 마지막으로 받은 정보로 진행합니다. ({})", e));
                let t = fs::read_to_string(&cache).map_err(|e| e.to_string())?;
                serde_json::from_str(t.trim_start_matches('\u{feff}')).map_err(|e| e.to_string())
            }
        }
    }

    // ---------- 런처 자체 업데이트
    fn check_self_update(&self, l: Option<&Value>) -> Result<bool, String> {
        let l = match l {
            Some(l) => l,
            None => return Ok(false),
        };
        let want = match util::parse_version(&s(l, "version")) {
            Some(v) => v,
            None => return Ok(false),
        };
        let have = util::own_version();
        if want <= have {
            return Ok(false);
        }
        let url = s(l, "url");
        if url.is_empty() {
            return Ok(false);
        }
        let want_s = util::ver_str(want);
        let mark = self.home.join(".self-update");
        if let Ok(t) = fs::read_to_string(&mark) {
            let parts: Vec<&str> = t.split('|').collect();
            if parts.len() == 2 && parts[0] == want_s {
                if let Ok(ticks) = parts[1].trim().parse::<i64>() {
                    if util::now_ticks() - ticks < 30 * 60 * 10_000_000 {
                        let pending = self.home.join("cosmos.new.exe");
                        if pending.exists() {
                            self.log(format!("런처 업데이트({}) 파일을 받았지만 교체하지 못했습니다(파일 사용 중). 이 창을 닫으면 다시 교체를 시도합니다.", want_s));
                            self.swap_on_exit.store(true, Ordering::SeqCst);
                        } else {
                            self.log(format!("런처 업데이트({}) 파일이 사라졌습니다. 백신(Windows 보안)이 지웠을 수 있습니다. 보호 기록을 확인하거나 새 cosmos.exe를 직접 받아 주십시오.", want_s));
                        }
                        self.status_err("런처를 새 버전으로 바꾸지 못했습니다. '로그'를 확인해 주십시오.");
                        return Ok(false);
                    }
                }
            }
        }
        let exe = self.home.join("cosmos.exe");
        let me = std::process::id();
        let others: Vec<sys::Proc> = sys::processes(&["cosmos.exe"], &self.home).into_iter().filter(|p| p.pid != me && same_path(&p.exe, &exe)).collect();
        if !others.is_empty() {
            self.log(format!("다른 COSMOS 창이 열려 있어서 런처 업데이트({})를 미뤘습니다.", want_s));
            self.status_err("다른 COSMOS 창을 모두 닫고 다시 켜면 새 런처로 바뀝니다.");
            return Ok(false);
        }
        let _ = fs::write(&mark, format!("{}|{}", want_s, util::now_ticks()));
        self.status(format!("런처 업데이트 중 {}", want_s));
        self.log(format!("런처를 업데이트합니다: {} -> {}", util::ver_str(have), want_s));
        let tmp = self.home.join("cosmos.new.exe");
        net::download(&url, &tmp, &s(l, "sha256"), Algo::Sha256, &|_| {})?;
        let cmd = format!(
            "/c (for /L %i in (1,1,15) do @(ping 127.0.0.1 -n 3 > nul & move /y \"{t}\" \"{e}\" > nul 2>&1 && (start \"\" \"{e}\" & exit))) & start \"\" \"{e}\"",
            t = tmp.display(),
            e = exe.display()
        );
        std::process::Command::new("cmd.exe").raw_arg(cmd).creation_flags(CREATE_NO_WINDOW).spawn().map_err(|e| e.to_string())?;
        self.pending_self_update.store(true, Ordering::SeqCst);
        Ok(true)
    }

    pub fn swap_after_exit(&self) {
        let exe = self.home.join("cosmos.exe");
        let tmp = self.home.join("cosmos.new.exe");
        let cmd = format!(
            "/c for /L %i in (1,1,15) do @(ping 127.0.0.1 -n 3 > nul & move /y \"{}\" \"{}\" > nul 2>&1 && exit)",
            tmp.display(),
            exe.display()
        );
        let _ = std::process::Command::new("cmd.exe").raw_arg(cmd).creation_flags(CREATE_NO_WINDOW).spawn();
    }

    // ---------- Prism
    fn ensure_prism(&self, p: &Value) -> Result<(), String> {
        let ver = s(p, "version");
        let marker = self.prism_dir.join(".cosmos-prism-version");
        let exe = self.prism_dir.join("prismlauncher.exe");
        if exe.exists() && fs::read_to_string(&marker).map(|t| t.trim() == ver).unwrap_or(false) {
            return Ok(());
        }
        if !sys::processes(&["prismlauncher.exe"], &self.prism_dir).is_empty() {
            return Err("Prism Launcher가 열려 있어서 업데이트할 수 없습니다. Prism 창을 닫고 런처를 다시 켜 주십시오.".into());
        }
        self.status(format!("Prism Launcher {} 설치 중", ver));
        self.log(format!("Prism Launcher {} 파일을 내려받고 있습니다.", ver));
        let zip = self.home.join("tmp").join("prism.zip");
        net::download(&s(p, "url"), &zip, &s(p, "sha256"), Algo::Sha256, &|_| {})?;
        let tmp_dir = self.home.join("tmp").join("prism");
        let _ = fs::remove_dir_all(&tmp_dir);
        util::extract_zip(&zip, &tmp_dir)?;
        util::copy_tree(&tmp_dir, &self.prism_dir).map_err(|e| e.to_string())?;
        fs::write(self.prism_dir.join("portable.txt"), "").map_err(|e| e.to_string())?;
        fs::write(&marker, &ver).map_err(|e| e.to_string())?;
        let _ = fs::remove_dir_all(&tmp_dir);
        let _ = fs::remove_file(&zip);
        self.log("Prism Launcher를 설치했습니다.");
        Ok(())
    }

    // ---------- Java
    fn ensure_java(&self, j: &Value) -> Result<(), String> {
        let ver = s(j, "version");
        let dir = self.home.join("java").join(ver.replace('+', "_"));
        if let Some(found) = util::find_file(&dir, "javaw.exe") {
            self.state.lock().unwrap().javaw = Some(found);
            return Ok(());
        }
        self.status(format!("Java {} 설치 중", ver));
        self.log(format!("Java {} 파일을 내려받고 있습니다.", ver));
        let zip = self.home.join("tmp").join("java.zip");
        net::download(&s(j, "url"), &zip, &s(j, "sha256"), Algo::Sha256, &|_| {})?;
        let tmp_dir = PathBuf::from(format!("{}.tmp", dir.display()));
        let _ = fs::remove_dir_all(&tmp_dir);
        util::extract_zip(&zip, &tmp_dir)?;
        let _ = fs::remove_dir_all(&dir);
        fs::rename(&tmp_dir, &dir).map_err(|e| e.to_string())?;
        let _ = fs::remove_file(&zip);
        let found = util::find_file(&dir, "javaw.exe").ok_or("Java 설치 파일이 잘못되었습니다. 다시 시도해 주십시오.")?;
        self.state.lock().unwrap().javaw = Some(found);
        self.log("Java를 설치했습니다.");
        Ok(())
    }

    pub fn auto_memory_mb(&self) -> u64 {
        let want = self.state.lock().unwrap().last_want_mem;
        let half = (self.ram_mb / 2) / 1024 * 1024;
        4096.max(want.min(half))
    }

    fn pick_memory(&self, want: u64) -> u64 {
        self.state.lock().unwrap().last_want_mem = want;
        let set = self.settings.lock().unwrap().memory_gb;
        let mem = if set > 0 { set * 1024 } else { self.auto_memory_mb() };
        self.log(format!(
            "PC 메모리 {}GB 중 게임에 {}GB를 할당합니다{}",
            self.ram_mb / 1024,
            mem / 1024,
            if set > 0 { " (직접 설정한 값)" } else { "" }
        ));
        mem
    }

    pub fn apply_settings(&self) -> Result<(), String> {
        let (m, javaw_known, want) = {
            let st = self.state.lock().unwrap();
            (st.last_manifest.clone(), st.javaw.is_some(), st.last_want_mem)
        };
        let m = match m {
            Some(m) if javaw_known => m,
            _ => return Ok(()),
        };
        let mem = self.pick_memory(want);
        self.write_prism_config(mem)?;
        self.write_instance(&m, mem)
    }

    fn javaw_slash(&self) -> String {
        self.state.lock().unwrap().javaw.clone().map(|p| p.to_string_lossy().replace('\\', "/")).unwrap_or_default()
    }

    fn write_prism_config(&self, mem: u64) -> Result<(), String> {
        let cfg = self.prism_dir.join("prismlauncher.cfg");
        let mut ini = Ini::load(&cfg);
        ini.set_if_missing("Language", "ko");
        ini.set_if_missing("ApplicationTheme", "dark");
        ini.set_if_missing("IconTheme", "flat_white");
        ini.set("JavaPath", &self.javaw_slash());
        ini.set("AutomaticJavaDownload", "false");
        ini.set("AutomaticJavaSwitch", "false");
        ini.set("IgnoreJavaWizard", "true");
        ini.set("UserAskedAboutAutomaticJavaDownload", "true");
        ini.set_if_missing("LastHostname", &std::env::var("COMPUTERNAME").unwrap_or_default());
        ini.set("MaxMemAlloc", &mem.to_string());
        ini.set_if_missing("MinMemAlloc", "2048");
        ini.set("SelectedInstance", INSTANCE);
        ini.set("ShowConsole", "false");
        ini.set("AutoCloseConsole", "true");
        ini.set("ShowConsoleOnError", "true");
        ini.set("CloseAfterLaunch", "true");
        ini.set("QuitAfterGameStop", "true");
        ini.save(&cfg).map_err(|e| e.to_string())
    }

    fn write_instance(&self, m: &Value, mem: u64) -> Result<(), String> {
        fs::create_dir_all(&self.game_dir).map_err(|e| e.to_string())?;
        let cfg = self.instance_dir.join("instance.cfg");
        let settings = self.settings.lock().unwrap().clone();
        let mut ini = Ini::load(&cfg);
        ini.set_if_missing("ConfigVersion", "1.3");
        ini.set("InstanceType", "OneSix");
        ini.set("name", INSTANCE);
        ini.set_if_missing("iconKey", "default");
        ini.set("OverrideJavaLocation", "true");
        ini.set("AutomaticJava", "false");
        ini.set("JavaPath", &self.javaw_slash());
        ini.set("OverrideMemory", "true");
        ini.set("MaxMemAlloc", &mem.to_string());
        ini.set("MinMemAlloc", "2048");
        let server = s(m, "server");
        ini.set("JoinServerOnLaunch", if server.is_empty() || !settings.auto_join { "false" } else { "true" });
        ini.set("OverrideWindow", if settings.window == "default" { "false" } else { "true" });
        ini.set("LaunchMaximized", if settings.window == "max" { "true" } else { "false" });
        if let Some((w, h)) = settings.window.split_once('x') {
            ini.set("MinecraftWinWidth", w);
            ini.set("MinecraftWinHeight", h);
        }
        ini.set("JoinServerOnLaunchAddress", &server);
        ini.save(&cfg).map_err(|e| e.to_string())?;

        let info = self.info();
        let pack = self.instance_dir.join("mmc-pack.json");
        let want = format!(
            "{{\n    \"components\": [\n        {{\n            \"important\": true,\n            \"uid\": \"net.minecraft\",\n            \"version\": \"{}\"\n        }},\n        {{\n            \"uid\": \"net.neoforged\",\n            \"version\": \"{}\"\n        }}\n    ],\n    \"formatVersion\": 1\n}}\n",
            info.mc, info.neoforge
        );
        let rewrite = match fs::read_to_string(&pack) {
            Ok(cur) => !(cur.contains(&format!("\"{}\"", info.mc)) && cur.contains(&format!("\"{}\"", info.neoforge))),
            Err(_) => true,
        };
        if rewrite {
            fs::write(&pack, want).map_err(|e| e.to_string())?;
        }
        Ok(())
    }

    fn full_path(&self, rel: &str) -> PathBuf {
        self.game_dir.join(rel.replace('/', "\\"))
    }

    // ---------- 모드/설정 동기화
    fn sync_files(&self, m: &Value, full: bool) -> Result<(), String> {
        self.status("모드 확인 중");
        struct F {
            path: String,
            url: String,
            sha1: String,
            kind: String,
            size: u64,
        }
        let mut files = Vec::new();
        for d in m.get("files").and_then(|f| f.as_array()).ok_or("팩 정보가 잘못되었습니다. 서버 관리자에게 알려 주십시오.")? {
            if s(d, "side") == "server" {
                continue;
            }
            let path = s(d, "path");
            if path.contains("..") || Path::new(&path).is_absolute() {
                return Err(format!("팩 정보가 잘못되었습니다. 서버 관리자에게 알려 주십시오. ({})", path));
            }
            files.push(F {
                path,
                url: s(d, "url"),
                sha1: s(d, "sha1").to_lowercase(),
                kind: s(d, "kind"),
                size: d.get("size").and_then(|x| x.as_u64()).unwrap_or(0),
            });
        }
        let state_path = self.game_dir.join("cosmos-state.json");
        let mut state: Map<String, Value> = fs::read_to_string(&state_path)
            .ok()
            .and_then(|t| serde_json::from_str::<Value>(t.trim_start_matches('\u{feff}')).ok())
            .and_then(|v| v.as_object().cloned())
            .unwrap_or_default();

        let mut todo: Vec<usize> = Vec::new();
        for (i, f) in files.iter().enumerate() {
            let target = self.full_path(&f.path);
            let st = state.get(&f.path);
            let exists = target.exists();
            if f.kind == "config" && exists && st.map(|x| s(x, "sha1") == f.sha1).unwrap_or(false) && !full {
                continue;
            }
            if exists && !full {
                if let Some(x) = st {
                    if s(x, "sha1") == f.sha1 {
                        if let Ok(md) = fs::metadata(&target) {
                            let mt = md.modified().map(util::dotnet_ticks).unwrap_or(0).to_string();
                            let size_ok = x.get("size").and_then(|v| v.as_u64()) == Some(md.len());
                            if size_ok && s(x, "mtime") == mt {
                                continue;
                            }
                        }
                    }
                }
            }
            if exists && net::file_hash(Algo::Sha1, &target).map(|h| h == f.sha1).unwrap_or(false) {
                continue;
            }
            todo.push(i);
        }

        let wanted: HashSet<String> = files.iter().map(|f| f.path.to_lowercase()).collect();
        let keys: Vec<String> = state.keys().cloned().collect();
        for k in keys {
            if wanted.contains(&k.to_lowercase()) {
                continue;
            }
            if state.get(&k).map(|x| s(x, "kind") == "mod").unwrap_or(false) {
                let target = self.full_path(&k);
                if target.exists() && fs::remove_file(&target).is_ok() {
                    self.log(format!("팩에서 빠진 파일을 지웠습니다: {}", k));
                }
            }
            state.remove(&k);
        }

        if todo.is_empty() {
            self.log(format!("모든 파일이 최신입니다. ({}개)", files.len()));
        } else {
            let total: u64 = todo.iter().map(|i| files[*i].size).sum();
            self.log(format!("받을 파일은 {}개, {:.1}MB입니다.", todo.len(), total as f64 / 1048576.0));
            let done = AtomicI64::new(0);
            let count = AtomicUsize::new(0);
            let next = AtomicUsize::new(0);
            let errors: Mutex<Vec<(String, String)>> = Mutex::new(Vec::new());
            std::thread::scope(|scope| {
                for _ in 0..4 {
                    scope.spawn(|| loop {
                        let k = next.fetch_add(1, Ordering::SeqCst);
                        if k >= todo.len() {
                            break;
                        }
                        let f = &files[todo[k]];
                        let r = net::download(&f.url, &self.full_path(&f.path), &f.sha1, Algo::Sha1, &|n| {
                            let d = done.fetch_add(n, Ordering::SeqCst) + n;
                            if total > 0 {
                                self.progress(d as f64 / total as f64);
                            }
                        });
                        match r {
                            Ok(()) => {
                                let c = count.fetch_add(1, Ordering::SeqCst) + 1;
                                self.status(format!("파일 받는 중  {} / {}", c, todo.len()));
                                self.log(format!("받았습니다: {}", f.path));
                            }
                            Err(e) => errors.lock().unwrap().push((f.path.clone(), e.to_string())),
                        }
                    });
                }
            });
            let errors = errors.into_inner().unwrap();
            if !errors.is_empty() {
                for (p, e) in &errors {
                    self.log(format!("받지 못했습니다: {}: {}", p, e));
                }
                // a file that failed to download may still exist in its old form; recording it with the new sha1
                // would make the next start skip it, so only the files that did not fail are recorded
                let failed: HashSet<&str> = errors.iter().map(|(p, _)| p.as_str()).collect();
                self.save_state(&state_path, &mut state, &files.iter().filter(|f| !failed.contains(f.path.as_str())).map(|f| (f.path.clone(), f.sha1.clone(), f.kind.clone())).collect::<Vec<_>>());
                return Err(format!("{}개 파일을 받지 못했습니다.", errors.len()));
            }
        }
        self.save_state(&state_path, &mut state, &files.iter().map(|f| (f.path.clone(), f.sha1.clone(), f.kind.clone())).collect::<Vec<_>>());
        Ok(())
    }

    fn save_state(&self, path: &Path, state: &mut Map<String, Value>, files: &[(String, String, String)]) {
        for (p, sha, kind) in files {
            let target = self.full_path(p);
            let md = match fs::metadata(&target) {
                Ok(m) => m,
                Err(_) => continue,
            };
            let user_edited_config = kind == "config" && state.get(p).map(|x| s(x, "sha1") == *sha).unwrap_or(false);
            if user_edited_config {
                continue;
            }
            if kind == "mod" || net::file_hash(Algo::Sha1, &target).map(|h| h == *sha).unwrap_or(false) {
                let mut e = Map::new();
                e.insert("sha1".into(), Value::String(sha.clone()));
                e.insert("size".into(), Value::from(md.len()));
                e.insert("mtime".into(), Value::String(md.modified().map(util::dotnet_ticks).unwrap_or(0).to_string()));
                e.insert("kind".into(), Value::String(kind.clone()));
                state.insert(p.clone(), Value::Object(e));
            }
        }
        let _ = fs::write(path, serde_json::to_string(&Value::Object(state.clone())).unwrap_or_default());
    }

    // ---------- 계정
    pub fn account_name(&self) -> Option<String> {
        let t = fs::read_to_string(self.prism_dir.join("accounts.json")).ok()?;
        let v: Value = serde_json::from_str(t.trim_start_matches('\u{feff}')).ok()?;
        let list = v.get("accounts")?.as_array()?;
        let mut first = None;
        for a in list {
            let mut name = a.get("profile").map(|p| s(p, "name")).unwrap_or_default();
            if name.is_empty() {
                name = "Microsoft 계정".into();
            }
            if first.is_none() {
                first = Some(name.clone());
            }
            if a.get("active").and_then(|x| x.as_bool()).unwrap_or(false) {
                return Some(name);
            }
        }
        first
    }

    fn our_prism(&self) -> Vec<sys::Proc> {
        sys::processes(&["prismlauncher.exe"], &self.prism_dir)
    }

    fn our_game(&self) -> Vec<sys::Proc> {
        sys::processes(&["javaw.exe", "java.exe"], &self.home.join("java"))
    }

    pub fn game_running(&self) -> bool {
        !self.our_game().is_empty()
    }

    pub fn open_prism(&self, launch: bool) {
        let mut cmd = std::process::Command::new(self.prism_dir.join("prismlauncher.exe"));
        cmd.current_dir(&self.prism_dir);
        if launch {
            cmd.arg("--launch").arg(INSTANCE);
        }
        if let Err(e) = cmd.spawn() {
            self.log(format!("Prism Launcher를 열지 못했습니다: {}", e));
        }
    }

    fn close_prism(&self) {
        let pids: Vec<u32> = self.our_prism().iter().map(|p| p.pid).collect();
        if pids.is_empty() {
            return;
        }
        sys::close_windows(&pids);
        let start = Instant::now();
        while start.elapsed() < Duration::from_secs(5) && pids.iter().any(|p| sys::alive(*p)) {
            std::thread::sleep(Duration::from_millis(250));
        }
        for p in pids {
            if sys::alive(p) {
                sys::kill(p);
            }
        }
    }

    pub fn login_and_wait(&self) -> bool {
        self.open_prism(false);
        self.log("Prism 창에서 로그인을 기다리고 있습니다.");
        let start = Instant::now();
        while start.elapsed() < Duration::from_secs(20 * 60) {
            std::thread::sleep(Duration::from_millis(1500));
            if self.account_name().is_some() {
                std::thread::sleep(Duration::from_secs(2));
                self.close_prism();
                return true;
            }
            if start.elapsed() > Duration::from_secs(10) && self.our_prism().is_empty() {
                return self.account_name().is_some();
            }
        }
        false
    }

    pub fn launch_and_wait(&self) -> LaunchResult {
        if !self.our_prism().is_empty() && self.our_game().is_empty() {
            self.close_prism();
        }
        self.open_prism(true);
        self.log("게임 실행을 요청했습니다.");
        let start = Instant::now();
        let mut saw_prism = false;
        while start.elapsed() < Duration::from_secs(15 * 60) {
            std::thread::sleep(Duration::from_secs(1));
            let game: Vec<u32> = self.our_game().iter().map(|p| p.pid).collect();
            if !game.is_empty() {
                for (_, _, title) in sys::windows_of(&game) {
                    if title.starts_with("Minecraft") {
                        self.log(format!("게임 창을 확인했습니다: {}", title));
                        return LaunchResult::Started;
                    }
                }
            }
            let prism = !self.our_prism().is_empty();
            if prism {
                saw_prism = true;
            }
            if saw_prism && !prism && game.is_empty() {
                self.log(format!("Prism이 게임을 켜지 못하고 종료되었습니다. 게임 로그: {}", self.game_dir.join("logs").join("latest.log").display()));
                return LaunchResult::Failed;
            }
        }
        LaunchResult::Timeout
    }

    // ---------- 셰이더
    fn shader_dir(&self) -> PathBuf {
        self.game_dir.join("shaderpacks")
    }

    fn shader_files(&self) -> Vec<PathBuf> {
        let mut v: Vec<PathBuf> = fs::read_dir(self.shader_dir())
            .map(|rd| {
                rd.flatten()
                    .map(|e| e.path())
                    .filter(|p| {
                        let n = p.file_name().map(|n| n.to_string_lossy().to_string()).unwrap_or_default();
                        n.starts_with("ComplementaryReimagined") && n.ends_with(".zip")
                    })
                    .collect()
            })
            .unwrap_or_default();
        v.sort();
        v
    }

    pub fn has_shader_pack(&self) -> bool {
        !self.shader_files().is_empty()
    }

    pub fn download_shader_pack(&self) -> Result<(), String> {
        let mc = self.info().mc;
        let url = format!(
            "https://api.modrinth.com/v2/project/complementary-reimagined/version?loaders=%5B%22iris%22%5D&game_versions=%5B%22{}%22%5D",
            mc
        );
        let vs: Value = serde_json::from_str(&net::get_text(&url)?).map_err(|e| e.to_string())?;
        let v = vs.as_array().and_then(|a| a.first()).ok_or("맞는 셰이더 버전을 찾지 못했습니다.")?;
        let files = v.get("files").and_then(|f| f.as_array()).ok_or("맞는 셰이더 버전을 찾지 못했습니다.")?;
        let file = files.iter().find(|f| f.get("primary").and_then(|p| p.as_bool()).unwrap_or(false)).or(files.first()).ok_or("셰이더 정보가 없습니다. 서버 관리자에게 알려 주십시오.")?;
        let name = Path::new(&s(file, "filename")).file_name().map(|n| n.to_string_lossy().to_string()).unwrap_or_default();
        let sha1 = file.get("hashes").map(|h| s(h, "sha1")).unwrap_or_default();
        net::download(&s(file, "url"), &self.shader_dir().join(&name), &sha1, Algo::Sha1, &|_| {})?;
        self.log(format!("셰이더를 받았습니다: {}", name));
        Ok(())
    }

    /// Default Options only applies pack key defaults to keys missing from options.txt.
    /// For existing installs, drop the key lines that are still on the previous default (the mod's original
    /// default the first time, afterwards the previous pack layout) when the pack default for that key changed,
    /// so the next game start picks up the new layout. Keys the player chose themselves are kept.
    /// Runs once per keybindings.txt version (marker: cosmos-keys.txt, previous layout: cosmos-keys-prev.txt).
    fn migrate_keys(&self) {
        let defaults_path = self.game_dir.join("config").join("defaultoptions").join("keybindings.txt");
        let originals_path = self.game_dir.join("cosmos").join("original-keys.txt");
        let options_path = self.game_dir.join("options.txt");
        let marker_path = self.game_dir.join("cosmos-keys.txt");
        let prev_path = self.game_dir.join("cosmos-keys-prev.txt");
        let Ok(defaults_text) = fs::read_to_string(&defaults_path) else { return };
        let version = net::bytes_hash(Algo::Sha1, defaults_text.as_bytes());
        if fs::read_to_string(&marker_path).map(|t| t.trim() == version).unwrap_or(false) {
            return;
        }
        let parse = |text: &str| -> HashMap<String, String> {
            text.lines()
                .filter_map(|l| l.trim().strip_prefix("key_"))
                .filter_map(|l| l.split_once(':'))
                .map(|(k, v)| (k.to_string(), v.trim().to_string()))
                .collect()
        };
        let new_defaults = parse(&defaults_text);
        // what the player's untouched keys look like right now
        let baseline = match fs::read_to_string(&prev_path) {
            Ok(prev) => parse(&prev),
            Err(_) => match fs::read_to_string(&originals_path) {
                Ok(orig) => parse(&orig),
                Err(_) => return,
            },
        };
        if options_path.exists() {
            let Ok(options) = fs::read_to_string(&options_path) else {
                self.log("단축키 정리를 하지 못했습니다. options.txt 를 읽을 수 없습니다.");
                return;
            };
            let crlf = options.contains("\r\n");
            let mut removed = 0;
            let kept: Vec<&str> = options
                .lines()
                .filter(|line| {
                    let Some((name, value)) = line.strip_prefix("key_").and_then(|l| l.split_once(':')) else { return true };
                    match (baseline.get(name), new_defaults.get(name)) {
                        (Some(old), Some(new)) if old != new && value.trim() == old => {
                            removed += 1;
                            false
                        }
                        _ => true,
                    }
                })
                .collect();
            if removed > 0 {
                let nl = if crlf { "\r\n" } else { "\n" };
                // write to a temp file and swap, so an interruption can't leave a truncated options.txt
                let tmp = self.game_dir.join("options.txt.cosmos-tmp");
                if fs::write(&tmp, kept.join(nl) + nl).and_then(|_| fs::rename(&tmp, &options_path)).is_err() {
                    let _ = fs::remove_file(&tmp);
                    self.log("단축키 정리를 하지 못했습니다. options.txt 를 쓸 수 없습니다.");
                    return;
                }
                self.log(format!("단축키 {}개를 팩 배치로 정리했습니다. 직접 바꾼 키는 그대로 둡니다.", removed));
            }
        }
        let _ = fs::write(&prev_path, &defaults_text);
        let _ = fs::write(&marker_path, version);
    }

    pub fn apply_shaders(&self) {
        let cfg_dir = self.game_dir.join("config");
        let _ = fs::create_dir_all(&cfg_dir);
        let path = cfg_dir.join("iris.properties");
        let mut lines: Vec<String> = fs::read_to_string(&path).map(|t| t.lines().map(|l| l.to_string()).collect()).unwrap_or_default();
        let shaders = self.settings.lock().unwrap().shaders;
        let mut set = |k: &str, v: &str| {
            let line = format!("{}={}", k, v);
            match lines.iter().position(|l| l.starts_with(&format!("{}=", k))) {
                Some(i) => lines[i] = line,
                None => lines.push(line),
            }
        };
        set("enableShaders", if shaders { "true" } else { "false" });
        if shaders {
            if let Some(last) = self.shader_files().last() {
                set("shaderPack", &last.file_name().unwrap().to_string_lossy());
            }
        }
        let _ = fs::write(&path, lines.join("\r\n") + "\r\n");
        self.log(if shaders { "셰이더를 켰습니다." } else { "셰이더를 껐습니다." });
    }

    /// Packs the launcher, Prism, game and crash logs into one zip on the desktop so a friend can send it as a file.
    /// Login tokens and the Windows user name are masked.
    pub fn save_log_bundle(&self) -> Result<PathBuf, String> {
        use zip::write::SimpleFileOptions;
        let now = chrono_like_now();
        let stamp: String = now.chars().filter(|c| c.is_ascii_digit()).collect();
        let dir = dirs::desktop_dir().filter(|d| d.is_dir()).unwrap_or_else(|| self.home.clone());
        let out = dir.join(format!("cosmos-log-{}-{}.zip", &stamp[..8], &stamp[8..12]));

        let newest = |d: PathBuf, pick: &dyn Fn(&str) -> bool, n: usize| -> Vec<PathBuf> {
            let mut v: Vec<(std::time::SystemTime, PathBuf)> = fs::read_dir(d)
                .map(|rd| {
                    rd.flatten()
                        .filter(|e| pick(&e.file_name().to_string_lossy().to_lowercase()))
                        .filter_map(|e| Some((e.metadata().ok()?.modified().ok()?, e.path())))
                        .collect()
                })
                .unwrap_or_default();
            v.sort_by(|a, b| b.0.cmp(&a.0));
            v.into_iter().take(n).map(|x| x.1).collect()
        };
        let logs = self.game_dir.join("logs");
        let mut files: Vec<(String, PathBuf)> = vec![
            ("cosmos.log".into(), self.home.join("cosmos.log")),
            ("game/latest.log".into(), logs.join("latest.log")),
            ("game/debug.log".into(), logs.join("debug.log")),
        ];
        // Prism keeps the game's console output too, including errors from before latest.log starts
        for p in newest(self.prism_dir.join("logs"), &|n| n.starts_with("prismlauncher-") && n.ends_with(".log") && !n.contains("updater"), 2) {
            files.push((format!("prism/{}", p.file_name().unwrap_or_default().to_string_lossy()), p));
        }
        for p in newest(self.game_dir.join("crash-reports"), &|n| n.ends_with(".txt"), 3) {
            files.push((format!("crash-reports/{}", p.file_name().unwrap_or_default().to_string_lossy()), p));
        }
        for p in newest(self.game_dir.clone(), &|n| n.starts_with("hs_err_pid") && n.ends_with(".log"), 2) {
            files.push((format!("game/{}", p.file_name().unwrap_or_default().to_string_lossy()), p));
        }

        let user = dirs::home_dir().and_then(|h| h.file_name().map(|n| n.to_string_lossy().to_string())).unwrap_or_default();
        let info = {
            let st = self.state.lock().unwrap();
            let set = self.settings.lock().unwrap();
            format!(
                "저장 시각: {}\r\n런처: {}\r\n팩: {}\r\nPC 메모리: {}GB, 지금 남은 메모리: {}GB\r\n메모리 설정: {}\r\n셰이더: {}\r\n게임 실행 중: {}\r\n",
                now,
                util::ver_str(util::own_version()),
                st.info.pack_version,
                self.ram_mb / 1024,
                sys::available_ram_mb() / 1024,
                if set.memory_gb > 0 { format!("{}GB (직접 설정)", set.memory_gb) } else { "자동".into() },
                if set.shaders { "켬" } else { "끔" },
                if self.game_running() { "예" } else { "아니오" },
            )
        };

        // PC and game settings, so rendering problems can be told apart without asking the friend for them
        let system = mask_private(&format!("[PC]\r\n{}\r\n[게임 설정]\r\n{}", sys::hardware_report(), self.game_settings_report()), &user);

        let tmp = out.with_extension("zip.part");
        let f = fs::File::create(&tmp).map_err(|e| format!("파일을 만들지 못했습니다: {}", e))?;
        let mut z = zip::ZipWriter::new(f);
        let opt = SimpleFileOptions::default().compression_method(zip::CompressionMethod::Deflated);
        z.start_file("info.txt", opt).map_err(|e| e.to_string())?;
        z.write_all(info.as_bytes()).map_err(|e| e.to_string())?;
        z.start_file("system.txt", opt).map_err(|e| e.to_string())?;
        z.write_all(system.as_bytes()).map_err(|e| e.to_string())?;
        let mut added = 0;
        for (name, path) in files {
            // the game may be writing these right now; read what is there
            let bytes = match fs::read(&path) {
                Ok(b) => b,
                Err(_) => continue,
            };
            let text = mask_private(&String::from_utf8_lossy(&bytes), &user);
            z.start_file(name, opt).map_err(|e| e.to_string())?;
            z.write_all(text.as_bytes()).map_err(|e| e.to_string())?;
            added += 1;
        }
        z.finish().map_err(|e| e.to_string())?;
        fs::rename(&tmp, &out).map_err(|e| e.to_string())?;
        self.log(format!("로그 {}개를 묶어 저장했습니다: {}", added, mask_private(&out.display().to_string(), &user)));
        Ok(out)
    }

    /// Render-related settings: options.txt, Iris shader state, Sodium options, the instance's memory and JVM arguments.
    fn game_settings_report(&self) -> String {
        let mut out = String::new();
        const KEYS: [&str; 12] = [
            "renderDistance", "simulationDistance", "graphicsMode", "maxFps", "enableVsync", "fullscreen", "guiScale",
            "mipmapLevels", "biomeBlendRadius", "entityDistanceScaling", "renderClouds", "prioritizeChunkUpdates",
        ];
        match fs::read_to_string(self.game_dir.join("options.txt")) {
            Ok(t) => {
                for line in t.lines() {
                    if let Some((k, _)) = line.split_once(':') {
                        if KEYS.contains(&k) {
                            out.push_str(&format!("options.txt {}\r\n", line.trim()));
                        }
                    }
                }
            }
            Err(_) => out.push_str("options.txt 없음\r\n"),
        }
        match fs::read_to_string(self.game_dir.join("config").join("iris.properties")) {
            Ok(t) => {
                for line in t.lines().filter(|l| l.starts_with("enableShaders") || l.starts_with("shaderPack")) {
                    out.push_str(&format!("iris {}\r\n", line.trim()));
                }
            }
            Err(_) => out.push_str("iris.properties 없음\r\n"),
        }
        if let Ok(t) = fs::read_to_string(self.game_dir.join("config").join("sodium-options.json")) {
            out.push_str("sodium-options.json:\r\n");
            out.push_str(&t.replace("\r\n", "\n").replace('\n', "\r\n"));
            out.push_str("\r\n");
        }
        if let Some(inst) = self.game_dir.parent() {
            if let Ok(t) = fs::read_to_string(inst.join("instance.cfg")) {
                for line in t.lines().filter(|l| l.starts_with("MaxMemAlloc") || l.starts_with("MinMemAlloc") || l.starts_with("JvmArgs") || l.starts_with("JavaPath")) {
                    out.push_str(&format!("instance.cfg {}\r\n", line.trim()));
                }
            }
        }
        if let Ok(rd) = fs::read_dir(self.game_dir.join("shaderpacks")) {
            let names: Vec<String> = rd.flatten().map(|e| e.file_name().to_string_lossy().to_string()).collect();
            out.push_str(&format!("shaderpacks: {}\r\n", if names.is_empty() { "없음".into() } else { names.join(", ") }));
        }
        out
    }

    pub fn log_text(&self) -> String {
        self.shared.lock().unwrap().log.join("\r\n")
    }

    pub fn log_file_text(&self) -> String {
        fs::read_to_string(self.home.join("cosmos.log")).unwrap_or_default()
    }

    #[allow(dead_code)]
    pub fn state_snapshot(&self) -> HashMap<&'static str, String> {
        let st = self.state.lock().unwrap();
        let mut m = HashMap::new();
        m.insert("synced", st.synced_stamp.clone());
        m
    }
}

pub fn same_path(a: &Path, b: &Path) -> bool {
    let ca = fs::canonicalize(a).unwrap_or_else(|_| a.to_path_buf());
    let cb = fs::canonicalize(b).unwrap_or_else(|_| b.to_path_buf());
    ca.to_string_lossy().to_lowercase() == cb.to_string_lossy().to_lowercase()
}

/// Hides login tokens and the Windows user folder name before logs leave the PC.
pub fn mask_private(s: &str, user: &str) -> String {
    let mut out = s.to_string();
    for key in ["accessToken", "access_token", "refresh_token", "Bearer"] {
        let mut res = String::with_capacity(out.len());
        let mut rest = out.as_str();
        while let Some(i) = rest.find(key) {
            let (head, tail) = rest.split_at(i + key.len());
            res.push_str(head);
            let sep = tail.char_indices().find(|(_, c)| !matches!(c, ',' | ' ' | '=' | ':' | '"')).map(|(j, _)| j).unwrap_or(tail.len());
            res.push_str(&tail[..sep]);
            let val = &tail[sep..];
            let end = val.char_indices().find(|(_, c)| matches!(c, ',' | ' ' | ']' | '"' | '\r' | '\n' | '&' | ')')).map(|(j, _)| j).unwrap_or(val.len());
            if end > 0 {
                res.push_str("<가림>");
            }
            rest = &val[end..];
        }
        res.push_str(rest);
        out = res;
    }
    if user.chars().count() >= 2 {
        for sep in ["\\\\Users\\\\", "\\Users\\", "/Users/"] {
            out = replace_ascii_ci(&out, &format!("{}{}", sep, user), &format!("{}<사용자>", sep));
        }
    }
    out
}

fn replace_ascii_ci(hay: &str, needle: &str, with: &str) -> String {
    // ASCII lowercasing keeps byte offsets, so indices found in the lowered copy are valid in the original
    let lh = hay.to_ascii_lowercase();
    let ln = needle.to_ascii_lowercase();
    let mut res = String::with_capacity(hay.len());
    let mut last = 0;
    let mut from = 0;
    while let Some(i) = lh[from..].find(&ln) {
        let at = from + i;
        res.push_str(&hay[last..at]);
        res.push_str(with);
        last = at + ln.len();
        from = last;
    }
    res.push_str(&hay[last..]);
    res
}

pub fn chrono_like_now() -> String {
    use windows_sys::Win32::Foundation::SYSTEMTIME;
    let mut st: SYSTEMTIME = unsafe { std::mem::zeroed() };
    unsafe { windows_sys::Win32::System::SystemInformation::GetLocalTime(&mut st) };
    format!("{:04}-{:02}-{:02} {:02}:{:02}:{:02}", st.wYear, st.wMonth, st.wDay, st.wHour, st.wMinute, st.wSecond)
}

#[cfg(test)]
mod log_bundle_tests {
    use super::*;

    #[test]
    fn masks_tokens_and_user() {
        let s = r#"args [--username, Steve, --accessToken, eyJabc.def-123, --uuid, x] Bearer abc123 C:\Users\Minsung\AppData c:/users/minsung/x "C:\\Users\\Minsung\\y""#;
        let m = mask_private(s, "Minsung");
        assert!(!m.contains("eyJabc"), "{}", m);
        assert!(!m.contains("abc123"), "{}", m);
        assert!(!m.to_lowercase().contains("minsung"), "{}", m);
        assert!(m.contains("--username, Steve"), "{}", m);
        assert!(m.contains("--uuid, x"), "{}", m);
    }

    #[test]
    fn bundle_collects_files() {
        let home = std::env::temp_dir().join("cosmos-bundle-test");
        let _ = fs::remove_dir_all(&home);
        let g = home.join("prism").join("instances").join(INSTANCE).join("minecraft");
        fs::create_dir_all(g.join("logs")).unwrap();
        fs::create_dir_all(g.join("crash-reports")).unwrap();
        fs::create_dir_all(home.join("prism").join("logs")).unwrap();
        let user = dirs::home_dir().unwrap().file_name().unwrap().to_string_lossy().to_string();
        fs::write(home.join("cosmos.log"), "launcher line\n").unwrap();
        fs::write(g.join("logs").join("latest.log"), format!(r"path C:\Users\{}\x accessToken, SECRET123", user)).unwrap();
        fs::write(g.join("crash-reports").join("crash-1.txt"), "crash body\n").unwrap();
        fs::write(home.join("prism").join("logs").join("PrismLauncher-0.log"), "Exiting with ERROR\n").unwrap();
        fs::write(home.join("prism").join("logs").join("PrismLauncherUpdater-CheckOnly-0.log"), "skip me\n").unwrap();
        fs::write(g.join("options.txt"), "version:3955\nrenderDistance:12\ngraphicsMode:1\nlang:ko_kr\n").unwrap();
        fs::create_dir_all(g.join("config")).unwrap();
        fs::write(g.join("config").join("iris.properties"), "enableShaders=true\nshaderPack=ComplementaryReimagined.zip\n").unwrap();
        let core = Core::new(home.clone(), "http://127.0.0.1:9/none.json".into());
        let out = core.save_log_bundle().unwrap();
        let mut z = zip::ZipArchive::new(fs::File::open(&out).unwrap()).unwrap();
        let mut names: Vec<String> = (0..z.len()).map(|i| z.by_index(i).unwrap().name().to_string()).collect();
        names.sort();
        let mut latest = String::new();
        std::io::Read::read_to_string(&mut z.by_name("game/latest.log").unwrap(), &mut latest).unwrap();
        let mut info = String::new();
        std::io::Read::read_to_string(&mut z.by_name("info.txt").unwrap(), &mut info).unwrap();
        let mut system = String::new();
        std::io::Read::read_to_string(&mut z.by_name("system.txt").unwrap(), &mut system).unwrap();
        println!("{}\n{:?}\n{}\n{}\n{}", out.display(), names, latest, info, system);
        fs::remove_file(&out).unwrap();
        assert_eq!(names, vec!["cosmos.log", "crash-reports/crash-1.txt", "game/latest.log", "info.txt", "prism/PrismLauncher-0.log", "system.txt"]);
        assert!(!latest.contains("SECRET123") && !latest.contains(&user));
        assert!(system.contains("그래픽: ") && system.contains("CPU: ") && system.contains("OS: "), "{}", system);
        assert!(system.contains("options.txt renderDistance:12") && system.contains("iris enableShaders=true"), "{}", system);
        assert!(!system.contains("lang:ko_kr") && !system.contains(&user), "{}", system);
        let _ = fs::remove_dir_all(&home);
    }
}
