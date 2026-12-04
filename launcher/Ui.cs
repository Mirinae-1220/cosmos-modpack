// cosmos 런처 화면 - COSMOS 대시보드(dash.dalbitnest.com)와 같은 스타일
// 연보라-하늘 그라데이션, ✦ 별, 흰 창 + 검은 테두리 + 딱딱한 그림자, 고정폭 제목표
using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.IO;
using System.Linq;
using System.IO.Compression;
using System.Net.Sockets;
using System.Runtime.InteropServices;
using System.Reflection;
using System.Text;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows.Forms;

namespace Cosmos
{
    static class Theme
    {
        public static readonly Color BgA = Color.FromArgb(0xDE, 0xD4, 0xF7);
        public static readonly Color BgB = Color.FromArgb(0xC8, 0xDA, 0xFB);
        public static readonly Color Ink = Color.FromArgb(0x18, 0x18, 0x1B);
        public static readonly Color Muted = Color.FromArgb(0x52, 0x52, 0x5B);
        public static readonly Color Hair = Color.FromArgb(0xE4, 0xE4, 0xE7);
        public static readonly Color Paper = Color.White;
        public static readonly Color Note = Color.FromArgb(0xFF, 0xFB, 0xEB);
        public static readonly Color Green = Color.FromArgb(0x16, 0xA3, 0x4A);
        public static readonly Color Red = Color.FromArgb(0xEF, 0x44, 0x44);
        public static readonly Color Disabled = Color.FromArgb(0xA1, 0xA1, 0xAA);
        public const string FallbackSans = "Malgun Gothic";
        static FontFamily sans;
        static readonly PrivateFontCollection fonts = new PrivateFontCollection();
        static string mono;

        [DllImport("gdi32.dll")]
        static extern IntPtr AddFontMemResourceEx(IntPtr pbFont, uint cbFont, IntPtr pdv, ref uint pcFonts);

        public static void LoadFonts()
        {
            try
            {
                var asm = Assembly.GetExecutingAssembly();
                foreach (var name in new[] { "CosmosSans-Regular.ttf.gz", "CosmosSans-Bold.ttf.gz" })
                {
                    byte[] data;
                    using (var rs = asm.GetManifestResourceStream(name))
                    using (var gz = new GZipStream(rs, CompressionMode.Decompress))
                    using (var ms = new MemoryStream()) { gz.CopyTo(ms); data = ms.ToArray(); }
                    IntPtr mem = Marshal.AllocCoTaskMem(data.Length);
                    Marshal.Copy(data, 0, mem, data.Length);
                    fonts.AddMemoryFont(mem, data.Length);
                    uint n = 0;
                    AddFontMemResourceEx(mem, (uint)data.Length, IntPtr.Zero, ref n);
                }
                sans = fonts.Families.FirstOrDefault(f => f.Name == "COSMOS Sans");
            }
            catch { sans = null; }
        }

        public static Font SansFont(float size, FontStyle st = FontStyle.Regular, GraphicsUnit unit = GraphicsUnit.Point)
        {
            if (sans != null && sans.IsStyleAvailable(st)) return new Font(sans, size, st, unit);
            return new Font(FallbackSans, size, st, unit);
        }

        public static string Mono
        {
            get
            {
                if (mono == null)
                {
                    var have = new HashSet<string>(FontFamily.Families.Select(f => f.Name), StringComparer.OrdinalIgnoreCase);
                    mono = new[] { "Cascadia Mono", "Consolas", "D2Coding" }.FirstOrDefault(have.Contains) ?? "Courier New";
                }
                return mono;
            }
        }

        // ✦ 네 갈래 별 (COSMOS 아이콘과 같은 곡선)
        public static GraphicsPath Star(float cx, float cy, float r)
        {
            float k = r * 0.22f;
            var p = new GraphicsPath();
            PointF top = new PointF(cx, cy - r), right = new PointF(cx + r, cy), bottom = new PointF(cx, cy + r), left = new PointF(cx - r, cy);
            Quad(p, top, new PointF(cx + k, cy - k), right);
            Quad(p, right, new PointF(cx + k, cy + k), bottom);
            Quad(p, bottom, new PointF(cx - k, cy + k), left);
            Quad(p, left, new PointF(cx - k, cy - k), top);
            p.CloseFigure();
            return p;
        }

        static void Quad(GraphicsPath p, PointF a, PointF c, PointF b)
        {
            p.AddBezier(a, new PointF(a.X + 2f / 3 * (c.X - a.X), a.Y + 2f / 3 * (c.Y - a.Y)),
                new PointF(b.X + 2f / 3 * (c.X - b.X), b.Y + 2f / 3 * (c.Y - b.Y)), b);
        }

        // COSMOS 달 아이콘 (검은 타일 + 초승달 + 별 두 개)
        public static void Moon(Graphics g, RectangleF r)
        {
            float u = r.Width / 1024f;
            using (var b = new SolidBrush(Color.Black)) g.FillRectangle(b, r);
            Func<float, float> X = v => r.X + (v - 9) * u, Y = v => r.Y + (v - 15) * u;
            using (var w = new SolidBrush(Color.White)) g.FillEllipse(w, X(472 - 250), Y(532 - 250), 500 * u, 500 * u);
            using (var b = new SolidBrush(Color.Black)) g.FillEllipse(b, X(632 - 240), Y(442 - 240), 480 * u, 480 * u);
            using (var w = new SolidBrush(Color.White))
            using (var s1 = Star(X(712), Y(362), 92 * u))
            using (var s2 = Star(X(777), Y(582), 44 * u))
            {
                g.FillPath(w, s1);
                g.FillPath(w, s2);
            }
        }
    }

    interface IBackgroundPainter { void PaintBackgroundAt(Graphics g, Control child); }

    // 대시보드 버튼: Primary = 검정 바탕 흰 글씨, 보조 = 흰 바탕 + 검은 테두리 + 딱딱한 그림자
    class RetroButton : Button
    {
        public bool Primary;
        public float Shadow = 3;
        public Color Backdrop = Color.Empty;
        bool hover, down;

        public RetroButton()
        {
            SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.SupportsTransparentBackColor, true);
            FlatStyle = FlatStyle.Flat;
            FlatAppearance.BorderSize = 0;
            BackColor = Color.Transparent;
            Cursor = Cursors.Hand;
        }

        protected override void OnMouseEnter(EventArgs e) { hover = true; Invalidate(); base.OnMouseEnter(e); }
        protected override void OnMouseLeave(EventArgs e) { hover = false; down = false; Invalidate(); base.OnMouseLeave(e); }
        protected override void OnMouseDown(MouseEventArgs e) { down = true; Invalidate(); base.OnMouseDown(e); }
        protected override void OnMouseUp(MouseEventArgs e) { down = false; Invalidate(); base.OnMouseUp(e); }
        protected override void OnEnabledChanged(EventArgs e) { Invalidate(); base.OnEnabledChanged(e); }
        protected override void OnTextChanged(EventArgs e) { Invalidate(); base.OnTextChanged(e); }

        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            var bp = Parent as IBackgroundPainter;
            if (Backdrop != Color.Empty) g.Clear(Backdrop);
            else if (bp != null) bp.PaintBackgroundAt(g, this); else g.Clear(Parent != null ? Parent.BackColor : Theme.BgA);
            int sh = (int)Math.Round(Shadow);
            int off = down ? sh : 0;
            var face = new Rectangle(off, off, Width - sh - 1, Height - sh - 1);
            if (Enabled && !down)
                using (var b = new SolidBrush(Theme.Ink)) g.FillRectangle(b, new Rectangle(sh, sh, Width - sh, Height - sh));
            Color fill, fg;
            if (!Enabled) { fill = Primary ? Theme.Disabled : Color.FromArgb(0xF4, 0xF4, 0xF5); fg = Primary ? Color.White : Theme.Disabled; }
            else if (Primary) { fill = hover ? Color.FromArgb(0x3F, 0x3F, 0x46) : Theme.Ink; fg = Color.White; }
            else { fill = hover ? Color.FromArgb(0xF4, 0xF4, 0xF5) : Theme.Paper; fg = Theme.Ink; }
            using (var b = new SolidBrush(fill)) g.FillRectangle(b, face);
            using (var p = new Pen(Enabled ? Theme.Ink : Theme.Disabled)) g.DrawRectangle(p, face);
            TextRenderer.DrawText(g, Text, Font, face, fg, TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter | TextFormatFlags.SingleLine);
            if (Focused && ShowFocusCues)
            {
                var f = face; f.Inflate(-4, -4);
                using (var p = new Pen(Primary ? Color.White : Theme.Ink) { DashStyle = DashStyle.Dot }) g.DrawRectangle(p, f);
            }
        }
    }

    // ------------------------------------------------------------------ 서버 상태 (Minecraft Server List Ping)
    class PingResult
    {
        public bool Online;
        public int Players, Max, LatencyMs;
        public string Version = "";
        public List<string> Names = new List<string>();
    }

    static class ServerPing
    {
        public static PingResult Query(string address, int timeoutMs)
        {
            var res = new PingResult();
            if (string.IsNullOrEmpty(address)) return res;
            string host = address;
            int port = 25565;
            int colon = address.LastIndexOf(':');
            if (colon > 0 && address.IndexOf(']') < colon)
            {
                int p;
                if (int.TryParse(address.Substring(colon + 1), out p)) { port = p; host = address.Substring(0, colon); }
            }
            try
            {
                var sw = Stopwatch.StartNew();
                using (var tcp = new TcpClient())
                {
                    var ar = tcp.BeginConnect(host, port, null, null);
                    if (!ar.AsyncWaitHandle.WaitOne(timeoutMs)) return res;
                    tcp.EndConnect(ar);
                    tcp.ReceiveTimeout = timeoutMs;
                    tcp.SendTimeout = timeoutMs;
                    var s = tcp.GetStream();
                    var hs = new List<byte>();
                    hs.AddRange(VarInt(0));
                    hs.AddRange(VarInt(767));
                    byte[] hb = Encoding.UTF8.GetBytes(host);
                    hs.AddRange(VarInt(hb.Length));
                    hs.AddRange(hb);
                    hs.Add((byte)(port >> 8));
                    hs.Add((byte)(port & 0xFF));
                    hs.AddRange(VarInt(1));
                    var pkt = new List<byte>(VarInt(hs.Count));
                    pkt.AddRange(hs);
                    pkt.Add(1); pkt.Add(0);
                    s.Write(pkt.ToArray(), 0, pkt.Count);
                    ReadVarInt(s); ReadVarInt(s);
                    int len = ReadVarInt(s);
                    var buf = new byte[len];
                    int got = 0;
                    while (got < len)
                    {
                        int n = s.Read(buf, got, len - got);
                        if (n <= 0) throw new IOException("closed");
                        got += n;
                    }
                    res.LatencyMs = (int)sw.ElapsedMilliseconds;
                    var json = new JavaScriptSerializer().Deserialize<Dictionary<string, object>>(Encoding.UTF8.GetString(buf));
                    res.Online = true;
                    var ver = json.ContainsKey("version") ? json["version"] as Dictionary<string, object> : null;
                    if (ver != null && ver.ContainsKey("name")) res.Version = Convert.ToString(ver["name"]);
                    var pl = json.ContainsKey("players") ? json["players"] as Dictionary<string, object> : null;
                    if (pl != null)
                    {
                        res.Players = Convert.ToInt32(pl["online"]);
                        res.Max = Convert.ToInt32(pl["max"]);
                        var sample = pl.ContainsKey("sample") ? pl["sample"] as ArrayList : null;
                        if (sample != null)
                            foreach (var o in sample)
                            {
                                var d = o as Dictionary<string, object>;
                                if (d != null && d.ContainsKey("name")) res.Names.Add(Convert.ToString(d["name"]));
                            }
                    }
                }
            }
            catch { res.Online = false; }
            return res;
        }

        static byte[] VarInt(int v)
        {
            var b = new List<byte>();
            uint u = (uint)v;
            do
            {
                byte x = (byte)(u & 0x7F);
                u >>= 7;
                if (u != 0) x |= 0x80;
                b.Add(x);
            } while (u != 0);
            return b.ToArray();
        }

        static int ReadVarInt(Stream s)
        {
            int n = 0, shift = 0;
            while (true)
            {
                int b = s.ReadByte();
                if (b < 0) throw new IOException("closed");
                n |= (b & 0x7F) << shift;
                if ((b & 0x80) == 0) return n;
                shift += 7;
                if (shift > 35) throw new IOException("bad varint");
            }
        }
    }

    // ------------------------------------------------------------------ 메인 창
    class MainForm : Form, IBackgroundPainter
    {
        readonly Core core;
        readonly bool noInstall;
        readonly float s;
        readonly RetroButton play, settingsBtn, folderBtn, detailsBtn, updateBtn;
        readonly System.Windows.Forms.Timer repaint, pingTimer, updateTimer;
        UpdateInfo pendingUpdate;
        bool checking, gameRunning;
        readonly System.Windows.Forms.Timer gameTimer;
        readonly StringBuilder logBuf = new StringBuilder();
        Bitmap bgCache;

        volatile string statusText = "준비 중";
        volatile bool statusError;
        double progress = -1; // -1 숨김, -2 진행 중(움직임), 0~1 진행률
        bool busy, ready, dirty, closingOk;
        int tick;
        PingResult ping;
        bool pinging;

        public MainForm(Core core, bool noInstall)
        {
            this.core = core;
            this.noInstall = noInstall;
            using (var g = CreateGraphics()) s = g.DpiX / 96f;

            string logFile = Path.Combine(core.Home, "cosmos.log");
            core.Log = delegate(string line)
            {
                try
                {
                    lock (logBuf)
                    {
                        logBuf.AppendLine(DateTime.Now.ToString("HH:mm:ss ") + line);
                        Directory.CreateDirectory(core.Home);
                        File.AppendAllText(logFile, DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss ") + line + Environment.NewLine, new UTF8Encoding(false));
                    }
                }
                catch { }
            };
            core.Status = delegate(string t) { statusText = t; statusError = false; dirty = true; };
            core.Progress = delegate(double p) { progress = p; dirty = true; };

            Text = "COSMOS";
            AutoScaleMode = AutoScaleMode.None;
            FormBorderStyle = FormBorderStyle.FixedSingle;
            MaximizeBox = false;
            StartPosition = FormStartPosition.CenterScreen;
            ClientSize = new Size(S(880), S(482));
            BackColor = Theme.BgA;
            ForeColor = Theme.Ink;
            Font = F(13);
            DoubleBuffered = true;
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.ResizeRedraw, true);
            try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }

            play = new RetroButton { Primary = true, Text = "플레이  →", Bounds = Face(486, 224, 352, 58, 4), Font = F(20, FontStyle.Bold), Shadow = S(4), Enabled = false, Backdrop = Theme.Paper };
            settingsBtn = new RetroButton { Text = "설정", Bounds = Face(468, 406, 120, 40, 3), Font = F(14), Shadow = S(3), Enabled = false };
            folderBtn = new RetroButton { Text = "게임 폴더", Bounds = Face(602, 406, 120, 40, 3), Font = F(14), Shadow = S(3) };
            detailsBtn = new RetroButton { Text = "기록", Bounds = Face(736, 406, 120, 40, 3), Font = F(14), Shadow = S(3) };
            updateBtn = new RetroButton { Text = "업데이트 확인", Bounds = Face(744, 9, 112, 28, 2), Font = F(13), Shadow = S(2) };
            Controls.AddRange(new Control[] { play, settingsBtn, folderBtn, detailsBtn, updateBtn });
            updateBtn.Click += delegate { OnUpdateClick(); };

            play.Click += delegate { OnPlay(); };
            settingsBtn.Click += delegate { OpenSettings(); };
            folderBtn.Click += delegate
            {
                Directory.CreateDirectory(core.GameDir);
                Process.Start("explorer.exe", "\"" + core.GameDir + "\"");
            };
            detailsBtn.Click += delegate { ShowLog(); };

            repaint = new System.Windows.Forms.Timer { Interval = 80 };
            repaint.Tick += delegate
            {
                if (progress == -2) { tick++; dirty = true; }
                if (dirty) { dirty = false; UpdateControls(); Invalidate(); }
            };
            repaint.Start();
            pingTimer = new System.Windows.Forms.Timer { Interval = 20000 };
            pingTimer.Tick += delegate { RefreshPing(); };
            Activated += delegate { if (ready) RefreshPing(); };
            // 3초마다 게임이 켜져 있는지 확인, 게임을 끄면 미뤄 둔 업데이트를 바로 한다
            gameTimer = new System.Windows.Forms.Timer { Interval = 3000 };
            gameTimer.Tick += delegate
            {
                bool now = core.GameRunning();
                if (now != gameRunning)
                {
                    gameRunning = now;
                    dirty = true;
                    if (!now && core.DeferredSync && !busy) StartSync(false);
                }
            };
            updateTimer = new System.Windows.Forms.Timer { Interval = 10 * 60 * 1000 };
            updateTimer.Tick += delegate { CheckUpdates(false); };

            Shown += delegate
            {
                pingTimer.Start(); RefreshPing();
                updateTimer.Start();
                gameRunning = core.GameRunning();
                gameTimer.Start();
                StartSync(false);
            };
            FormClosing += delegate(object o, FormClosingEventArgs e)
            {
                if (busy && !core.PendingSelfUpdate && !closingOk &&
                    MessageBox.Show(this, "작업 중입니다. 정말 닫으시겠습니까?", "COSMOS", MessageBoxButtons.YesNo) != DialogResult.Yes)
                    e.Cancel = true;
            };
        }

        int S(float v) { return (int)Math.Round(v * s); }
        Rectangle R(float x, float y, float w, float h) { return new Rectangle(S(x), S(y), S(w), S(h)); }
        Rectangle Face(float x, float y, float w, float h, float shadow) { int sh = S(shadow); return new Rectangle(S(x), S(y), S(w) + sh + 1, S(h) + sh + 1); }
        Font F(float px, FontStyle st = FontStyle.Regular) { return Theme.SansFont(px * s, st, GraphicsUnit.Pixel); }
        Font M(float px, FontStyle st = FontStyle.Regular) { return new Font(Theme.Mono, px * s, st, GraphicsUnit.Pixel); }

        void Ui(Action a)
        {
            if (IsDisposed) return;
            if (InvokeRequired) { try { BeginInvoke(a); } catch { } }
            else a();
        }

        void SetStatus(string t, bool error) { statusText = t; statusError = error; dirty = true; }

        void UpdateControls()
        {
            play.Enabled = ready && !busy && !gameRunning;
            settingsBtn.Enabled = ready && !busy && !gameRunning;
            updateBtn.Enabled = !busy && !checking;
            string ut = pendingUpdate != null && pendingUpdate.Any ? "지금 업데이트" : (checking ? "확인 중" : "업데이트 확인");
            if (updateBtn.Text != ut) updateBtn.Text = ut;
            updateBtn.Primary = pendingUpdate != null && pendingUpdate.Any;
            string want = gameRunning ? "게임 실행 중" : (busy && ready ? "실행 중" : "플레이  →");
            if (play.Text != want) play.Text = want;
        }

        // ---------------- 배경 (그라데이션 + 점 + ✦)
        public void PaintBackgroundAt(Graphics g, Control child)
        {
            EnsureBg();
            g.DrawImage(bgCache, new Rectangle(-child.Left, -child.Top, bgCache.Width, bgCache.Height));
        }

        void EnsureBg()
        {
            if (bgCache != null && bgCache.Size == ClientSize) return;
            if (bgCache != null) bgCache.Dispose();
            bgCache = new Bitmap(Math.Max(1, ClientSize.Width), Math.Max(1, ClientSize.Height));
            using (var g = Graphics.FromImage(bgCache))
            {
                g.SmoothingMode = SmoothingMode.AntiAlias;
                var rc = new Rectangle(Point.Empty, ClientSize);
                using (var lg = new LinearGradientBrush(rc, Theme.BgA, Theme.BgB, 25f)) g.FillRectangle(lg, rc);
                var rnd = new Random(20261205);
                using (var dot = new SolidBrush(Color.FromArgb(150, Theme.Ink)))
                    for (int i = 0; i < 70; i++)
                    {
                        float x = (float)rnd.NextDouble() * rc.Width, y = (float)rnd.NextDouble() * rc.Height, r = S(rnd.Next(2, 4));
                        g.FillEllipse(dot, x, y, r, r);
                    }
                float[][] stars = { new float[] { 454, 300, 8 }, new float[] { 18, 330, 7 }, new float[] { 300, 466, 8 }, new float[] { 640, 467, 6 }, new float[] { 869, 250, 6 }, new float[] { 454, 150, 5 } };
                using (var b = new SolidBrush(Theme.Ink))
                    foreach (var st in stars)
                        using (var p = Theme.Star(S(st[0]), S(st[1]), S(st[2]))) g.FillPath(b, p);
            }
        }

        protected override void OnPaintBackground(PaintEventArgs e)
        {
            EnsureBg();
            e.Graphics.DrawImageUnscaled(bgCache, 0, 0);
        }

        // 대시보드 창: 그림자 + 흰 바탕 + 검은 테두리 + 줄무늬 제목표
        Rectangle Window(Graphics g, Rectangle r, string label, bool dark, Color? fill = null)
        {
            int sh = S(5);
            using (var b = new SolidBrush(Theme.Ink)) g.FillRectangle(b, r.X + sh, r.Y + sh, r.Width, r.Height);
            using (var b = new SolidBrush(fill ?? Theme.Paper)) g.FillRectangle(b, r);
            using (var p = new Pen(Theme.Ink)) g.DrawRectangle(p, r);
            int th = S(22);
            var bar = new Rectangle(r.X, r.Y, r.Width, th);
            using (var p = new Pen(Theme.Ink)) g.DrawLine(p, bar.X, bar.Bottom, bar.Right, bar.Bottom);
            using (var f = M(11, FontStyle.Bold))
            {
                var sz = TextRenderer.MeasureText(g, Spaced(label), f, Size.Empty, TextFormatFlags.NoPadding);
                int lw = sz.Width + S(22), lx = r.X + (r.Width - lw) / 2;
                var lab = new Rectangle(lx, bar.Y + S(3), lw, th - S(6));
                // 줄무늬
                using (var p = new Pen(Theme.Ink))
                    for (int i = 0; i < 4; i++)
                    {
                        int yy = bar.Y + S(6) + i * S(3);
                        g.DrawLine(p, bar.X + S(22), yy, lab.X - S(6), yy);
                        g.DrawLine(p, lab.Right + S(6), yy, bar.Right - S(22), yy);
                    }
                using (var p = new Pen(Theme.Ink))
                {
                    g.DrawRectangle(p, bar.X + S(6), bar.Y + S(6), S(10), S(10));
                    g.DrawRectangle(p, bar.Right - S(16), bar.Y + S(6), S(10), S(10));
                }
                using (var b = new SolidBrush(dark ? Theme.Ink : Theme.Paper)) g.FillRectangle(b, lab);
                if (!dark) using (var p = new Pen(Theme.Ink)) g.DrawRectangle(p, lab);
                TextRenderer.DrawText(g, Spaced(label), f, lab, dark ? Color.White : Theme.Ink,
                    TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter | TextFormatFlags.NoPadding);
            }
            return new Rectangle(r.X + S(18), bar.Bottom + S(14), r.Width - S(36), r.Bottom - bar.Bottom - S(28));
        }

        static string Spaced(string t) { return string.Join(" ", t.Select(c => c.ToString()).ToArray()); }

        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;

            using (var p = new Pen(Theme.Ink)) g.DrawLine(p, 0, S(44), ClientSize.Width, S(44));
            using (var b = new SolidBrush(Theme.Ink))
            using (var st = Theme.Star(S(24), S(22), S(7))) g.FillPath(b, st);
            using (var f = F(16, FontStyle.Bold)) Txt(g, "COSMOS", f, Theme.Ink, S(36), S(12));
            using (var f = M(12))
            {
                string right = "PACK " + core.PackVersion + "   LAUNCHER " + Assembly.GetExecutingAssembly().GetName().Version.ToString(3);
                var sz = TextRenderer.MeasureText(g, right, f, Size.Empty, TextFormatFlags.NoPadding);
                Txt(g, right, f, Theme.Ink, S(730) - sz.Width, S(15));
            }
            if (pendingUpdate != null && pendingUpdate.Any)
                using (var f = F(14, FontStyle.Bold))
                using (var b = new SolidBrush(Theme.Ink))
                using (var st = Theme.Star(S(136), S(22), S(5)))
                {
                    g.FillPath(b, st);
                    Txt(g, "업데이트 있음  " + pendingUpdate.Describe(), f, Theme.Ink, S(146), S(13));
                }

            var c1 = Window(g, R(36, 64, 400, 140), "SERVER.SYS", false);
            string addr = core.ServerAddress;
            Color dot; string head, sub2 = "", names = null;
            if (string.IsNullOrEmpty(addr)) { dot = Theme.Disabled; head = "서버 주소 없음"; }
            else if (ping == null) { dot = Theme.Disabled; head = "확인 중"; sub2 = addr; }
            else if (ping.Online)
            {
                dot = Theme.Green;
                head = "온라인  " + ping.Players + " / " + ping.Max + "명";
                sub2 = addr + "   " + ping.LatencyMs + "ms";
                names = ping.Names.Count > 0 ? string.Join(", ", ping.Names) : (ping.Players == 0 ? "없음" : "");
            }
            else { dot = Theme.Red; head = "꺼짐"; sub2 = addr; }
            using (var b = new SolidBrush(dot)) g.FillRectangle(b, c1.X, c1.Y + S(8), S(12), S(12));
            using (var f = F(22, FontStyle.Bold)) Txt(g, head, f, Theme.Ink, c1.X + S(22), c1.Y - S(2));
            using (var f = M(13)) Box(g, sub2, f, Theme.Muted, new Rectangle(c1.X, c1.Y + S(34), c1.Width, S(20)));
            using (var p = new Pen(Theme.Hair)) g.DrawLine(p, c1.X, c1.Y + S(62), c1.Right, c1.Y + S(62));
            if (names != null)
            {
                using (var f = M(12, FontStyle.Bold)) Txt(g, "접속자", f, Theme.Muted, c1.X, c1.Y + S(74));
                using (var f = F(14)) Box(g, names, f, Theme.Ink, new Rectangle(c1.X + S(56), c1.Y + S(71), c1.Width - S(56), S(22)));
            }

            bool hasNotice = !string.IsNullOrEmpty(core.Notice);
            var c2 = Window(g, R(36, 228, 400, 218), hasNotice ? "NOTICE.TXT" : "UPDATE.LOG", false);
            int y = c2.Y;
            if (hasNotice)
            {
                using (var f = F(13))
                {
                    int lh = S(20);
                    var lines = WrapWords(g, core.Notice, f, c2.Width);
                    if (lines.Count > 3) { lines = lines.Take(3).ToList(); lines[2] = lines[2] + "…"; }
                    foreach (var line in lines) { Txt(g, line, f, Theme.Ink, c2.X, y); y += lh; }
                    y += S(10);
                }
                using (var p = new Pen(Theme.Hair)) g.DrawLine(p, c2.X, y, c2.Right, y);
                y += S(10);
            }
            int bottom = c2.Bottom;
            if (hasNotice)
                using (var f = M(12, FontStyle.Bold)) { Txt(g, "UPDATE.LOG", f, Theme.Ink, c2.X, y); y += S(24); }
            using (var fh = M(12, FontStyle.Bold))
            using (var fk = M(12, FontStyle.Bold))
            using (var f = F(13))
            {
                if (core.Changelog.Count == 0) Txt(g, "기록 없음", f, Theme.Muted, c2.X, y);
                for (int ei = 0; ei < core.Changelog.Count; ei++)
                {
                    int need = (ei > 0 ? S(8) : 0) + S(22) + S(20) + S(20);
                    if (y + need > bottom) break;
                    var entry = core.Changelog[ei];
                    if (ei > 0) y += S(8);
                    Txt(g, Core.Str(entry, "version") + "   " + Core.Str(entry, "date"), fh, Theme.Ink, c2.X, y);
                    y += S(22);
                    var groups = new List<KeyValuePair<string, List<string>>>();
                    var ch = entry.ContainsKey("changes") ? entry["changes"] as ArrayList : null;
                    if (ch != null)
                        foreach (var o in ch)
                        {
                            string line = Convert.ToString(o), key = "", val = line;
                            int colon = line.IndexOf(": ");
                            if (colon > 0 && colon <= 6) { key = line.Substring(0, colon); val = line.Substring(colon + 2); }
                            var grp = groups.FirstOrDefault(x => x.Key == key);
                            if (grp.Value == null) { grp = new KeyValuePair<string, List<string>>(key, new List<string>()); groups.Add(grp); }
                            grp.Value.Add(val);
                        }
                    int shown = 0, total = groups.Sum(x => x.Value.Count);
                    foreach (var grp in groups)
                    {
                        if (y + (grp.Key != "" ? S(40) : S(20)) > bottom) break;
                        if (grp.Key != "") { Txt(g, grp.Key, fk, Theme.Muted, c2.X, y); y += S(20); }
                        foreach (var item in grp.Value)
                        {
                            if (y + S(20) > bottom) break;
                            bool last = y + S(40) > bottom && shown < total - 1;
                            if (last) { Txt(g, "외 " + (total - shown) + "개", f, Theme.Muted, c2.X + S(14), y); y = bottom; break; }
                            Box(g, "✦ " + item, f, Theme.Ink, new Rectangle(c2.X + S(14), y, c2.Width - S(14), S(20)));
                            y += S(20);
                            shown++;
                        }
                    }
                }
            }

            var c3 = Window(g, R(468, 64, 388, 318), "COSMOS.EXE", true);
            Theme.Moon(g, new RectangleF(c3.X, c3.Y, S(64), S(64)));
            using (var f = F(28, FontStyle.Bold)) Txt(g, "COSMOS 서버", f, Theme.Ink, c3.X + S(80), c3.Y + S(14));
            using (var p = new Pen(Theme.Hair)) g.DrawLine(p, c3.X, c3.Y + S(80), c3.Right, c3.Y + S(80));
            string acc = core.AccountName();
            using (var f = M(12, FontStyle.Bold)) Txt(g, "계정", f, Theme.Muted, c3.X, c3.Y + S(95));
            using (var f = F(15, FontStyle.Bold))
                Box(g, acc ?? "없음", f, acc != null ? Theme.Ink : Theme.Muted, new Rectangle(c3.X + S(44), c3.Y + S(92), c3.Width - S(44), S(22)));
            if (progress != -1)
            {
                int n = 20, gap = S(3);
                int cw = (c3.Width - S(52) - gap * (n - 1)) / n, ch = S(10), y0 = S(296);
                int filled = progress >= 0 ? (int)Math.Round(Math.Max(0, Math.Min(1, progress)) * n) : -1;
                for (int i = 0; i < n; i++)
                {
                    var cell = new Rectangle(c3.X + i * (cw + gap), y0, cw, ch);
                    bool on = filled >= 0 ? i < filled : (i >= (tick % (n + 4)) - 4 && i < (tick % (n + 4)));
                    using (var b = new SolidBrush(on ? Theme.Ink : Theme.Paper)) g.FillRectangle(b, cell);
                    using (var p = new Pen(Theme.Ink)) g.DrawRectangle(p, cell);
                }
                if (filled >= 0)
                    using (var f = M(12)) Txt(g, ((int)(progress * 100)) + "%", f, Theme.Ink, c3.Right - S(40), y0 - S(3));
            }
            using (var f = F(14))
                Box(g, statusText, f, statusError ? Theme.Red : Theme.Ink, new Rectangle(c3.X, S(318), c3.Width, S(42)), true);
        }

        static List<string> WrapWords(Graphics g, string text, Font f, int width)
        {
            var result = new List<string>();
            foreach (var para in (text ?? "").Replace("\r", "").Split('\n'))
            {
                string line = "";
                foreach (var word in para.Split(' '))
                {
                    string next = line.Length == 0 ? word : line + " " + word;
                    if (line.Length > 0 && TextRenderer.MeasureText(g, next, f, Size.Empty, TextFormatFlags.NoPadding).Width > width)
                    {
                        result.Add(line);
                        line = word;
                    }
                    else line = next;
                }
                result.Add(line);
            }
            return result;
        }

        static void Txt(Graphics g, string t, Font f, Color c, int x, int y)
        {
            TextRenderer.DrawText(g, t ?? "", f, new Point(x, y), c, TextFormatFlags.NoPadding);
        }

        static void Box(Graphics g, string t, Font f, Color c, Rectangle box, bool wrap = false)
        {
            var flags = TextFormatFlags.NoPadding | TextFormatFlags.EndEllipsis | (wrap ? TextFormatFlags.WordBreak : TextFormatFlags.SingleLine);
            TextRenderer.DrawText(g, t ?? "", f, box, c, flags);
        }

        // ---------------- 동작
        void StartSync(bool full)
        {
            if (busy) return;
            busy = true;
            dirty = true;
            var t = new Thread(delegate()
            {
                bool ok = false;
                try
                {
                    if (!noInstall) core.SelfInstall();
                    ok = core.Sync(full);
                }
                catch (Exception ex)
                {
                    core.Log("오류가 발생했습니다: " + ex.Message);
                    SetStatus("문제가 생겼습니다: " + ex.Message, true);
                    progress = -1;
                }
                Ui(delegate
                {
                    busy = false;
                    if (core.PendingSelfUpdate) { closingOk = true; Close(); return; }
                    ready = ok;
                    if (ok) progress = -1;
                    pendingUpdate = null;
                    dirty = true;
                });
            });
            t.IsBackground = true;
            t.Start();
        }

        void RefreshPing()
        {
            string addr = core.ServerAddress;
            if (pinging || string.IsNullOrEmpty(addr)) return;
            pinging = true;
            ThreadPool.QueueUserWorkItem(delegate
            {
                var r = ServerPing.Query(addr, 4000);
                Ui(delegate { ping = r; pinging = false; dirty = true; });
            });
        }

        void OnUpdateClick()
        {
            if (busy || checking) return;
            if (pendingUpdate != null && pendingUpdate.Any)
            {
                if (core.GameRunning() && pendingUpdate.Pack != null && pendingUpdate.Launcher == null)
                {
                    SetStatus("게임이 켜져 있습니다. 게임을 끈 뒤 업데이트해 주십시오.", true);
                    return;
                }
                SetStatus("업데이트 중", false);
                StartSync(false);
                return;
            }
            CheckUpdates(true);
        }

        void CheckUpdates(bool manual)
        {
            if (busy || checking) return;
            checking = true;
            dirty = true;
            if (manual) SetStatus("업데이트 확인 중", false);
            ThreadPool.QueueUserWorkItem(delegate
            {
                UpdateInfo info = null;
                string err = null;
                try { info = core.CheckRemote(); }
                catch (Exception ex) { err = ex.Message; }
                Ui(delegate
                {
                    checking = false;
                    if (err != null) { if (manual) SetStatus("업데이트를 확인하지 못했습니다: " + err, true); }
                    else
                    {
                        pendingUpdate = info;
                        if (info.Any)
                        {
                            core.Log("새 업데이트가 있습니다: " + info.Describe());
                            SetStatus("업데이트 있음  " + info.Describe(), false);
                        }
                        else if (manual) SetStatus("최신", false);
                    }
                    dirty = true;
                });
            });
        }

        void OnPlay()
        {
            if (busy) return;
            bool needLogin = core.AccountName() == null;
            if (needLogin)
            {
                var ans = MessageBox.Show(this,
                    "처음 한 번은 Microsoft 계정으로 로그인해야 합니다.\n\n" +
                    "확인을 누르면 Prism Launcher 창이 열립니다. 'Microsoft 계정 추가'를 눌러 로그인해 주십시오.\n" +
                    "로그인이 끝나면 COSMOS가 알아서 그 창을 닫고 게임을 시작합니다.",
                    "COSMOS 첫 로그인", MessageBoxButtons.OKCancel, MessageBoxIcon.Information);
                if (ans != DialogResult.OK) return;
            }
            busy = true;
            dirty = true;
            var t = new Thread(delegate()
            {
                try
                {
                    if (needLogin)
                    {
                        SetStatus("로그인 대기 (Prism 창)", false);
                        progress = -2;
                        if (!core.LoginAndWait())
                        {
                            SetStatus("로그인이 끝나지 않았습니다. 다시 플레이를 눌러 주십시오.", true);
                            progress = -1;
                            Ui(delegate { busy = false; dirty = true; });
                            return;
                        }
                        core.Log("로그인을 확인했습니다: " + core.AccountName());
                    }
                    SetStatus("게임 시작 중 (처음에는 몇 분)", false);
                    progress = -2;
                    var result = core.LaunchAndWait();
                    if (result == LaunchResult.Started)
                    {
                        SetStatus("게임 시작됨", false);
                        progress = -1;
                        Thread.Sleep(1500);
                        Ui(delegate { closingOk = true; Close(); });
                        return;
                    }
                    SetStatus(result == LaunchResult.Timeout
                        ? "게임 창이 아직 보이지 않습니다. 조금 더 기다리시거나 '기록'을 확인해 주십시오."
                        : "게임이 켜지지 않았습니다. '기록'에서 내용을 확인해 주십시오.", true);
                    progress = -1;
                }
                catch (Exception ex)
                {
                    core.Log("실행 중 오류가 발생했습니다: " + ex.Message);
                    SetStatus("실행 중 문제가 생겼습니다: " + ex.Message, true);
                    progress = -1;
                }
                Ui(delegate { busy = false; dirty = true; });
            });
            t.IsBackground = true;
            t.Start();
        }

        void OpenSettings()
        {
            using (var f = new SettingsForm(core))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                {
                    try { core.ApplySettings(); SetStatus("설정 저장됨", false); }
                    catch (Exception ex) { SetStatus("설정을 저장하지 못했습니다: " + ex.Message, true); }
                    if (f.RepairRequested) StartSync(true);
                }
            }
            dirty = true;
        }

        void ShowLog()
        {
            string text;
            lock (logBuf) text = logBuf.ToString();
            var f = new Form
            {
                Text = "COSMOS 기록", StartPosition = FormStartPosition.CenterParent, Size = new Size(S(720), S(480)),
                BackColor = Theme.Paper, Font = Theme.SansFont(10f), ShowInTaskbar = false
            };
            var box = new TextBox
            {
                Multiline = true, ReadOnly = true, ScrollBars = ScrollBars.Both, WordWrap = false, Dock = DockStyle.Fill,
                BackColor = Theme.Paper, ForeColor = Theme.Ink, BorderStyle = BorderStyle.None, Text = text, Font = new Font(Theme.Mono, 9f)
            };
            var bar = new FlowLayoutPanel { Dock = DockStyle.Bottom, AutoSize = true, Padding = new Padding(10), BackColor = Color.FromArgb(0xF4, 0xF4, 0xF5), FlowDirection = FlowDirection.RightToLeft };
            var copy = SettingsForm.Btn("전체 복사");
            var open = SettingsForm.Btn("로그 폴더 열기");
            copy.Click += delegate
            {
                string all = text;
                try { all += "\r\n---- cosmos.log ----\r\n" + File.ReadAllText(Path.Combine(core.Home, "cosmos.log")); } catch { }
                Clipboard.SetText(all);
                copy.Text = "복사됨";
            };
            open.Click += delegate { Process.Start("explorer.exe", "\"" + core.Home + "\""); };
            bar.Controls.Add(copy);
            bar.Controls.Add(open);
            f.Controls.Add(box);
            f.Controls.Add(bar);
            box.Select(box.TextLength, 0);
            f.Show(this);
        }
    }

    // ------------------------------------------------------------------ 설정 창
    class SettingsForm : Form
    {
        readonly Core core;
        readonly ComboBox mem, win;
        readonly CheckBox join, shaders;
        public bool RepairRequested;

        static readonly string[] WinKeys = { "default", "1280x720", "1600x900", "1920x1080", "max" };
        static readonly string[] WinNames = { "기본 (854×480)", "1280×720", "1600×900", "1920×1080", "최대화" };

        public static Button Btn(string text)
        {
            var b = new Button { Text = text, AutoSize = true, FlatStyle = FlatStyle.Flat, BackColor = Theme.Paper, ForeColor = Theme.Ink, Padding = new Padding(8, 3, 8, 3), Margin = new Padding(0, 0, 8, 0), Cursor = Cursors.Hand };
            b.FlatAppearance.BorderColor = Theme.Ink;
            b.FlatAppearance.MouseOverBackColor = Color.FromArgb(0xF4, 0xF4, 0xF5);
            return b;
        }

        public SettingsForm(Core core)
        {
            this.core = core;
            Text = "COSMOS 설정";
            FormBorderStyle = FormBorderStyle.FixedDialog;
            MaximizeBox = MinimizeBox = false;
            StartPosition = FormStartPosition.CenterParent;
            AutoSize = true;
            AutoSizeMode = AutoSizeMode.GrowAndShrink;
            BackColor = Theme.Paper;
            ForeColor = Theme.Ink;
            Font = Theme.SansFont(10.5f);
            Padding = new Padding(20);
            ShowInTaskbar = false;
            try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }

            var st = core.Settings;
            var table = new TableLayoutPanel { AutoSize = true, ColumnCount = 2, BackColor = BackColor, Location = new Point(20, 16) };
            table.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
            table.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));

            var head = new Label { Text = "✦ 게임 설정", AutoSize = true, Font = Theme.SansFont(13f, FontStyle.Bold), Margin = new Padding(0, 0, 0, 10) };
            table.Controls.Add(head, 0, 0); table.SetColumnSpan(head, 2); table.RowCount = 1;

            mem = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 240, FlatStyle = FlatStyle.Flat };
            mem.Items.Add("자동 (" + (core.AutoMemoryMb() / 1024) + "GB)");
            int maxGb = Math.Max(4, Math.Min(16, core.RamMb / 1024 - 2));
            for (int gb = 4; gb <= maxGb; gb++) mem.Items.Add(gb + "GB");
            mem.SelectedIndex = st.MemoryGB >= 4 && st.MemoryGB <= maxGb ? st.MemoryGB - 3 : 0;

            win = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 240, FlatStyle = FlatStyle.Flat };
            win.Items.AddRange(WinNames);
            win.SelectedIndex = Math.Max(0, Array.IndexOf(WinKeys, st.Window));

            join = new CheckBox { Text = "실행 시 서버 바로 접속", AutoSize = true, Checked = st.AutoJoin, Enabled = !string.IsNullOrEmpty(core.ServerAddress), Margin = new Padding(0, 10, 0, 2) };
            shaders = new CheckBox { Text = "셰이더 (Complementary Reimagined)", AutoSize = true, Checked = st.Shaders, Margin = new Padding(0, 8, 0, 2) };
            var note = new Label
            {
                Text = "사양을 많이 탑니다. 게임 안에서는 K 키로 켜고 끌 수 있습니다.",
                AutoSize = true, ForeColor = Theme.Muted, MaximumSize = new Size(460, 0), Margin = new Padding(18, 0, 0, 4)
            };

            AddRow(table, "메모리", mem);
            AddRow(table, "게임 창 크기", win);
            Span(table, join);
            Span(table, shaders);
            Span(table, note);

            var tools = new FlowLayoutPanel { AutoSize = true, BackColor = BackColor, Margin = new Padding(0, 16, 0, 0) };
            var acc = Btn("계정 관리");
            acc.Click += delegate { core.OpenPrism(false); };
            var shf = Btn("셰이더 폴더");
            shf.Click += delegate
            {
                string d = Path.Combine(core.GameDir, "shaderpacks");
                Directory.CreateDirectory(d);
                Process.Start("explorer.exe", "\"" + d + "\"");
            };
            var repair = Btn("파일 복구");
            repair.Click += delegate
            {
                if (MessageBox.Show(this, "모든 모드와 퀘스트, 설정 파일을 팩 기본값으로 다시 맞춥니다.\n직접 고친 퀘스트와 설정은 되돌아갑니다. 계속하시겠습니까?", "COSMOS", MessageBoxButtons.YesNo) == DialogResult.Yes)
                {
                    RepairRequested = true;
                    Save();
                }
            };
            tools.Controls.AddRange(new Control[] { acc, shf, repair });
            Span(table, tools);

            var buttons = new FlowLayoutPanel { AutoSize = true, FlowDirection = FlowDirection.RightToLeft, Dock = DockStyle.Fill, BackColor = BackColor, Margin = new Padding(0, 18, 0, 0) };
            var ok = Btn("저장");
            ok.BackColor = Theme.Ink; ok.ForeColor = Color.White; ok.FlatAppearance.MouseOverBackColor = Color.FromArgb(0x3F, 0x3F, 0x46);
            ok.Click += delegate { Save(); };
            var cancel = Btn("취소");
            cancel.Click += delegate { DialogResult = DialogResult.Cancel; Close(); };
            buttons.Controls.Add(ok);
            buttons.Controls.Add(cancel);
            Span(table, buttons);
            AcceptButton = ok;
            CancelButton = cancel;
            Controls.Add(table);
        }

        static void Span(TableLayoutPanel t, Control c)
        {
            t.Controls.Add(c, 0, t.RowCount);
            t.SetColumnSpan(c, 2);
            t.RowCount++;
        }

        static void AddRow(TableLayoutPanel t, string label, Control c)
        {
            var l = new Label { Text = label, AutoSize = true, Anchor = AnchorStyles.Left, Margin = new Padding(0, 8, 20, 8) };
            c.Margin = new Padding(0, 4, 0, 4);
            t.Controls.Add(l, 0, t.RowCount);
            t.Controls.Add(c, 1, t.RowCount);
            t.RowCount++;
        }

        void Save()
        {
            var st = core.Settings;
            bool wantShaders = shaders.Checked;
            if (wantShaders && !core.HasShaderPack())
            {
                Cursor = Cursors.WaitCursor;
                try { core.DownloadShaderPack(); }
                catch (Exception ex)
                {
                    Cursor = Cursors.Default;
                    MessageBox.Show(this, "셰이더를 받지 못했습니다: " + ex.Message, "COSMOS");
                    return;
                }
                Cursor = Cursors.Default;
            }
            st.MemoryGB = mem.SelectedIndex == 0 ? 0 : mem.SelectedIndex + 3;
            st.Window = WinKeys[Math.Max(0, win.SelectedIndex)];
            st.AutoJoin = join.Checked;
            bool shaderChanged = st.Shaders != wantShaders;
            st.Shaders = wantShaders;
            st.Save(core.Home);
            if (shaderChanged) core.ApplyShaders();
            DialogResult = DialogResult.OK;
            Close();
        }
    }
}
