use crate::core::{self, Core, LaunchResult, Settings, UpdateInfo};
use crate::net::{self, Ping};
use crate::sys;
use crate::util;
use eframe::egui::{
    self, epaint, pos2, vec2, Align2, Color32, CursorIcon, FontFamily, FontId, Id, LayerId, Order, Pos2, Rect, Sense, Shape, Stroke, Ui,
};
use std::io::Read;
use std::sync::atomic::Ordering;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

const BG_A: Color32 = Color32::from_rgb(0xDE, 0xD4, 0xF7);
const BG_B: Color32 = Color32::from_rgb(0xC8, 0xDA, 0xFB);
const INK: Color32 = Color32::from_rgb(0x18, 0x18, 0x1B);
const MUTED: Color32 = Color32::from_rgb(0x52, 0x52, 0x5B);
const HAIR: Color32 = Color32::from_rgb(0xE4, 0xE4, 0xE7);
const PAPER: Color32 = Color32::WHITE;
const GREEN: Color32 = Color32::from_rgb(0x16, 0xA3, 0x4A);
const RED: Color32 = Color32::from_rgb(0xEF, 0x44, 0x44);
const DISABLED: Color32 = Color32::from_rgb(0xA1, 0xA1, 0xAA);
const HOVER_DARK: Color32 = Color32::from_rgb(0x3F, 0x3F, 0x46);
const HOVER_LIGHT: Color32 = Color32::from_rgb(0xF4, 0xF4, 0xF5);

const W: f32 = 880.0;
const H: f32 = 482.0;

static REGULAR_GZ: &[u8] = include_bytes!("../assets/Pretendard-Regular.ttf.gz");
static BOLD_GZ: &[u8] = include_bytes!("../assets/Pretendard-Bold.ttf.gz");
static ICON_PNG: &[u8] = include_bytes!("../assets/icon.png");

const WIN_KEYS: [&str; 5] = ["default", "1280x720", "1600x900", "1920x1080", "max"];
const WIN_NAMES: [&str; 5] = ["기본 (854×480)", "1280×720", "1600×900", "1920×1080", "최대화"];

#[derive(Default)]
struct UiState {
    busy: bool,
    ready: bool,
    pinging: bool,
    ping: Option<Ping>,
    pending: Option<UpdateInfo>,
    checking: bool,
    game_running: bool,
    game_checking: bool,
    request_close: bool,
}

struct SettingsDraft {
    mem: usize,
    win: usize,
    auto_join: bool,
    shaders: bool,
    max_gb: u64,
}

struct App {
    core: Arc<Core>,
    no_install: bool,
    st: Arc<Mutex<UiState>>,
    started: bool,
    closing_ok: bool,
    last_ping: Instant,
    last_update: Instant,
    last_game: Instant,
    t0: Instant,
    settings: Option<SettingsDraft>,
    log_open: bool,
    log_copied: bool,
}

fn gunzip(b: &[u8]) -> Vec<u8> {
    let mut out = Vec::new();
    flate2::read::GzDecoder::new(b).read_to_end(&mut out).unwrap_or_default();
    out
}

fn setup_fonts(ctx: &egui::Context) {
    let mut fonts = egui::FontDefinitions::default();
    fonts.font_data.insert("cosmos".into(), egui::FontData::from_owned(gunzip(REGULAR_GZ)));
    fonts.font_data.insert("cosmos-bold".into(), egui::FontData::from_owned(gunzip(BOLD_GZ)));
    let mono = ["CascadiaMono.ttf", "consola.ttf"].iter().find_map(|f| std::fs::read(format!("C:\\Windows\\Fonts\\{}", f)).ok());
    let mono_bold = ["consolab.ttf"].iter().find_map(|f| std::fs::read(format!("C:\\Windows\\Fonts\\{}", f)).ok());
    let mut mono_list = Vec::new();
    if let Some(m) = mono {
        fonts.font_data.insert("mono".into(), egui::FontData::from_owned(m));
        mono_list.push("mono".to_string());
    }
    let mut mono_bold_list = Vec::new();
    if let Some(m) = mono_bold {
        fonts.font_data.insert("mono-bold".into(), egui::FontData::from_owned(m));
        mono_bold_list.push("mono-bold".to_string());
    }
    let prop = fonts.families.get(&FontFamily::Proportional).cloned().unwrap_or_default();
    let mut p = vec!["cosmos".to_string()];
    p.extend(prop.clone());
    fonts.families.insert(FontFamily::Proportional, p);
    let mut b = vec!["cosmos-bold".to_string(), "cosmos".to_string()];
    b.extend(prop.clone());
    fonts.families.insert(FontFamily::Name("bold".into()), b);
    let mut m = mono_list.clone();
    m.push("cosmos".into());
    m.extend(prop.clone());
    fonts.families.insert(FontFamily::Monospace, m.clone());
    let mut mb = mono_bold_list;
    mb.extend(mono_list);
    mb.push("cosmos-bold".into());
    mb.extend(prop);
    fonts.families.insert(FontFamily::Name("mono-bold".into()), mb);
    ctx.set_fonts(fonts);
}

fn f(size: f32) -> FontId {
    FontId::new(size, FontFamily::Proportional)
}
fn fb(size: f32) -> FontId {
    FontId::new(size, FontFamily::Name("bold".into()))
}
fn m(size: f32) -> FontId {
    FontId::new(size, FontFamily::Monospace)
}
fn mb(size: f32) -> FontId {
    FontId::new(size, FontFamily::Name("mono-bold".into()))
}

pub fn run(core: Arc<Core>, no_install: bool) {
    let icon = image::load_from_memory(ICON_PNG).ok().map(|img| {
        let rgba = img.to_rgba8();
        let (w, h) = rgba.dimensions();
        egui::IconData { rgba: rgba.into_raw(), width: w, height: h }
    });
    let mut vp = egui::ViewportBuilder::default()
        .with_inner_size([W, H])
        .with_resizable(false)
        .with_maximize_button(false)
        .with_title("COSMOS");
    if let Some(i) = icon {
        vp = vp.with_icon(Arc::new(i));
    }
    let options = eframe::NativeOptions { viewport: vp, centered: true, ..Default::default() };
    let _ = eframe::run_native(
        "COSMOS",
        options,
        Box::new(move |cc| {
            setup_fonts(&cc.egui_ctx);
            let mut style = (*cc.egui_ctx.style()).clone();
            style.visuals = egui::Visuals::light();
            style.visuals.widgets.inactive.rounding = egui::Rounding::ZERO;
            style.visuals.widgets.hovered.rounding = egui::Rounding::ZERO;
            style.visuals.widgets.active.rounding = egui::Rounding::ZERO;
            style.visuals.widgets.noninteractive.fg_stroke = Stroke::new(1.0, INK);
            style.visuals.widgets.inactive.fg_stroke = Stroke::new(1.0, INK);
            style.visuals.widgets.inactive.bg_stroke = Stroke::new(1.0, INK);
            for w in [&mut style.visuals.widgets.inactive, &mut style.visuals.widgets.hovered, &mut style.visuals.widgets.active, &mut style.visuals.widgets.open] {
                w.bg_stroke = Stroke::new(1.0, INK);
                w.fg_stroke = Stroke::new(1.0, INK);
                w.rounding = egui::Rounding::ZERO;
                w.expansion = 0.0;
            }
            style.visuals.widgets.inactive.weak_bg_fill = PAPER;
            style.visuals.widgets.inactive.bg_fill = PAPER;
            style.visuals.widgets.hovered.weak_bg_fill = HOVER_LIGHT;
            style.visuals.widgets.hovered.bg_fill = HOVER_LIGHT;
            style.visuals.widgets.active.weak_bg_fill = HAIR;
            style.visuals.widgets.active.bg_fill = HAIR;
            style.visuals.widgets.open.weak_bg_fill = PAPER;
            style.visuals.window_fill = PAPER;
            style.visuals.panel_fill = PAPER;
            style.visuals.extreme_bg_color = PAPER;
            style.visuals.window_stroke = Stroke::new(1.0, INK);
            style.visuals.selection.bg_fill = INK;
            style.visuals.selection.stroke = Stroke::new(1.0, PAPER);
            style.text_styles.insert(egui::TextStyle::Body, f(14.0));
            style.text_styles.insert(egui::TextStyle::Button, f(14.0));
            style.text_styles.insert(egui::TextStyle::Monospace, m(12.5));
            style.spacing.item_spacing = vec2(8.0, 10.0);
            style.spacing.button_padding = vec2(12.0, 6.0);
            style.spacing.interact_size.y = 28.0;
            cc.egui_ctx.set_style(style);
            let now = Instant::now();
            Ok(Box::new(App {
                core,
                no_install,
                st: Arc::new(Mutex::new(UiState::default())),
                started: false,
                closing_ok: false,
                last_ping: now,
                last_update: now,
                last_game: now,
                t0: now,
                settings: None,
                log_open: false,
                log_copied: false,
            }))
        }),
    );
}

// ---------------- 그리기 도구
fn star_shape(c: Pos2, r: f32, color: Color32) -> Vec<Shape> {
    let k = r * 0.22;
    let pts = [
        (pos2(c.x, c.y - r), pos2(c.x + k, c.y - k), pos2(c.x + r, c.y)),
        (pos2(c.x + r, c.y), pos2(c.x + k, c.y + k), pos2(c.x, c.y + r)),
        (pos2(c.x, c.y + r), pos2(c.x - k, c.y + k), pos2(c.x - r, c.y)),
        (pos2(c.x - r, c.y), pos2(c.x - k, c.y - k), pos2(c.x, c.y - r)),
    ];
    let mut outline = Vec::new();
    for (a, ctl, b) in pts {
        for i in 0..8 {
            let t = i as f32 / 8.0;
            let x = (1.0 - t) * (1.0 - t) * a.x + 2.0 * (1.0 - t) * t * ctl.x + t * t * b.x;
            let y = (1.0 - t) * (1.0 - t) * a.y + 2.0 * (1.0 - t) * t * ctl.y + t * t * b.y;
            outline.push(pos2(x, y));
        }
    }
    let mut mesh = epaint::Mesh::default();
    mesh.colored_vertex(c, color);
    for p in &outline {
        mesh.colored_vertex(*p, color);
    }
    let n = outline.len() as u32;
    for i in 0..n {
        mesh.add_triangle(0, 1 + i, 1 + (i + 1) % n);
    }
    vec![Shape::mesh(mesh), Shape::closed_line(outline, Stroke::new(0.6, color))]
}

fn moon(p: &egui::Painter, r: Rect) {
    let u = r.width() / 1024.0;
    let x = |v: f32| r.min.x + (v - 9.0) * u;
    let y = |v: f32| r.min.y + (v - 15.0) * u;
    p.rect_filled(r, 0.0, Color32::BLACK);
    p.circle_filled(pos2(x(472.0), y(532.0)), 250.0 * u, Color32::WHITE);
    p.circle_filled(pos2(x(632.0), y(442.0)), 240.0 * u, Color32::BLACK);
    for s in star_shape(pos2(x(712.0), y(362.0)), 92.0 * u, Color32::WHITE) {
        p.add(s);
    }
    for s in star_shape(pos2(x(777.0), y(582.0)), 44.0 * u, Color32::WHITE) {
        p.add(s);
    }
}

fn text(p: &egui::Painter, pos: Pos2, s: &str, font: FontId, color: Color32) -> Rect {
    p.text(pos, Align2::LEFT_TOP, s, font, color)
}

fn text_line(p: &egui::Painter, pos: Pos2, s: &str, font: FontId, color: Color32, width: f32) {
    let mut job = egui::text::LayoutJob::single_section(s.to_string(), egui::TextFormat::simple(font, color));
    job.wrap = egui::text::TextWrapping { max_width: width, max_rows: 1, break_anywhere: true, overflow_character: Some('…') };
    let g = p.layout_job(job);
    p.galley(pos, g, color);
}

fn wrap_words(p: &egui::Painter, s: &str, font: &FontId, width: f32) -> Vec<String> {
    let mut out = Vec::new();
    for para in s.replace('\r', "").split('\n') {
        let mut line = String::new();
        for word in para.split(' ') {
            let next = if line.is_empty() { word.to_string() } else { format!("{} {}", line, word) };
            let w = p.layout_no_wrap(next.clone(), font.clone(), INK).size().x;
            if !line.is_empty() && w > width {
                out.push(line);
                line = word.to_string();
            } else {
                line = next;
            }
        }
        out.push(line);
    }
    out
}

fn spaced(s: &str) -> String {
    s.chars().map(|c| c.to_string()).collect::<Vec<_>>().join("\u{200A}")
}

fn window_frame(p: &egui::Painter, r: Rect, label: &str, dark: bool) -> Rect {
    p.rect_filled(r.translate(vec2(5.0, 5.0)), 0.0, INK);
    p.rect_filled(r, 0.0, PAPER);
    p.rect_stroke(r, 0.0, Stroke::new(1.0, INK));
    let th = 22.0;
    let bar = Rect::from_min_size(r.min, vec2(r.width(), th));
    p.line_segment([pos2(bar.min.x, bar.max.y), pos2(bar.max.x, bar.max.y)], Stroke::new(1.0, INK));
    let lab_text = spaced(label);
    let galley = p.layout_no_wrap(lab_text, mb(11.0), INK);
    let lw = galley.size().x + 22.0;
    let lx = r.min.x + (r.width() - lw) / 2.0;
    let lab = Rect::from_min_size(pos2(lx, bar.min.y + 3.0), vec2(lw, th - 6.0));
    for i in 0..4 {
        let yy = bar.min.y + 6.5 + i as f32 * 3.0;
        p.line_segment([pos2(bar.min.x + 22.0, yy), pos2(lab.min.x - 6.0, yy)], Stroke::new(1.0, INK));
        p.line_segment([pos2(lab.max.x + 6.0, yy), pos2(bar.max.x - 22.0, yy)], Stroke::new(1.0, INK));
    }
    p.rect_stroke(Rect::from_min_size(pos2(bar.min.x + 6.0, bar.min.y + 6.0), vec2(10.0, 10.0)), 0.0, Stroke::new(1.0, INK));
    p.rect_stroke(Rect::from_min_size(pos2(bar.max.x - 16.0, bar.min.y + 6.0), vec2(10.0, 10.0)), 0.0, Stroke::new(1.0, INK));
    if dark {
        p.rect_filled(lab, 0.0, INK);
    } else {
        p.rect_filled(lab, 0.0, PAPER);
        p.rect_stroke(lab, 0.0, Stroke::new(1.0, INK));
    }
    p.text(lab.center(), Align2::CENTER_CENTER, spaced(label), mb(11.0), if dark { PAPER } else { INK });
    Rect::from_min_max(pos2(r.min.x + 18.0, bar.max.y + 14.0), pos2(r.max.x - 18.0, r.max.y - 14.0))
}

fn retro_button(ui: &mut Ui, id: &str, face: Rect, label: &str, font: FontId, primary: bool, enabled: bool, shadow: f32, backdrop: Option<Color32>) -> bool {
    let full = Rect::from_min_max(face.min, face.max + vec2(shadow, shadow));
    let resp = ui.interact(full, Id::new(id), if enabled { Sense::click() } else { Sense::hover() });
    let p = ui.painter();
    if let Some(b) = backdrop {
        p.rect_filled(full, 0.0, b);
    }
    let down = enabled && resp.is_pointer_button_down_on();
    let hover = enabled && resp.hovered();
    let off = if down { shadow } else { 0.0 };
    let face_r = face.translate(vec2(off, off));
    if enabled && !down {
        p.rect_filled(face.translate(vec2(shadow, shadow)), 0.0, INK);
    }
    let (fill, fg) = if !enabled {
        (if primary { DISABLED } else { HOVER_LIGHT }, if primary { PAPER } else { DISABLED })
    } else if primary {
        (if hover { HOVER_DARK } else { INK }, PAPER)
    } else {
        (if hover { HOVER_LIGHT } else { PAPER }, INK)
    };
    p.rect_filled(face_r, 0.0, fill);
    p.rect_stroke(face_r, 0.0, Stroke::new(1.0, if enabled { INK } else { DISABLED }));
    p.text(face_r.center(), Align2::CENTER_CENTER, label, font, fg);
    if enabled {
        resp.clone().on_hover_cursor(CursorIcon::PointingHand);
    }
    enabled && resp.clicked()
}

impl App {
    fn start_sync(&self, full: bool) {
        {
            let mut st = self.st.lock().unwrap();
            if st.busy {
                return;
            }
            st.busy = true;
        }
        let core = self.core.clone();
        let st = self.st.clone();
        let no_install = self.no_install;
        std::thread::spawn(move || {
            if !no_install {
                core.self_install();
            }
            let ok = match core.sync(full) {
                Ok(v) => v,
                Err(e) => {
                    core.log(format!("오류가 발생했습니다: {}", e));
                    core.status_err(format!("문제가 생겼습니다: {}", e));
                    core.progress(-1.0);
                    false
                }
            };
            let mut s = st.lock().unwrap();
            s.busy = false;
            if core.pending_self_update.load(Ordering::SeqCst) {
                s.request_close = true;
                return;
            }
            s.ready = ok;
            s.pending = None;
            if ok {
                core.progress(-1.0);
            }
        });
    }

    fn refresh_ping(&mut self) {
        let addr = self.core.info().server;
        {
            let mut st = self.st.lock().unwrap();
            if st.pinging || addr.is_empty() {
                return;
            }
            st.pinging = true;
        }
        self.last_ping = Instant::now();
        let st = self.st.clone();
        std::thread::spawn(move || {
            let r = net::ping(&addr, Duration::from_secs(4));
            let mut s = st.lock().unwrap();
            s.ping = Some(r);
            s.pinging = false;
        });
    }

    fn check_updates(&mut self, manual: bool) {
        {
            let mut st = self.st.lock().unwrap();
            if st.busy || st.checking {
                return;
            }
            st.checking = true;
        }
        self.last_update = Instant::now();
        if manual {
            self.core.status("업데이트 확인 중");
        }
        let core = self.core.clone();
        let st = self.st.clone();
        std::thread::spawn(move || {
            let r = core.check_remote();
            let mut s = st.lock().unwrap();
            s.checking = false;
            match r {
                Err(e) => {
                    if manual {
                        core.status_err(format!("업데이트를 확인하지 못했습니다: {}", e));
                    }
                }
                Ok(info) => {
                    if info.any() {
                        core.log(format!("새 업데이트가 있습니다: {}", info.describe()));
                        core.status(format!("업데이트 있음  {}", info.describe()));
                    } else if manual {
                        core.status("최신");
                    }
                    s.pending = Some(info);
                }
            }
        });
    }

    fn check_game(&mut self) {
        {
            let mut st = self.st.lock().unwrap();
            if st.game_checking {
                return;
            }
            st.game_checking = true;
        }
        self.last_game = Instant::now();
        let core = self.core.clone();
        let st = self.st.clone();
        let app_st = self.st.clone();
        std::thread::spawn(move || {
            let now = core.game_running();
            let mut s = st.lock().unwrap();
            let was = s.game_running;
            s.game_running = now;
            s.game_checking = false;
            let run_deferred = was && !now && core.deferred_sync.load(Ordering::SeqCst) && !s.busy;
            drop(s);
            if run_deferred {
                let _ = app_st;
                core.deferred_sync.store(false, Ordering::SeqCst);
                core.status("모드 확인 중");
                let mut s = st.lock().unwrap();
                s.busy = true;
                drop(s);
                let ok = core.sync(false).unwrap_or_else(|e| {
                    core.status_err(format!("문제가 생겼습니다: {}", e));
                    false
                });
                let mut s = st.lock().unwrap();
                s.busy = false;
                s.ready = ok;
                s.pending = None;
                core.progress(-1.0);
            }
        });
    }

    fn on_play(&mut self) {
        if self.st.lock().unwrap().busy {
            return;
        }
        let need_login = self.core.account_name().is_none();
        if need_login
            && !sys::message_ok_cancel(
                "COSMOS 첫 로그인",
                "처음 한 번은 Microsoft 계정으로 로그인해야 합니다.\n\n확인을 누르면 Prism Launcher 창이 열립니다. 'Microsoft 계정 추가'를 눌러 로그인해 주십시오.\n로그인이 끝나면 COSMOS가 알아서 그 창을 닫고 게임을 시작합니다.",
            )
        {
            return;
        }
        self.st.lock().unwrap().busy = true;
        let core = self.core.clone();
        let st = self.st.clone();
        std::thread::spawn(move || {
            if need_login {
                core.status("로그인 대기 (Prism 창)");
                core.progress(-2.0);
                if !core.login_and_wait() {
                    core.status_err("로그인이 끝나지 않았습니다. 다시 플레이를 눌러 주십시오.");
                    core.progress(-1.0);
                    st.lock().unwrap().busy = false;
                    return;
                }
                core.log(format!("로그인을 확인했습니다: {}", core.account_name().unwrap_or_default()));
            }
            core.status("게임 시작 중 (처음에는 몇 분)");
            core.progress(-2.0);
            match core.launch_and_wait() {
                LaunchResult::Started => {
                    core.status("게임 시작됨");
                    core.progress(-1.0);
                    std::thread::sleep(Duration::from_millis(1500));
                    let mut s = st.lock().unwrap();
                    s.request_close = true;
                    return;
                }
                LaunchResult::Timeout => core.status_err("게임 창이 아직 보이지 않습니다. 조금 더 기다리시거나 '기록'을 확인해 주십시오."),
                LaunchResult::Failed => core.status_err("게임이 켜지지 않았습니다. '기록'에서 내용을 확인해 주십시오."),
            }
            core.progress(-1.0);
            st.lock().unwrap().busy = false;
        });
    }

    fn on_update_click(&mut self) {
        let (busy, checking, pending, game) = {
            let s = self.st.lock().unwrap();
            (s.busy, s.checking, s.pending.clone(), s.game_running)
        };
        if busy || checking {
            return;
        }
        if let Some(p) = pending.filter(|p| p.any()) {
            if game && p.pack.is_some() && p.launcher.is_none() {
                self.core.status_err("게임이 켜져 있습니다. 게임을 끈 뒤 업데이트해 주십시오.");
                return;
            }
            self.core.status("업데이트 중");
            self.start_sync(false);
            return;
        }
        self.check_updates(true);
    }

    fn open_settings(&mut self) {
        let st = self.core.settings.lock().unwrap().clone();
        let max_gb = 4u64.max(16u64.min((self.core.ram_mb / 1024).saturating_sub(2)));
        let mem = if st.memory_gb >= 4 && st.memory_gb <= max_gb { (st.memory_gb - 3) as usize } else { 0 };
        let win = WIN_KEYS.iter().position(|k| *k == st.window).unwrap_or(0);
        self.settings = Some(SettingsDraft { mem, win, auto_join: st.auto_join, shaders: st.shaders, max_gb });
    }

    fn save_settings(&mut self, repair: bool) {
        let d = match self.settings.take() {
            Some(d) => d,
            None => return,
        };
        if d.shaders && !self.core.has_shader_pack() {
            if let Err(e) = self.core.download_shader_pack() {
                sys::message_info("COSMOS", &format!("셰이더를 받지 못했습니다: {}", e));
                self.settings = Some(d);
                return;
            }
        }
        let changed_shader;
        {
            let mut s = self.core.settings.lock().unwrap();
            s.memory_gb = if d.mem == 0 { 0 } else { d.mem as u64 + 3 };
            s.window = WIN_KEYS[d.win].to_string();
            s.auto_join = d.auto_join;
            changed_shader = s.shaders != d.shaders;
            s.shaders = d.shaders;
            let _ = s.save(&self.core.home);
        }
        if changed_shader {
            self.core.apply_shaders();
        }
        match self.core.apply_settings() {
            Ok(()) => self.core.status("설정 저장됨"),
            Err(e) => self.core.status_err(format!("설정을 저장하지 못했습니다: {}", e)),
        }
        if repair {
            self.start_sync(true);
        }
    }

    fn draw_background(&self, p: &egui::Painter) {
        let rect = Rect::from_min_size(Pos2::ZERO, vec2(W, H));
        let mut mesh = epaint::Mesh::default();
        let dir = vec2(25f32.to_radians().cos(), 25f32.to_radians().sin());
        let proj = |q: Pos2| -> f32 {
            let corners = [rect.left_top(), rect.right_top(), rect.left_bottom(), rect.right_bottom()];
            let vals: Vec<f32> = corners.iter().map(|c| c.to_vec2().dot(dir)).collect();
            let (mn, mx) = vals.iter().fold((f32::MAX, f32::MIN), |(a, b), v| (a.min(*v), b.max(*v)));
            ((q.to_vec2().dot(dir) - mn) / (mx - mn)).clamp(0.0, 1.0)
        };
        let lerp = |t: f32| -> Color32 {
            let l = |a: u8, b: u8| (a as f32 + (b as f32 - a as f32) * t).round() as u8;
            Color32::from_rgb(l(BG_A.r(), BG_B.r()), l(BG_A.g(), BG_B.g()), l(BG_A.b(), BG_B.b()))
        };
        for c in [rect.left_top(), rect.right_top(), rect.right_bottom(), rect.left_bottom()] {
            mesh.colored_vertex(c, lerp(proj(c)));
        }
        mesh.add_triangle(0, 1, 2);
        mesh.add_triangle(0, 2, 3);
        p.add(Shape::mesh(mesh));
        let mut seed: u64 = 20261205;
        let mut rnd = || {
            seed = seed.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
            ((seed >> 33) as f64 / (1u64 << 31) as f64) as f32
        };
        let dot = Color32::from_rgba_unmultiplied(INK.r(), INK.g(), INK.b(), 150);
        for _ in 0..70 {
            let x = rnd() * W;
            let y = rnd() * H;
            let r = 1.0 + rnd() * 0.8;
            p.circle_filled(pos2(x, y), r, dot);
        }
        for (x, y, r) in [(454.0, 300.0, 8.0), (18.0, 330.0, 7.0), (300.0, 466.0, 8.0), (640.0, 467.0, 6.0), (869.0, 250.0, 6.0), (454.0, 150.0, 5.0)] {
            for s in star_shape(pos2(x, y), r, INK) {
                p.add(s);
            }
        }
    }

    fn draw_main(&mut self, ui: &mut Ui) {
        let p = ui.painter().clone();
        self.draw_background(&p);
        let info = self.core.info();
        let (status, status_err, progress) = {
            let sh = self.core.shared.lock().unwrap();
            (sh.status.clone(), sh.status_error, sh.progress)
        };
        let (busy, ready, ping, pending, checking, game_running) = {
            let s = self.st.lock().unwrap();
            (s.busy, s.ready, s.ping.clone(), s.pending.clone(), s.checking, s.game_running)
        };
        let overlay = self.settings.is_some() || self.log_open;

        p.line_segment([pos2(0.0, 44.0), pos2(W, 44.0)], Stroke::new(1.0, INK));
        for s in star_shape(pos2(24.0, 22.0), 7.0, INK) {
            p.add(s);
        }
        text(&p, pos2(36.0, 12.0), "COSMOS", fb(16.0), INK);
        let right = format!("PACK {}   LAUNCHER {}", info.pack_version, env!("CARGO_PKG_VERSION"));
        let gw = p.layout_no_wrap(right.clone(), m(12.0), INK).size().x;
        text(&p, pos2(730.0 - gw, 15.0), &right, m(12.0), INK);
        let has_update = pending.as_ref().map(|x| x.any()).unwrap_or(false);
        if has_update {
            for s in star_shape(pos2(136.0, 22.0), 5.0, INK) {
                p.add(s);
            }
            text(&p, pos2(146.0, 13.0), &format!("업데이트 있음  {}", pending.as_ref().unwrap().describe()), fb(14.0), INK);
        }
        let ulabel = if has_update { "지금 업데이트" } else if checking { "확인 중" } else { "업데이트 확인" };
        if retro_button(ui, "update", Rect::from_min_size(pos2(744.0, 9.0), vec2(112.0, 28.0)), ulabel, f(13.0), has_update, !busy && !checking && !overlay, 2.0, None) {
            self.on_update_click();
        }

        let c1 = window_frame(&p, Rect::from_min_size(pos2(36.0, 64.0), vec2(400.0, 140.0)), "SERVER.SYS", false);
        let (dot, head, sub, names): (Color32, String, String, Option<String>) = if info.server.is_empty() {
            (DISABLED, "서버 주소 없음".into(), String::new(), None)
        } else {
            match &ping {
                None => (DISABLED, "확인 중".into(), info.server.clone(), None),
                Some(pg) if pg.online => (
                    GREEN,
                    format!("온라인  {} / {}명", pg.players, pg.max),
                    format!("{}   {}ms", info.server, pg.latency_ms),
                    Some(if !pg.names.is_empty() { pg.names.join(", ") } else if pg.players == 0 { "없음".into() } else { String::new() }),
                ),
                Some(_) => (RED, "꺼짐".into(), info.server.clone(), None),
            }
        };
        p.rect_filled(Rect::from_min_size(pos2(c1.min.x, c1.min.y + 8.0), vec2(12.0, 12.0)), 0.0, dot);
        text(&p, pos2(c1.min.x + 22.0, c1.min.y - 2.0), &head, fb(22.0), INK);
        text_line(&p, pos2(c1.min.x, c1.min.y + 34.0), &sub, m(13.0), MUTED, c1.width());
        p.line_segment([pos2(c1.min.x, c1.min.y + 62.0), pos2(c1.max.x, c1.min.y + 62.0)], Stroke::new(1.0, HAIR));
        if let Some(n) = names {
            text(&p, pos2(c1.min.x, c1.min.y + 74.0), "접속자", mb(12.0), MUTED);
            text_line(&p, pos2(c1.min.x + 56.0, c1.min.y + 71.0), &n, f(14.0), INK, c1.width() - 56.0);
        }

        let has_notice = !info.notice.is_empty();
        let c2 = window_frame(&p, Rect::from_min_size(pos2(36.0, 228.0), vec2(400.0, 218.0)), if has_notice { "NOTICE.TXT" } else { "UPDATE.LOG" }, false);
        let mut y = c2.min.y;
        if has_notice {
            let mut lines = wrap_words(&p, &info.notice, &f(13.0), c2.width());
            if lines.len() > 3 {
                lines.truncate(3);
                lines[2].push('…');
            }
            for l in lines {
                text(&p, pos2(c2.min.x, y), &l, f(13.0), INK);
                y += 20.0;
            }
            y += 10.0;
            p.line_segment([pos2(c2.min.x, y), pos2(c2.max.x, y)], Stroke::new(1.0, HAIR));
            y += 10.0;
            text(&p, pos2(c2.min.x, y), "UPDATE.LOG", mb(12.0), INK);
            y += 24.0;
        }
        let bottom = c2.max.y;
        if info.changelog.is_empty() {
            text(&p, pos2(c2.min.x, y), "기록 없음", f(13.0), MUTED);
        }
        'entries: for (ei, entry) in info.changelog.iter().enumerate() {
            let need = if ei > 0 { 8.0 } else { 0.0 } + 22.0 + 20.0 + 20.0;
            if y + need > bottom {
                break;
            }
            if ei > 0 {
                y += 8.0;
            }
            text(&p, pos2(c2.min.x, y), &format!("{}   {}", core::jstr(entry, "version"), core::jstr(entry, "date")), mb(12.0), INK);
            y += 22.0;
            let mut groups: Vec<(String, Vec<String>)> = Vec::new();
            if let Some(ch) = entry.get("changes").and_then(|c| c.as_array()) {
                for o in ch {
                    let line = o.as_str().map(|x| x.to_string()).unwrap_or_else(|| o.to_string());
                    let (key, val) = match line.find(": ") {
                        Some(i) if i > 0 && line[..i].chars().count() <= 6 => (line[..i].to_string(), line[i + 2..].to_string()),
                        _ => (String::new(), line.clone()),
                    };
                    match groups.iter_mut().find(|g| g.0 == key) {
                        Some(g) => g.1.push(val),
                        None => groups.push((key, vec![val])),
                    }
                }
            }
            let total: usize = groups.iter().map(|g| g.1.len()).sum();
            let mut shown = 0;
            for (key, items) in &groups {
                if y + if key.is_empty() { 20.0 } else { 40.0 } > bottom {
                    break 'entries;
                }
                if !key.is_empty() {
                    text(&p, pos2(c2.min.x, y), key, mb(12.0), MUTED);
                    y += 20.0;
                }
                for item in items {
                    if y + 20.0 > bottom {
                        break 'entries;
                    }
                    if y + 40.0 > bottom && shown < total - 1 {
                        text(&p, pos2(c2.min.x + 14.0, y), &format!("외 {}개", total - shown), f(13.0), MUTED);
                        break 'entries;
                    }
                    for s in star_shape(pos2(c2.min.x + 19.0, y + 9.0), 4.5, INK) {
                        p.add(s);
                    }
                    text_line(&p, pos2(c2.min.x + 30.0, y), item, f(13.0), INK, c2.width() - 30.0);
                    y += 20.0;
                    shown += 1;
                }
            }
        }

        let c3 = window_frame(&p, Rect::from_min_size(pos2(468.0, 64.0), vec2(388.0, 318.0)), "COSMOS.EXE", true);
        moon(&p, Rect::from_min_size(c3.min, vec2(64.0, 64.0)));
        text(&p, pos2(c3.min.x + 80.0, c3.min.y + 14.0), "COSMOS 서버", fb(28.0), INK);
        p.line_segment([pos2(c3.min.x, c3.min.y + 80.0), pos2(c3.max.x, c3.min.y + 80.0)], Stroke::new(1.0, HAIR));
        let acc = self.core.account_name();
        text(&p, pos2(c3.min.x, c3.min.y + 95.0), "계정", mb(12.0), MUTED);
        text_line(&p, pos2(c3.min.x + 44.0, c3.min.y + 92.0), acc.as_deref().unwrap_or("없음"), fb(15.0), if acc.is_some() { INK } else { MUTED }, c3.width() - 44.0);
        let play_label = if game_running { "게임 실행 중" } else if busy && ready { "실행 중" } else { "플레이  →" };
        if retro_button(ui, "play", Rect::from_min_size(pos2(486.0, 224.0), vec2(352.0, 58.0)), play_label, fb(20.0), true, ready && !busy && !game_running && !overlay, 4.0, Some(PAPER)) {
            self.on_play();
        }
        if progress != -1.0 {
            let n = 20usize;
            let gap = 3.0;
            let cw = ((c3.width() - 52.0 - gap * (n as f32 - 1.0)) / n as f32).floor();
            let y0 = 296.0;
            let tick = (self.t0.elapsed().as_millis() / 80) as usize;
            let filled: i64 = if progress >= 0.0 { (progress.clamp(0.0, 1.0) * n as f64).round() as i64 } else { -1 };
            for i in 0..n {
                let cell = Rect::from_min_size(pos2(c3.min.x + i as f32 * (cw + gap), y0), vec2(cw, 10.0));
                let on = if filled >= 0 { (i as i64) < filled } else { let t = tick % (n + 4); i + 4 >= t && i < t };
                p.rect_filled(cell, 0.0, if on { INK } else { PAPER });
                p.rect_stroke(cell, 0.0, Stroke::new(1.0, INK));
            }
            if filled >= 0 {
                text(&p, pos2(c3.max.x - 40.0, y0 - 3.0), &format!("{}%", (progress * 100.0) as i64), m(12.0), INK);
            }
        }
        let g = p.layout(status, f(14.0), if status_err { RED } else { INK }, c3.width());
        p.galley(pos2(c3.min.x, 318.0), g, INK);

        let bw = 120.0;
        if retro_button(ui, "settings", Rect::from_min_size(pos2(468.0, 406.0), vec2(bw, 40.0)), "설정", f(14.0), false, ready && !busy && !game_running && !overlay, 3.0, None) {
            self.open_settings();
        }
        if retro_button(ui, "folder", Rect::from_min_size(pos2(602.0, 406.0), vec2(bw, 40.0)), "게임 폴더", f(14.0), false, !overlay, 3.0, None) {
            sys::open_folder(&self.core.game_dir);
        }
        if retro_button(ui, "log", Rect::from_min_size(pos2(736.0, 406.0), vec2(bw, 40.0)), "기록", f(14.0), false, !overlay, 3.0, None) {
            self.log_open = true;
            self.log_copied = false;
        }
    }

    fn draw_settings(&mut self, ctx: &egui::Context) {
        let dim = ctx.layer_painter(LayerId::new(Order::Middle, Id::new("dim")));
        dim.rect_filled(Rect::from_min_size(Pos2::ZERO, vec2(W, H)), 0.0, Color32::from_rgba_unmultiplied(24, 24, 27, 90));
        let rect = Rect::from_min_size(pos2(200.0, 86.0), vec2(480.0, 300.0));
        let mut save = false;
        let mut cancel = false;
        let mut repair = false;
        let ram = self.core.ram_mb;
        let auto_gb = self.core.auto_memory_mb() / 1024;
        let server_set = !self.core.info().server.is_empty();
        egui::Area::new(Id::new("settings")).order(Order::Foreground).fixed_pos(rect.min).show(ctx, |ui| {
            let p = ui.painter().clone();
            let content = window_frame(&p, rect, "SETTINGS", true);
            ui.allocate_ui_at_rect(content, |ui| {
                ui.set_width(content.width());
                let d = self.settings.as_mut().unwrap();
                let _ = ram;
                egui::Grid::new("sgrid").num_columns(2).spacing(vec2(20.0, 12.0)).show(ui, |ui| {
                    ui.label("메모리");
                    let mem_names: Vec<String> =
                        std::iter::once(format!("자동 ({}GB)", auto_gb)).chain((4..=d.max_gb).map(|g| format!("{}GB", g))).collect();
                    egui::ComboBox::from_id_source("mem").width(220.0).selected_text(mem_names[d.mem.min(mem_names.len() - 1)].clone()).show_ui(ui, |ui| {
                        for (i, n) in mem_names.iter().enumerate() {
                            ui.selectable_value(&mut d.mem, i, n);
                        }
                    });
                    ui.end_row();
                    ui.label("게임 창 크기");
                    egui::ComboBox::from_id_source("win").width(220.0).selected_text(WIN_NAMES[d.win]).show_ui(ui, |ui| {
                        for (i, n) in WIN_NAMES.iter().enumerate() {
                            ui.selectable_value(&mut d.win, i, *n);
                        }
                    });
                    ui.end_row();
                });
                ui.add_space(4.0);
                ui.add_enabled(server_set, egui::Checkbox::new(&mut d.auto_join, "실행 시 서버 바로 접속"));
                ui.checkbox(&mut d.shaders, "셰이더 (Complementary Reimagined)");
                ui.label(egui::RichText::new("사양을 많이 탑니다. 게임 안에서는 K 키로 켜고 끌 수 있습니다.").color(MUTED).size(13.0));
                ui.add_space(6.0);
                ui.horizontal(|ui| {
                    if ui.button("계정 관리").clicked() {
                        self.core.open_prism(false);
                    }
                    if ui.button("셰이더 폴더").clicked() {
                        sys::open_folder(&self.core.game_dir.join("shaderpacks"));
                    }
                    if ui.button("파일 복구").clicked()
                        && sys::message_yes_no(
                            "COSMOS",
                            "모든 모드와 퀘스트, 설정 파일을 팩 기본값으로 다시 맞춥니다.\n직접 고친 퀘스트와 설정은 되돌아갑니다. 계속하시겠습니까?",
                        )
                    {
                        repair = true;
                    }
                });
                ui.add_space(8.0);
                ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                    let save_btn = egui::Button::new(egui::RichText::new("저장").color(PAPER)).fill(INK);
                    if ui.add(save_btn).clicked() {
                        save = true;
                    }
                    if ui.button("취소").clicked() {
                        cancel = true;
                    }
                });
            });
        });
        if ctx.input(|i| i.key_pressed(egui::Key::Escape)) {
            cancel = true;
        }
        if save || repair {
            self.save_settings(repair);
        } else if cancel {
            self.settings = None;
        }
    }

    fn draw_log(&mut self, ctx: &egui::Context) {
        let dim = ctx.layer_painter(LayerId::new(Order::Middle, Id::new("dim-log")));
        dim.rect_filled(Rect::from_min_size(Pos2::ZERO, vec2(W, H)), 0.0, Color32::from_rgba_unmultiplied(24, 24, 27, 90));
        let rect = Rect::from_min_size(pos2(80.0, 40.0), vec2(720.0, 400.0));
        let mut close = false;
        egui::Area::new(Id::new("log")).order(Order::Foreground).fixed_pos(rect.min).show(ctx, |ui| {
            let p = ui.painter().clone();
            let content = window_frame(&p, rect, "LOG.TXT", true);
            ui.allocate_ui_at_rect(content, |ui| {
                ui.set_width(content.width());
                let mut txt = self.core.log_text();
                egui::ScrollArea::vertical().max_height(content.height() - 44.0).stick_to_bottom(true).show(ui, |ui| {
                    ui.add(egui::TextEdit::multiline(&mut txt).font(m(12.5)).desired_width(f32::INFINITY).interactive(true));
                });
                ui.add_space(6.0);
                ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                    if ui.button("닫기").clicked() {
                        close = true;
                    }
                    if ui.button(if self.log_copied { "복사됨" } else { "전체 복사" }).clicked() {
                        let all = format!("{}\r\n---- cosmos.log ----\r\n{}", self.core.log_text(), self.core.log_file_text());
                        ui.output_mut(|o| o.copied_text = all);
                        self.log_copied = true;
                    }
                    if ui.button("로그 폴더 열기").clicked() {
                        sys::open_folder(&self.core.home);
                    }
                });
            });
        });
        if close || ctx.input(|i| i.key_pressed(egui::Key::Escape)) {
            self.log_open = false;
        }
    }
}

impl eframe::App for App {
    fn update(&mut self, ctx: &egui::Context, _frame: &mut eframe::Frame) {
        if !self.started {
            self.started = true;
            self.refresh_ping();
            self.st.lock().unwrap().game_running = self.core.game_running();
            self.start_sync(false);
        }
        if self.last_ping.elapsed() > Duration::from_secs(20) {
            self.refresh_ping();
        }
        if self.last_update.elapsed() > Duration::from_secs(600) {
            self.check_updates(false);
        }
        if self.last_game.elapsed() > Duration::from_secs(3) {
            self.check_game();
        }
        if ctx.input(|i| i.viewport().close_requested()) {
            let busy = self.st.lock().unwrap().busy;
            if busy && !self.closing_ok && !self.core.pending_self_update.load(Ordering::SeqCst) {
                ctx.send_viewport_cmd(egui::ViewportCommand::CancelClose);
                if sys::message_yes_no("COSMOS", "작업 중입니다. 정말 닫으시겠습니까?") {
                    self.closing_ok = true;
                    ctx.send_viewport_cmd(egui::ViewportCommand::Close);
                }
            }
        }
        if self.st.lock().unwrap().request_close {
            self.closing_ok = true;
            ctx.send_viewport_cmd(egui::ViewportCommand::Close);
        }

        egui::CentralPanel::default().frame(egui::Frame::none()).show(ctx, |ui| {
            self.draw_main(ui);
        });
        if self.settings.is_some() {
            self.draw_settings(ctx);
        }
        if self.log_open {
            self.draw_log(ctx);
        }
        let animating = self.core.shared.lock().unwrap().progress == -2.0 || self.st.lock().unwrap().busy;
        ctx.request_repaint_after(Duration::from_millis(if animating { 80 } else { 400 }));
        let _ = util::own_version();
        let _ = Settings::default;
    }
}
