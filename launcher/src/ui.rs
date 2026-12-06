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

#[derive(Clone, Copy)]
struct Pal {
    sky_top: Color32,
    sky_bot: Color32,
    ink: Color32,
    muted: Color32,
    paper: Color32,
    disabled: Color32,
    night_ink: Color32,
    moon: Color32,
    glow: Color32,
    ground: [Color32; 5],
    dark: bool,
}

fn pal() -> &'static Pal {
    static P: std::sync::OnceLock<Pal> = std::sync::OnceLock::new();
    P.get_or_init(|| {
        {
            Pal {
                sky_top: Color32::from_rgb(0x09, 0x0C, 0x1C),
                sky_bot: Color32::from_rgb(0x1B, 0x23, 0x4A),
                ink: Color32::from_rgb(0xEE, 0xF0, 0xFF),
                muted: Color32::from_rgb(0x9C, 0xA2, 0xC8),
                paper: Color32::from_rgb(0x12, 0x17, 0x33),
                disabled: Color32::from_rgb(0x5C, 0x63, 0x8C),
                night_ink: Color32::from_rgb(0x0B, 0x0F, 0x22),
                moon: Color32::from_rgb(0xF4, 0xF5, 0xFF),
                glow: Color32::from_rgb(0xA8, 0xB6, 0xFF),
                ground: [Color32::from_rgb(0x15, 0x1B, 0x3C), Color32::from_rgb(0x18, 0x1F, 0x44), Color32::from_rgb(0x13, 0x19, 0x39), Color32::from_rgb(0x26, 0x2F, 0x60), Color32::from_rgb(0x48, 0x55, 0x9C)],
                dark: true,
            }
        }
    })
}
const GREEN: Color32 = Color32::from_rgb(0x22, 0xC5, 0x5E);
const RED: Color32 = Color32::from_rgb(0xEF, 0x44, 0x44);
const RED_TEXT: Color32 = Color32::from_rgb(0xF8, 0x71, 0x71);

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
    keep_open: bool,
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
    /// 0 idle, 1 saving, 2 saved, 3 failed
    log_saving: Arc<Mutex<u8>>,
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
            style.visuals = if pal().dark { egui::Visuals::dark() } else { egui::Visuals::light() };
            let soft = |a: u8| Color32::from_rgba_unmultiplied(255, 255, 255, a);
            for (w, fill) in [
                (&mut style.visuals.widgets.inactive, if pal().dark { Color32::from_rgb(0x23, 0x28, 0x58) } else { Color32::from_rgb(0xEE, 0xF0, 0xFC) }),
                (&mut style.visuals.widgets.hovered, if pal().dark { Color32::from_rgb(0x2C, 0x33, 0x6A) } else { Color32::from_rgb(0xE2, 0xE6, 0xFA) }),
                (&mut style.visuals.widgets.active, if pal().dark { Color32::from_rgb(0x36, 0x3E, 0x7A) } else { Color32::from_rgb(0xD4, 0xDA, 0xF6) }),
                (&mut style.visuals.widgets.open, if pal().dark { Color32::from_rgb(0x2C, 0x33, 0x6A) } else { Color32::from_rgb(0xE2, 0xE6, 0xFA) }),
            ] {
                w.weak_bg_fill = fill;
                w.bg_fill = fill;
                w.bg_stroke = Stroke::new(1.0, if pal().dark { Color32::from_rgb(0x3E, 0x46, 0x88) } else { Color32::from_rgb(0xB6, 0xBE, 0xE6) });
                w.fg_stroke = Stroke::new(1.0, pal().ink);
                w.rounding = egui::Rounding::same(6.0);
                w.expansion = 0.0;
            }
            style.visuals.widgets.noninteractive.fg_stroke = Stroke::new(1.0, pal().ink);
            style.visuals.widgets.noninteractive.bg_stroke = Stroke::new(1.0, soft(40));
            style.visuals.window_fill = pal().paper;
            style.visuals.panel_fill = pal().paper;
            style.visuals.extreme_bg_color = if pal().dark { Color32::from_rgb(0x0C, 0x10, 0x26) } else { Color32::from_rgb(0xF4, 0xF6, 0xFF) };
            style.visuals.window_stroke = Stroke::new(1.0, soft(50));
            style.visuals.selection.bg_fill = Color32::from_rgb(0x3D, 0x4C, 0x96);
            style.visuals.selection.stroke = Stroke::new(1.0, pal().ink);
            style.text_styles.insert(egui::TextStyle::Body, f(14.0));
            style.text_styles.insert(egui::TextStyle::Button, f(14.0));
            style.text_styles.insert(egui::TextStyle::Monospace, m(12.5));
            style.spacing.item_spacing = vec2(8.0, 6.0);
            style.spacing.button_padding = vec2(12.0, 6.0);
            style.spacing.interact_size.y = 32.0;
            cc.egui_ctx.set_style_of(egui::Theme::Light, style.clone());
            cc.egui_ctx.set_style_of(egui::Theme::Dark, style);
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
                log_saving: Arc::new(Mutex::new(0)),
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

fn text(p: &egui::Painter, pos: Pos2, s: &str, font: FontId, color: Color32) -> Rect {
    p.text(pos, Align2::LEFT_TOP, s, font, color)
}

fn text_line(p: &egui::Painter, pos: Pos2, s: &str, font: FontId, color: Color32, width: f32) -> Rect {
    let mut job = egui::text::LayoutJob::single_section(s.to_string(), egui::TextFormat::simple(font, color));
    job.wrap = egui::text::TextWrapping { max_width: width, max_rows: 1, break_anywhere: true, overflow_character: Some('…') };
    let g = p.layout_job(job);
    let r = Rect::from_min_size(pos, g.size());
    p.galley(pos, g, color);
    r
}

fn spaced(s: &str) -> String {
    s.chars().map(|c| c.to_string()).collect::<Vec<_>>().join("\u{200A}")
}

fn panel(p: &egui::Painter, r: Rect, title: &str) -> Rect {
    p.rect_filled(r, 10.0, pal().paper);
    p.rect_stroke(r, 10.0, Stroke::new(1.0, alpha(pal().ink, 0.18)));
    for s in star_shape(pos2(r.min.x + 30.0, r.min.y + 26.0), 6.0, pal().ink) {
        p.add(s);
    }
    text(p, pos2(r.min.x + 44.0, r.min.y + 15.0), title, fb(16.0), pal().ink);
    Rect::from_min_max(pos2(r.min.x + 24.0, r.min.y + 62.0), pos2(r.max.x - 24.0, r.max.y - 24.0))
}

fn alpha(c: Color32, a: f32) -> Color32 {
    Color32::from_rgba_unmultiplied(c.r(), c.g(), c.b(), (a.clamp(0.0, 1.0) * 255.0) as u8)
}

const FOCUS: Color32 = Color32::from_rgb(0x8C, 0x93, 0xD9);

fn primary_button(ui: &mut Ui, id: &str, r: Rect, label: &str, font: FontId, enabled: bool) -> bool {
    let resp = ui.interact(r, Id::new(id), if enabled { Sense::click() } else { Sense::hover() });
    let p = ui.painter();
    let down = enabled && resp.is_pointer_button_down_on();
    let hover = enabled && (resp.hovered() || down);
    let fill = if !enabled { pal().disabled } else if down { Color32::from_rgb(0xC9, 0xCF, 0xF2) } else if hover { Color32::WHITE } else { Color32::from_rgb(0xDC, 0xE0, 0xF8) };
    p.rect_filled(r, 6.0, fill);
    let tc = if enabled { pal().night_ink } else { alpha(pal().ink, 0.55) };
    let g = p.layout_no_wrap(label.to_string(), font.clone(), tc);
    let sr = (font.size * 0.3).max(4.5);
    let tw = g.size().x + 10.0 + sr * 2.0;
    let cy = r.center().y + if down { 1.0 } else { 0.0 };
    let tx = r.center().x - tw / 2.0;
    p.galley(pos2(tx, cy - g.size().y / 2.0), g.clone(), tc);
    let sc = pos2(tx + g.size().x + 10.0 + sr, cy);
    for s in star_shape(sc, if hover { sr * 1.25 } else { sr }, if enabled { alpha(pal().night_ink, if hover { 1.0 } else { 0.7 }) } else { alpha(pal().ink, 0.4) }) {
        p.add(s);
    }
    if enabled && resp.has_focus() {
        p.rect_stroke(r.expand(3.0), 9.0, Stroke::new(2.0, FOCUS));
    }
    if enabled {
        resp.clone().on_hover_cursor(CursorIcon::PointingHand);
    }
    enabled && resp.clicked()
}

fn action_width(ui: &Ui, label: &str, star: bool) -> f32 {
    ui.painter().layout_no_wrap(label.to_string(), f(14.0), pal().ink).size().x + if star { 20.0 } else { 0.0 } + 12.0
}

fn star_action(ui: &mut Ui, id: &str, at: Pos2, label: &str, star: bool, enabled: bool) -> (bool, Rect) {
    let r = Rect::from_min_size(at, vec2(action_width(ui, label, star), 44.0));
    let resp = ui.interact(r, Id::new(id), if enabled { Sense::click() } else { Sense::hover() });
    let p = ui.painter();
    let down = enabled && resp.is_pointer_button_down_on();
    let hover = enabled && (resp.hovered() || down);
    let cy = r.center().y + if down { 1.0 } else { 0.0 };
    let tx = r.min.x + 6.0 + if star { 20.0 } else { 0.0 };
    if star {
        let c = pos2(r.min.x + 13.0, cy);
        if hover {
            radial_glow(p, c, 16.0, alpha(pal().glow, 0.35));
        }
        let col = if !enabled { alpha(pal().ink, 0.25) } else if hover { pal().ink } else { pal().muted };
        for s in star_shape(c, if hover { 6.5 } else { 5.0 }, col) {
            p.add(s);
        }
    }
    let col = if !enabled { alpha(pal().ink, 0.3) } else if hover { Color32::WHITE } else { pal().ink };
    let tr = p.text(pos2(tx, cy), Align2::LEFT_CENTER, label, f(14.0), col);
    if hover && !star {
        p.line_segment([pos2(tr.min.x, tr.max.y + 2.0), pos2(tr.max.x, tr.max.y + 2.0)], Stroke::new(1.0, alpha(pal().ink, 0.6)));
    }
    if enabled && resp.has_focus() {
        p.rect_stroke(r.shrink2(vec2(0.0, 4.0)), 4.0, Stroke::new(2.0, FOCUS));
    }
    if enabled {
        resp.clone().on_hover_cursor(CursorIcon::PointingHand);
    }
    (enabled && resp.clicked(), r)
}

fn star_toggle(ui: &mut Ui, id: &str, r: Rect, label: &str, on: &mut bool, enabled: bool) {
    let resp = ui.interact(r, Id::new(id), if enabled { Sense::click() } else { Sense::hover() });
    let p = ui.painter();
    let hover = enabled && resp.hovered();
    let c = pos2(r.min.x + 10.0, r.center().y);
    if *on {
        radial_glow(p, c, 18.0, alpha(pal().glow, if enabled { 0.35 } else { 0.12 }));
        for s in star_shape(c, 8.0, if enabled { pal().ink } else { alpha(pal().ink, 0.35) }) {
            p.add(s);
        }
    } else {
        let mut pts = Vec::new();
        for s in star_shape(c, 8.0, Color32::TRANSPARENT) {
            if let Shape::Path(pp) = s {
                pts = pp.points;
            }
        }
        p.add(Shape::closed_line(pts, Stroke::new(1.2, if hover { pal().ink } else if enabled { pal().muted } else { alpha(pal().ink, 0.25) })));
    }
    p.text(pos2(r.min.x + 30.0, r.center().y), Align2::LEFT_CENTER, label, f(14.0), if !enabled { alpha(pal().ink, 0.35) } else if hover { Color32::WHITE } else { pal().ink });
    if enabled && resp.has_focus() {
        p.rect_stroke(r.shrink2(vec2(0.0, 4.0)), 4.0, Stroke::new(2.0, FOCUS));
    }
    if enabled {
        resp.clone().on_hover_cursor(CursorIcon::PointingHand);
        if resp.clicked() {
            *on = !*on;
        }
    }
}

fn stepper(ui: &mut Ui, id: &str, r: Rect, value: &str, idx: &mut usize, count: usize) {
    let p = ui.painter().clone();
    p.line_segment([pos2(r.min.x, r.max.y - 0.5), pos2(r.max.x, r.max.y - 0.5)], Stroke::new(1.0, alpha(pal().ink, 0.18)));
    p.text(r.center(), Align2::CENTER_CENTER, value, f(14.5), pal().ink);
    for (k, side) in [(-1i32, "‹"), (1, "›")] {
        let ar = if k < 0 { Rect::from_min_size(r.min, vec2(44.0, r.height())) } else { Rect::from_min_size(pos2(r.max.x - 44.0, r.min.y), vec2(44.0, r.height())) };
        let can = if k < 0 { *idx > 0 } else { *idx + 1 < count };
        let aid = format!("{}{}", id, if k < 0 { ":prev" } else { ":next" });
        let resp = ui.interact(ar, Id::new(&aid), if can { Sense::click() } else { Sense::hover() });
        let hover = can && resp.hovered();
        if hover {
            p.circle_filled(ar.center(), 15.0, alpha(pal().ink, 0.06));
        }
        p.text(ar.center() - vec2(0.0, 2.0), Align2::CENTER_CENTER, side, f(26.0), if !can { alpha(pal().ink, 0.18) } else if hover { Color32::WHITE } else { pal().muted });
        if can && resp.has_focus() {
            p.circle_stroke(ar.center(), 16.0, Stroke::new(2.0, FOCUS));
        }
        if can {
            resp.clone().on_hover_cursor(CursorIcon::PointingHand);
            if resp.clicked() {
                *idx = (*idx as i32 + k) as usize;
            }
        }
    }
}

fn motion_on() -> bool {
    use windows_sys::Win32::UI::WindowsAndMessaging::SystemParametersInfoW;
    static ON: std::sync::OnceLock<bool> = std::sync::OnceLock::new();
    *ON.get_or_init(|| {
        let mut v: i32 = 1;
        unsafe {
            SystemParametersInfoW(0x1042, 0, &mut v as *mut i32 as *mut _, 0);
        }
        v != 0
    })
}

fn dark_title_bar() {
    use windows_sys::Win32::Foundation::{BOOL, HWND, LPARAM};
    use windows_sys::Win32::Graphics::Dwm::DwmSetWindowAttribute;
    use windows_sys::Win32::System::Threading::GetCurrentProcessId;
    use windows_sys::Win32::UI::WindowsAndMessaging::{EnumWindows, GetWindowThreadProcessId, IsWindowVisible};
    unsafe extern "system" fn each(h: HWND, _: LPARAM) -> BOOL {
        let mut pid = 0u32;
        GetWindowThreadProcessId(h, &mut pid);
        if pid == GetCurrentProcessId() && IsWindowVisible(h) != 0 {
            let on: i32 = 1;
            DwmSetWindowAttribute(h, 20, &on as *const i32 as *const _, 4);
        }
        1
    }
    unsafe {
        EnumWindows(Some(each), 0);
    }
}

fn radial_glow(p: &egui::Painter, c: Pos2, r: f32, color: Color32) {
    let mut mesh = epaint::Mesh::default();
    let rings = [(0.0, 1.0), (0.25, 0.62), (0.5, 0.3), (0.75, 0.1), (1.0, 0.0)];
    let seg = 72;
    for (rr, k) in rings {
        for i in 0..seg {
            let a = i as f32 / seg as f32 * std::f32::consts::TAU;
            let col = Color32::from_rgba_premultiplied(
                (color.r() as f32 * k) as u8, (color.g() as f32 * k) as u8, (color.b() as f32 * k) as u8, (color.a() as f32 * k) as u8);
            mesh.colored_vertex(pos2(c.x + r * rr * a.cos(), c.y + r * rr * a.sin()), col);
        }
    }
    for ring in 0..rings.len() as u32 - 1 {
        for i in 0..seg as u32 {
            let a0 = ring * seg as u32 + i;
            let a1 = ring * seg as u32 + (i + 1) % seg as u32;
            let b0 = a0 + seg as u32;
            let b1 = a1 + seg as u32;
            mesh.add_triangle(a0, b0, a1);
            mesh.add_triangle(a1, b0, b1);
        }
    }
    p.add(Shape::mesh(mesh));
}

fn crescent(p: &egui::Painter, c: Pos2, ra: f32, d: egui::Vec2, rb: f32, color: Color32) {
    let tau = std::f32::consts::TAU;
    let dl = d.length();
    let a = (ra * ra - rb * rb + dl * dl) / (2.0 * dl);
    let h = (ra * ra - a * a).max(0.0).sqrt();
    let u = d / dl;
    let nrm = vec2(-u.y, u.x);
    let base = c + u * a;
    let i1 = base + nrm * h;
    let i2 = base - nrm * h;
    let cb = c + d;
    let ang = |o: Pos2, q: Pos2| (q.y - o.y).atan2(q.x - o.x);
    let pick = |o: Pos2, r: f32, s0: f32, e0: f32, want_far_from: Pos2, far: bool| -> (f32, f32) {
        let ccw = (e0 - s0).rem_euclid(tau);
        let cw = ccw - tau;
        let mid = |dlt: f32| { let m = s0 + dlt * 0.5; pos2(o.x + r * m.cos(), o.y + r * m.sin()) };
        let dc = (mid(ccw) - want_far_from).length();
        let dw = (mid(cw) - want_far_from).length();
        if (dc > dw) == far { (s0, ccw) } else { (s0, cw) }
    };
    let (os, od) = pick(c, ra, ang(c, i1), ang(c, i2), cb, true);
    let (is_, id) = pick(cb, rb, ang(cb, i1), ang(cb, i2), c, false);
    let n = 96;
    let mut mesh = epaint::Mesh::default();
    for i in 0..=n {
        let t = i as f32 / n as f32;
        let ao = os + od * t;
        let bo = is_ + id * t;
        mesh.colored_vertex(pos2(c.x + ra * ao.cos(), c.y + ra * ao.sin()), color);
        mesh.colored_vertex(pos2(cb.x + rb * bo.cos(), cb.y + rb * bo.sin()), color);
    }
    for i in 0..n as u32 {
        let k = i * 2;
        mesh.add_triangle(k, k + 1, k + 2);
        mesh.add_triangle(k + 1, k + 3, k + 2);
    }
    p.add(Shape::mesh(mesh));
    let mut outline: Vec<Pos2> = (0..=n).map(|i| { let a = os + od * i as f32 / n as f32; pos2(c.x + ra * a.cos(), c.y + ra * a.sin()) }).collect();
    outline.extend((0..=n).rev().map(|i| { let a = is_ + id * i as f32 / n as f32; pos2(cb.x + rb * a.cos(), cb.y + rb * a.sin()) }));
    p.add(Shape::closed_line(outline, Stroke::new(0.8, color)));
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
                // never call core.* (which locks `shared`) while holding `st`: the UI thread locks them the other way round
                let self_update = core.pending_self_update.load(Ordering::SeqCst);
                core.progress(-1.0);
                let mut s = st.lock().unwrap();
                s.busy = false;
                s.ready = ok;
                s.pending = None;
                if self_update {
                    s.request_close = true;
                }
            }
        });
    }

    fn on_play(&mut self) {
        {
            let s = self.st.lock().unwrap();
            if s.busy || s.checking {
                return;
            }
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
            // The launcher may have stayed open since its last sync; never start an outdated pack.
            core.status("업데이트 확인 중");
            core.progress(-2.0);
            match core.check_remote() {
                Ok(info) if info.any() => {
                    core.log(format!("플레이 전에 업데이트를 받습니다: {}", info.describe()));
                    core.status("업데이트 중");
                    match core.sync(false) {
                        Ok(true) => {
                            st.lock().unwrap().pending = None;
                        }
                        Ok(false) => {
                            let self_update = core.pending_self_update.load(Ordering::SeqCst);
                            if self_update {
                                core.status("런처 업데이트 후 다시 켭니다. 켜지면 플레이를 다시 눌러 주십시오.");
                            }
                            let mut s = st.lock().unwrap();
                            if self_update {
                                s.request_close = true;
                            } else {
                                s.busy = false;
                            }
                            return;
                        }
                        Err(e) => {
                            core.log(format!("오류가 발생했습니다: {}", e));
                            core.status_err(format!("업데이트를 받지 못했습니다: {}", e));
                            core.progress(-1.0);
                            st.lock().unwrap().busy = false;
                            return;
                        }
                    }
                }
                Ok(_) => {}
                Err(e) => core.log(format!("업데이트를 확인하지 못해 지금 버전으로 시작합니다. ({})", e)),
            }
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
            core.status("게임 시작 중 · 처음에는 몇 분 걸립니다");
            core.progress(-2.0);
            match core.launch_and_wait() {
                LaunchResult::Started => {
                    core.status("게임 시작됨");
                    core.progress(-1.0);
                    std::thread::sleep(Duration::from_millis(1500));
                    let keep_open = core.settings.lock().unwrap().keep_open;
                    let mut s = st.lock().unwrap();
                    if keep_open {
                        s.game_running = true;
                        s.busy = false;
                    } else {
                        s.request_close = true;
                    }
                    return;
                }
                LaunchResult::Timeout => core.status_err("게임 창이 아직 보이지 않습니다. 조금 더 기다리시거나 '로그'를 확인해 주십시오."),
                LaunchResult::Failed => core.status_err("게임이 켜지지 않았습니다. '로그'에서 내용을 확인해 주십시오."),
            }
            core.progress(-1.0);
            st.lock().unwrap().busy = false;
        });
    }

    fn on_update_click(&mut self) {
        let (busy, checking, pending, game, ready) = {
            let s = self.st.lock().unwrap();
            (s.busy, s.checking, s.pending.clone(), s.game_running, s.ready)
        };
        if busy || checking {
            return;
        }
        // after a failed sync nothing may be "new" on the server, yet Play stays off until the files are fetched again
        if !ready && !game {
            self.core.status("다시 확인 중");
            self.start_sync(false);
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
        self.settings = Some(SettingsDraft { mem, win, auto_join: st.auto_join, shaders: st.shaders, keep_open: st.keep_open, max_gb });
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
            s.keep_open = d.keep_open;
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
        for (c, col) in [(rect.left_top(), pal().sky_top), (rect.right_top(), pal().sky_top), (rect.right_bottom(), pal().sky_bot), (rect.left_bottom(), pal().sky_bot)] {
            mesh.colored_vertex(c, col);
        }
        mesh.add_triangle(0, 1, 2);
        mesh.add_triangle(0, 2, 3);
        p.add(Shape::mesh(mesh));
        let t = if motion_on() { self.t0.elapsed().as_secs_f32() } else { 0.0 };
        let mut seed: u64 = 20261205;
        let mut rnd = || {
            seed = seed.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
            ((seed >> 33) as f64 / (1u64 << 31) as f64) as f32
        };
        let ui_zones = [Rect::from_min_max(pos2(26.0, 20.0), pos2(500.0, 122.0)), Rect::from_min_max(pos2(26.0, 208.0), pos2(500.0, 454.0)), Rect::from_min_max(pos2(514.0, 196.0), pos2(860.0, 454.0))];
        for _ in 0..150 {
            let x = 16.0 + rnd() * (W - 32.0);
            let y = 16.0 + rnd() * (H - 56.0);
            if ui_zones.iter().any(|z| z.contains(pos2(x, y))) {
                continue;
            }
            let r = 0.5 + rnd() * rnd() * 1.4;
            let phase = rnd() * 6.28;
            let speed = 0.4 + rnd() * 1.6;
            let a = (0.25 + 0.6 * (0.5 + 0.5 * (t * speed + phase).sin())) * (1.0 - y / H * 0.5);
            p.circle_filled(pos2(x, y), r, alpha(pal().ink, if pal().dark { a } else { a * 0.45 }));
        }
        for (x, y, r, ph) in [(470.0, 64.0, 5.0, 0.0), (470.0, 214.0, 3.5, 2.0), (360.0, 120.0, 3.0, 4.0), (500.0, 178.0, 3.0, 1.0)] {
            let a = 0.55 + 0.45 * (t * 0.8 + ph).sin();
            for s in star_shape(pos2(x, y), r, alpha(pal().ink, a)) {
                p.add(s);
            }
        }

        let period = 23.0;
        let cyc = (t / period).floor();
        let k = (t - cyc * period) / 1.1;
        if motion_on() && t > 3.0 && k < 1.0 {
            let h = |n: f32| ((n * 12.9898).sin() * 43758.547).fract().abs();
            let sx = 440.0 + h(cyc + 1.0) * 180.0;
            let sy = 136.0 + h(cyc + 2.0) * 20.0;
            let dir = vec2(-0.94, 0.34);
            let len = 110.0;
            let head = pos2(sx, sy) + dir * (150.0 * k);
            let fade = if k < 0.15 { k / 0.15 } else { 1.0 - (k - 0.15) / 0.85 };
            let n = 14;
            for i in 0..n {
                let a0 = i as f32 / n as f32;
                let a1 = (i + 1) as f32 / n as f32;
                let p0 = head - dir * (len * 0.6 * a0 * k.min(0.4) / 0.4);
                let p1 = head - dir * (len * 0.6 * a1 * k.min(0.4) / 0.4);
                p.line_segment([p0, p1], Stroke::new(1.6 * (1.0 - a0), alpha(pal().ink, fade * (1.0 - a0) * 0.9)));
            }
        }

        let mc = pos2(744.0, 118.0);
        let ra = 62.0;
        radial_glow(p, mc, ra * 2.6, alpha(pal().glow, if pal().dark { 0.24 } else { 0.7 } + 0.04 * (t * 0.5).sin()));
        let u = ra / 250.0;
        crescent(p, mc, ra, vec2(160.0, -90.0) * u, 240.0 * u, pal().moon);
        let tw = 0.85 + 0.15 * (t * 1.3).sin();
        for (o, r) in [(vec2(240.0, -170.0), 92.0), (vec2(305.0, 50.0), 44.0)] {
            let c = mc + o * u;
            for s in star_shape(c, r * u * tw, pal().moon) {
                p.add(s);
            }
        }

        self.draw_ground(p);
    }

    fn draw_ground(&self, p: &egui::Painter) {
        let mut seed2: u64 = 1220;
        let mut rnd2 = || {
            seed2 = seed2.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
            ((seed2 >> 33) as f64 / (1u64 << 31) as f64) as f32
        };
        let bs = 14.0;
        let mut x = 0.0;
        let h = 2;
        let tones = [pal().ground[0], pal().ground[1], pal().ground[2]];
        while x < W {
            rnd2();
            for k in 0..h {
                let r = Rect::from_min_size(pos2(x, H - bs * (k as f32 + 1.0)), vec2(bs, bs));
                let top = k == h - 1;
                let base = if top { pal().ground[3] } else { tones[(rnd2() * 3.0) as usize % 3] };
                p.rect_filled(r, 0.0, base);
                for _ in 0..3 {
                    let px = r.min.x + (rnd2() * 4.0).floor() * 3.5;
                    let py = r.min.y + (rnd2() * 4.0).floor() * 3.5;
                    p.rect_filled(Rect::from_min_size(pos2(px, py), vec2(3.5, 3.5)), 0.0, alpha(if pal().dark { Color32::BLACK } else { pal().ink }, if pal().dark { 0.09 } else { 0.035 }));
                }
                p.rect_stroke(r, 0.0, Stroke::new(1.0, alpha(if pal().dark { Color32::BLACK } else { pal().ink }, if pal().dark { 0.22 } else { 0.07 })));
                if top {
                    p.line_segment([r.left_top() + vec2(0.0, 0.5), r.right_top() + vec2(0.0, 0.5)], Stroke::new(1.0, pal().ground[4]));
                }
            }
            x += bs;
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

        let wx = 42.0;
        text(&p, pos2(wx, 36.0), &spaced("COSMOS"), fb(40.0), pal().ink);
        let ver = if info.mc.is_empty() { format!("PACK {}", info.pack_version) } else { format!("MINECRAFT {}   PACK {}", info.mc, info.pack_version) };
        let vr = text(&p, pos2(wx + 2.0, 90.0), &ver, m(11.5), pal().muted);
        let has_update_h = pending.as_ref().map(|x| x.any()).unwrap_or(false);
        let tag = if has_update_h || status_err { "" } else if checking { "확인 중" } else if ready && !busy { "최신" } else { "" };
        if !tag.is_empty() || (status_err && !busy) {
            let tr = if tag.is_empty() { Rect::from_min_size(pos2(vr.max.x + 10.0, 89.0), vec2(0.0, 0.0)) } else { text(&p, pos2(vr.max.x + 22.0, 89.0), tag, f(12.5), pal().muted) };
            if !has_update_h && !checking {
                let lab = "다시 확인";
                let lr = p.layout_no_wrap(lab.to_string(), f(12.5), pal().ink).rect.translate(vec2(tr.max.x + 12.0, 89.0));
                let hit = Rect::from_center_size(lr.center(), vec2(lr.width() + 16.0, 44.0));
                let en = !busy && !overlay;
                let resp = ui.interact(hit, Id::new("recheck"), if en { Sense::click() } else { Sense::hover() });
                let hv = en && resp.hovered();
                p.text(lr.min, Align2::LEFT_TOP, lab, f(12.5), if hv { pal().ink } else { alpha(pal().ink, 0.7) });
                p.line_segment([pos2(lr.min.x, lr.max.y + 1.0), pos2(lr.max.x, lr.max.y + 1.0)], Stroke::new(1.0, alpha(pal().ink, if hv { 0.8 } else { 0.3 })));
                if en {
                    resp.clone().on_hover_cursor(CursorIcon::PointingHand);
                }
                if en && resp.clicked() {
                    self.on_update_click();
                }
            }
        }

        let (dot, word, count, names): (Color32, String, Option<(i64, i64, u128)>, Option<Vec<String>>) = if info.server.is_empty() {
            (pal().disabled, "서버 없음".into(), None, None)
        } else {
            match &ping {
                None => (pal().disabled, "확인 중".into(), None, None),
                Some(pg) if pg.online => (GREEN, "온라인".into(), Some((pg.players, pg.max, pg.latency_ms)), Some(pg.names.clone())),
                Some(_) => (RED, "서버 꺼짐".into(), None, None),
            }
        };
        let sy0 = 226.0;
        if dot == GREEN || dot == RED {
            p.circle_filled(pos2(50.0, sy0 + 10.0), 8.0, alpha(dot, 0.16));
        }
        p.circle_filled(pos2(50.0, sy0 + 10.0), 4.0, dot);
        let wr = text(&p, pos2(62.0, sy0), &word, fb(16.0), pal().ink);
        if let Some((n, mx, ms)) = count {
            let cr = text(&p, pos2(wr.max.x + 12.0, sy0 - 1.0), &format!("{}/{}", n, mx), fb(18.0), pal().ink);
            let mr = text(&p, pos2(cr.max.x + 2.0, sy0 + 1.0), "명", f(15.0), pal().muted);
            text(&p, pos2(mr.max.x + 12.0, sy0 + 3.0), &format!("{}ms", ms), m(12.0), pal().muted);
        }
        let cy = sy0 + 32.0;
        match names {
            Some(list) if !list.is_empty() => {
                let mut x = 44.0;
                let y = cy;
                let total = list.len();
                for (i, n) in list.iter().enumerate() {
                    let w = p.layout_no_wrap(n.clone(), f(13.0), pal().ink).size().x + 33.0;
                    let rest = total - i;
                    if x + w > (if rest > 1 { 412.0 } else { 464.0 }) {
                        let more = format!("+{}", rest);
                        let mw = p.layout_no_wrap(more.clone(), f(13.0), pal().ink).size().x + 20.0;
                        let r = Rect::from_min_size(pos2(x, y), vec2(mw, 28.0));
                        p.rect_filled(r, 14.0, Color32::from_rgb(0x22, 0x29, 0x4C));
                        p.text(r.center(), Align2::CENTER_CENTER, &more, f(13.0), pal().muted);
                        break;
                    }
                    let r = Rect::from_min_size(pos2(x, y), vec2(w, 28.0));
                    p.rect_filled(r, 14.0, Color32::from_rgb(0x22, 0x29, 0x4C));
                    p.circle_filled(pos2(r.min.x + 12.0, r.center().y), 2.5, GREEN);
                    p.text(pos2(r.min.x + 21.0, r.center().y), Align2::LEFT_CENTER, n, f(13.0), pal().ink);
                    x += w + 8.0;
                }
            }
            Some(_) => {
                text(&p, pos2(44.0, cy + 5.0), "접속자 없음", f(13.5), pal().muted);
            }
            None => {}
        }

        let acc = self.core.account_name();
        let ay = 338.0;
        text(&p, pos2(44.0, ay + 3.0), "계정", m(12.0), pal().muted);
        let nr = text_line(&p, pos2(88.0, ay), acc.as_deref().unwrap_or("없음"), fb(15.0), if acc.is_some() { pal().ink } else { pal().muted }, 170.0);
        if status_err {
            let mut job = egui::text::LayoutJob::single_section(status.clone(), egui::TextFormat::simple(f(13.0), RED_TEXT));
            job.wrap = egui::text::TextWrapping { max_width: 464.0 - nr.max.x - 16.0, max_rows: 2, break_anywhere: false, overflow_character: Some('…') };
            job.halign = egui::Align::RIGHT;
            let sg = p.layout_job(job);
            let lift = (sg.size().y - p.layout_no_wrap("가".into(), f(13.0), RED_TEXT).size().y).max(0.0);
            p.galley(pos2(464.0, ay + 1.0 - lift), sg, RED_TEXT);
        }

        let play = Rect::from_min_size(pos2(44.0, 374.0), vec2(420.0, 60.0));
        if busy && !game_running {
            p.rect_filled(play, 6.0, Color32::from_rgb(0x18, 0x1F, 0x41));
            p.rect_stroke(play, 6.0, Stroke::new(1.0, Color32::from_rgb(0x41, 0x49, 0x6F)));
            if progress >= 0.0 {
                let fillw = (play.width() * progress.clamp(0.0, 1.0) as f32).max(12.0);
                p.rect_filled(Rect::from_min_size(play.min, vec2(fillw, play.height())), 6.0, Color32::from_rgb(0x5A, 0x66, 0xB8));
            } else {
                let k = (self.t0.elapsed().as_secs_f32() * 0.6).fract();
                let w = 120.0;
                let x0 = play.min.x + (play.width() + w) * k - w;
                let seg = Rect::from_min_max(pos2(x0.max(play.min.x), play.min.y), pos2((x0 + w).min(play.max.x), play.max.y));
                if seg.width() > 0.0 {
                    p.rect_filled(seg, 6.0, if pal().dark { Color32::from_rgb(0x5A, 0x66, 0xB8) } else { Color32::from_rgb(0xBC, 0xC4, 0xEE) });
                }
            }
            let lab = if status.is_empty() { "준비 중".to_string() } else { status.clone() };
            text_line(&p, pos2(play.min.x + 20.0, play.center().y - 9.0), &lab, fb(15.0), pal().ink, play.width() - 110.0);
            if progress >= 0.0 {
                p.text(pos2(play.max.x - 20.0, play.center().y), Align2::RIGHT_CENTER, format!("{}%", (progress * 100.0) as i64), mb(14.0), pal().ink);
            }
        } else {
            let play_label = if game_running { "게임 실행 중" } else { "플레이" };
            if primary_button(ui, "play", play, play_label, fb(22.0), ready && !busy && !game_running && !overlay) {
                self.on_play();
            }
        }

        let pr = Rect::from_min_max(pos2(532.0, 208.0), pos2(836.0, 378.0));
        let rx0 = pr.min.x;
        let rx1 = pr.max.x;
        text(&p, pos2(rx0, pr.min.y + 18.0), "업데이트 기록", fb(16.0), pal().ink);
        p.line_segment([pos2(rx0, pr.min.y + 46.0), pos2(rx1, pr.min.y + 46.0)], Stroke::new(1.0, alpha(pal().ink, 0.16)));
        let has_update = pending.as_ref().map(|x| x.any()).unwrap_or(false);
        let mut y = pr.min.y + 60.0;
        if has_update {
            let r = Rect::from_min_size(pos2(rx0, y - 3.0), vec2(rx1 - rx0, 44.0));
            let en = !busy && !overlay;
            let resp = ui.interact(r, Id::new("update"), if en { Sense::click() } else { Sense::hover() });
            let hv = en && resp.hovered();
            p.rect_filled(r, 6.0, if hv { Color32::from_rgb(0x3A, 0x42, 0x82) } else { Color32::from_rgb(0x2A, 0x31, 0x66) });
            p.rect_stroke(r, 6.0, Stroke::new(1.0, Color32::from_rgb(0xB9, 0xC0, 0xFF)));
            let t1 = text(&p, pos2(r.min.x + 14.0, r.center().y - 9.0), "새 버전", fb(13.0), pal().ink);
            text_line(&p, pos2(t1.max.x + 8.0, r.center().y - 9.0), &pending.as_ref().unwrap().describe(), f(13.0), pal().ink, 150.0);
            p.text(pos2(r.max.x - 14.0, r.center().y), Align2::RIGHT_CENTER, "업데이트  →", fb(13.0), pal().ink);
            if en {
                resp.clone().on_hover_cursor(CursorIcon::PointingHand);
            }
            if en && resp.clicked() {
                self.on_update_click();
            }
            y += 52.0;
        }
        let bottom = pr.max.y + 2.0;
        if info.changelog.is_empty() {
            text(&p, pos2(rx0, y), "기록 없음", f(13.0), pal().muted);
        }
        'entries: for (ei, entry) in info.changelog.iter().enumerate() {
            if y + 22.0 > bottom {
                break;
            }
            if ei > 0 {
                y += 8.0;
            }
            text(&p, pos2(rx0, y), &core::jstr(entry, "version"), mb(13.0), pal().ink);
            text(&p, pos2(rx0 + 50.0, y + 1.0), &core::jstr(entry, "date"), m(11.5), pal().muted);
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
            for (_key, items) in &groups {
                for item in items {
                    let reserve = if shown + 1 < total { 20.0 } else { 0.0 };
                    let lay = |rows: usize, t: &str| {
                        let mut job = egui::text::LayoutJob::single_section(t.to_string(), egui::TextFormat::simple(f(13.0), pal().ink));
                        job.wrap = egui::text::TextWrapping { max_width: rx1 - rx0 - 16.0, max_rows: rows, break_anywhere: false, overflow_character: Some('…') };
                        p.layout_job(job)
                    };
                    let mut g = lay(2, item);
                    if y + g.size().y + reserve > bottom {
                        g = lay(1, item);
                        if g.elided {
                            g = lay(1, item.split(" (").next().unwrap_or(item));
                        }
                    }
                    let gh = g.size().y;
                    if y + gh + reserve > bottom {
                        if y + 18.0 <= bottom {
                            text(&p, pos2(rx0 + 16.0, y), &format!("외 {}개", total - shown), f(13.0), pal().muted);
                        }
                        break 'entries;
                    }
                    for s in star_shape(pos2(rx0 + 5.0, y + 9.0), 3.5, pal().muted) {
                        p.add(s);
                    }
                    p.galley(pos2(rx0 + 16.0, y), g, pal().ink);
                    y += (gh + 3.0).max(20.0);
                    shown += 1;
                }
            }
        }

        let by = 390.0;
        p.line_segment([pos2(rx0, by - 2.0), pos2(rx1, by - 2.0)], Stroke::new(1.0, alpha(pal().ink, 0.12)));
        let labels = ["설정", "게임 폴더", "로그"];
        let ws: Vec<f32> = labels.iter().map(|l| action_width(ui, l, true)).collect();
        let x0 = rx0 - 8.0;
        let gap = (rx1 + 6.0 - x0 - ws.iter().sum::<f32>()) / 2.0;
        let mut x = x0;
        if star_action(ui, "settings", pos2(x, by), "설정", true, ready && !busy && !game_running && !overlay).0 {
            self.open_settings();
        }
        x += ws[0] + gap;
        if star_action(ui, "folder", pos2(x, by), "게임 폴더", true, !overlay).0 {
            sys::open_folder(&self.core.game_dir);
        }
        x += ws[1] + gap;
        if star_action(ui, "log", pos2(x, by), "로그", true, !overlay).0 {
            self.log_open = true;
            self.log_copied = false;
            let mut s = self.log_saving.lock().unwrap();
            if *s != 1 {
                *s = 0;
            }
        }
    }

    fn draw_settings(&mut self, ctx: &egui::Context) {
        let dim = ctx.layer_painter(LayerId::new(Order::Middle, Id::new("dim")));
        dim.rect_filled(Rect::from_min_size(Pos2::ZERO, vec2(W, H)), 0.0, Color32::from_rgba_unmultiplied(4, 6, 16, 170));
        let rect = Rect::from_min_size(pos2(200.0, 10.0), vec2(480.0, 462.0));
        let mut save = false;
        let mut cancel = false;
        let mut repair = false;
        let ram = self.core.ram_mb;
        let auto_gb = self.core.auto_memory_mb() / 1024;
        let server_set = !self.core.info().server.is_empty();
        egui::Area::new(Id::new("settings")).order(Order::Foreground).fixed_pos(rect.min).show(ctx, |ui| {
            let p = ui.painter().clone();
            let content = panel(&p, rect, "설정");
            ui.allocate_ui_at_rect(content, |ui| {
                ui.set_width(content.width());
                let d = self.settings.as_mut().unwrap();
                let _ = ram;
                let cx = content.min.x;
                let y0 = content.min.y;
                let sx = cx + 112.0;
                let mem_names: Vec<String> =
                    std::iter::once(format!("자동 ({}GB)", auto_gb)).chain((4..=d.max_gb).map(|g| format!("{}GB", g))).collect();
                d.mem = d.mem.min(mem_names.len() - 1);
                p.text(pos2(cx, y0 + 22.0), Align2::LEFT_CENTER, "메모리", f(14.0), pal().muted);
                let mv = mem_names[d.mem].clone();
                stepper(ui, "mem", Rect::from_min_max(pos2(sx, y0), pos2(content.max.x, y0 + 44.0)), &mv, &mut d.mem, mem_names.len());
                p.text(pos2(cx, y0 + 74.0), Align2::LEFT_CENTER, "게임 창 크기", f(14.0), pal().muted);
                let wv = WIN_NAMES[d.win].to_string();
                stepper(ui, "win", Rect::from_min_max(pos2(sx, y0 + 52.0), pos2(content.max.x, y0 + 96.0)), &wv, &mut d.win, WIN_NAMES.len());
                star_toggle(ui, "autojoin", Rect::from_min_max(pos2(cx - 2.0, y0 + 112.0), pos2(content.max.x, y0 + 152.0)), "실행 시 서버 바로 접속", &mut d.auto_join, server_set);
                star_toggle(ui, "shaders", Rect::from_min_max(pos2(cx - 2.0, y0 + 152.0), pos2(content.max.x, y0 + 192.0)), "셰이더 (Complementary Reimagined)", &mut d.shaders, true);
                p.text(pos2(cx + 28.0, y0 + 188.0), Align2::LEFT_TOP, "사양이 높습니다. 게임 안의 비디오 설정에서도 바꿀 수 있습니다.", f(12.5), pal().muted);
                star_toggle(ui, "keepopen", Rect::from_min_max(pos2(cx - 2.0, y0 + 212.0), pos2(content.max.x, y0 + 252.0)), "게임 실행 후 런처 열어 두기", &mut d.keep_open, true);
                let y = rect.max.y - 130.0;
                p.line_segment([pos2(content.min.x, rect.max.y - 82.0), pos2(content.max.x, rect.max.y - 82.0)], Stroke::new(1.0, alpha(pal().ink, 0.12)));
                let mut x = cx - 8.0;
                let (c1, r1) = star_action(ui, "acc", pos2(x, y), "계정 관리", true, true);
                if c1 {
                    self.core.open_prism(false);
                }
                x = r1.max.x + 12.0;
                let (c2, r2) = star_action(ui, "shfolder", pos2(x, y), "셰이더 폴더", true, true);
                if c2 {
                    sys::open_folder(&self.core.game_dir.join("shaderpacks"));
                }
                x = r2.max.x + 12.0;
                if star_action(ui, "repair", pos2(x, y), "파일 복구", true, true).0
                    && sys::message_yes_no(
                        "COSMOS",
                        "모든 모드와 퀘스트, 설정 파일을 팩 기본값으로 다시 맞춥니다.
직접 고친 퀘스트와 설정은 되돌아갑니다. 계속하시겠습니까?",
                    )
                {
                    repair = true;
                }
                let by = rect.max.y - 68.0;
                let sw = 120.0;
                let cw = action_width(ui, "취소", false);
                if star_action(ui, "cancel", pos2(content.max.x - sw - 12.0 - cw, by), "취소", false, true).0 {
                    cancel = true;
                }
                if primary_button(ui, "save", Rect::from_min_size(pos2(content.max.x - sw, by), vec2(sw, 44.0)), "저장", fb(14.0), true) {
                    save = true;
                }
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
        dim.rect_filled(Rect::from_min_size(Pos2::ZERO, vec2(W, H)), 0.0, Color32::from_rgba_unmultiplied(4, 6, 16, 170));
        let rect = Rect::from_min_size(pos2(80.0, 40.0), vec2(720.0, 400.0));
        let mut close = false;
        egui::Area::new(Id::new("log")).order(Order::Foreground).fixed_pos(rect.min).show(ctx, |ui| {
            let p = ui.painter().clone();
            let content = panel(&p, rect, "로그");
            ui.allocate_ui_at_rect(content, |ui| {
                ui.set_width(content.width());
                let mut txt = self.core.log_text();
                let well = Rect::from_min_max(content.min - vec2(0.0, 4.0), pos2(content.max.x, rect.max.y - 84.0));
                p.rect_filled(well, 6.0, if pal().dark { Color32::from_rgb(0x0C, 0x10, 0x26) } else { Color32::from_rgb(0xF4, 0xF6, 0xFF) });
                p.rect_stroke(well, 6.0, Stroke::new(1.0, alpha(pal().ink, 0.10)));
                if txt.trim().is_empty() {
                    p.text(well.center(), Align2::CENTER_CENTER, "로그 없음", f(13.0), pal().muted);
                }
                egui::ScrollArea::vertical().max_height(content.height() - 66.0).stick_to_bottom(true).show(ui, |ui| {
                    ui.add(egui::TextEdit::multiline(&mut txt).font(m(12.5)).desired_width(f32::INFINITY).desired_rows(16).frame(false).interactive(true));
                });
                let by = rect.max.y - 68.0;
                if star_action(ui, "logdir", pos2(content.min.x - 8.0, by), "로그 폴더 열기", true, true).0 {
                    sys::open_folder(&self.core.home);
                }
                let (copy, copy_r) = star_action(ui, "logcopy", pos2(content.min.x + 150.0, by), if self.log_copied { "복사됨" } else { "전체 복사" }, true, true);
                if copy {
                    let all = format!("{}
---- cosmos.log ----
{}", self.core.log_text(), self.core.log_file_text());
                    ui.output_mut(|o| o.copied_text = all);
                    self.log_copied = true;
                }
                let saving = *self.log_saving.lock().unwrap();
                let save_label = match saving {
                    1 => "저장 중",
                    2 => "바탕화면에 저장됨",
                    3 => "저장 실패",
                    _ => "로그 묶어 저장",
                };
                if saving == 1 {
                    ui.ctx().request_repaint_after(Duration::from_millis(200));
                }
                if star_action(ui, "logzip", pos2(copy_r.max.x + 12.0, by), save_label, true, saving != 1).0 {
                    *self.log_saving.lock().unwrap() = 1;
                    let core = self.core.clone();
                    let flag = self.log_saving.clone();
                    let ctx = ui.ctx().clone();
                    std::thread::spawn(move || {
                        let r = core.save_log_bundle();
                        let ok = match r {
                            Ok(p) => {
                                sys::reveal_file(&p);
                                2
                            }
                            Err(e) => {
                                core.log(format!("로그를 묶어 저장하지 못했습니다: {}", e));
                                3
                            }
                        };
                        *flag.lock().unwrap() = ok;
                        ctx.request_repaint();
                    });
                }
                if primary_button(ui, "logclose", Rect::from_min_size(pos2(content.max.x - 120.0, by), vec2(120.0, 44.0)), "닫기", fb(14.0), true) {
                    close = true;
                }
            });
        });
        if close || ctx.input(|i| i.key_pressed(egui::Key::Escape)) {
            self.log_open = false;
        }
    }
}

impl eframe::App for App {
    fn update(&mut self, ctx: &egui::Context, _frame: &mut eframe::Frame) {
        if self.t0.elapsed() < Duration::from_secs(2) {
            dark_title_bar();
        }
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
        let since = self.t0.elapsed().as_secs_f32();
        if motion_on() && since < 0.6 {
            let a = 1.0 - (since / 0.6);
            let a = a * a;
            ctx.layer_painter(LayerId::new(Order::Tooltip, Id::new("intro"))).rect_filled(Rect::from_min_size(Pos2::ZERO, vec2(W, H)), 0.0, alpha(pal().sky_top, a));
        }
        ctx.request_repaint_after(Duration::from_millis(50));
        let _ = util::own_version();
        let _ = Settings::default;
    }
}
