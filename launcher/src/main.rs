#![windows_subsystem = "windows"]

mod core;
mod net;
mod sys;
mod ui;
mod util;

use std::path::PathBuf;

pub const DEFAULT_MANIFEST: &str = "https://raw.githubusercontent.com/Mirinae-1220/cosmos-modpack/main/manifest.json";

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let mut manifest = std::env::var("COSMOS_MANIFEST").unwrap_or_default();
    let mut home = std::env::var("COSMOS_HOME").unwrap_or_default();
    let mut no_install = std::env::var("COSMOS_NO_SELF_INSTALL").map(|v| v == "1").unwrap_or(false);
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--manifest" if i + 1 < args.len() => {
                manifest = args[i + 1].clone();
                i += 1;
            }
            "--home" if i + 1 < args.len() => {
                home = args[i + 1].clone();
                i += 1;
            }
            "--no-self-install" => no_install = true,
            _ => {}
        }
        i += 1;
    }
    if manifest.is_empty() {
        manifest = DEFAULT_MANIFEST.to_string();
    }
    let home = if home.is_empty() { dirs::data_local_dir().unwrap_or_else(|| PathBuf::from(".")).join("cosmos") } else { PathBuf::from(home) };

    if !no_install {
        let installed = home.join("cosmos.exe");
        let me = std::env::current_exe().unwrap_or_default();
        if installed.exists() && !core::same_path(&installed, &me) && sys::file_version(&installed) > sys::file_version(&me) {
            if std::process::Command::new(&installed).args(&args).spawn().is_ok() {
                return;
            }
        }
    }

    // One launcher per install folder. Two windows syncing the same folder at once can corrupt mod files.
    // The lock is taken after the hand-off above, so a copy that just started the installed launcher never holds it.
    let key = {
        use sha1::Digest;
        let h = sha1::Sha1::digest(home.to_string_lossy().to_lowercase().as_bytes());
        hex::encode(h)[..16].to_string()
    };
    if !sys::single_instance(&key, 3000) {
        if !sys::focus_other_launcher("COSMOS") {
            sys::message_info("COSMOS", "COSMOS 런처가 이미 켜져 있습니다. 작업 표시줄에서 COSMOS 창을 찾아 주십시오.");
        }
        return;
    }

    let core = core::Core::new(home, manifest);
    ui::run(core.clone(), no_install);
    if core.swap_on_exit.load(std::sync::atomic::Ordering::SeqCst) {
        core.swap_after_exit();
    }
}
