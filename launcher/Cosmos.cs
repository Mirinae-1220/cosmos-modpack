// cosmos 런처 - Prism Launcher 설치부터 모드 동기화, 게임 실행까지.
// .NET Framework 4.x 기본 컴파일러(csc, C# 5)로 빌드합니다. build.bat 참고.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Net;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using System.Windows.Forms;

[assembly: AssemblyTitle("cosmos")]
[assembly: AssemblyProduct("cosmos launcher")]
[assembly: AssemblyVersion("1.0.0.0")]
[assembly: AssemblyFileVersion("1.0.0.0")]

namespace Cosmos
{
    static class Program
    {
        public const string DefaultManifestUrl = "https://raw.githubusercontent.com/Mirinae-1220/cosmos-modpack/main/manifest.json";
        public const string InstanceName = "cosmos";

        [STAThread]
        static void Main(string[] args)
        {
            ServicePointManager.SecurityProtocol = (SecurityProtocolType)3072; // TLS 1.2
            ServicePointManager.DefaultConnectionLimit = 16;
            string manifest = Environment.GetEnvironmentVariable("COSMOS_MANIFEST");
            string home = Environment.GetEnvironmentVariable("COSMOS_HOME");
            bool noInstall = Environment.GetEnvironmentVariable("COSMOS_NO_SELF_INSTALL") == "1";
            for (int i = 0; i < args.Length; i++)
            {
                if (args[i] == "--manifest" && i + 1 < args.Length) manifest = args[++i];
                else if (args[i] == "--home" && i + 1 < args.Length) home = args[++i];
                else if (args[i] == "--no-self-install") noInstall = true;
            }
            if (string.IsNullOrEmpty(manifest)) manifest = DefaultManifestUrl;
            if (string.IsNullOrEmpty(home))
                home = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "cosmos");
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new MainForm(new Core(home, manifest), noInstall));
        }
    }

    // ------------------------------------------------------------------ UI
    class MainForm : Form
    {
        readonly Core core;
        readonly bool noInstall;
        readonly Label title, sub, status;
        readonly ProgressBar bar;
        readonly TextBox log;
        readonly Button play, recheck, folder;
        bool busy;

        public MainForm(Core core, bool noInstall)
        {
            this.core = core;
            this.noInstall = noInstall;
            string logFile = Path.Combine(core.Home, "cosmos.log");
            core.Log = delegate(string s)
            {
                AppendLog(s);
                try
                {
                    lock (this.core)
                    {
                        Directory.CreateDirectory(core.Home);
                        File.AppendAllText(logFile, DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss ") + s + Environment.NewLine, new UTF8Encoding(false));
                    }
                }
                catch { }
            };
            core.Status = SetStatus;
            core.Progress = SetProgress;

            Text = "cosmos";
            Font = new Font("Malgun Gothic", 9.5f);
            FormBorderStyle = FormBorderStyle.FixedSingle;
            MaximizeBox = false;
            StartPosition = FormStartPosition.CenterScreen;
            ClientSize = new Size(600, 400);
            BackColor = Color.FromArgb(18, 20, 38);
            ForeColor = Color.FromArgb(230, 232, 245);
            try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }

            title = new Label { Text = "cosmos", Font = new Font("Malgun Gothic", 26f, FontStyle.Bold), AutoSize = true, Location = new Point(22, 14) };
            sub = new Label { Text = "Minecraft 1.21.1 · NeoForge 모드 서버", AutoSize = true, Location = new Point(26, 66), ForeColor = Color.FromArgb(160, 165, 200) };
            status = new Label { Text = "준비 중...", AutoSize = false, Location = new Point(24, 100), Size = new Size(552, 22) };
            bar = new ProgressBar { Location = new Point(24, 126), Size = new Size(552, 16), Minimum = 0, Maximum = 1000 };
            log = new TextBox
            {
                Multiline = true, ReadOnly = true, ScrollBars = ScrollBars.Vertical, Location = new Point(24, 152), Size = new Size(552, 170),
                BackColor = Color.FromArgb(28, 31, 56), ForeColor = Color.FromArgb(200, 204, 230), BorderStyle = BorderStyle.None, Font = new Font("Malgun Gothic", 9f)
            };
            play = MakeButton("플레이", new Point(24, 336), new Size(220, 46), Color.FromArgb(92, 107, 255));
            play.Font = new Font("Malgun Gothic", 13f, FontStyle.Bold);
            recheck = MakeButton("다시 검사", new Point(256, 336), new Size(150, 46), Color.FromArgb(48, 52, 88));
            folder = MakeButton("게임 폴더 열기", new Point(418, 336), new Size(158, 46), Color.FromArgb(48, 52, 88));
            play.Enabled = recheck.Enabled = false;
            Controls.AddRange(new Control[] { title, sub, status, bar, log, play, recheck, folder });

            play.Click += delegate { OnPlay(); };
            recheck.Click += delegate { StartSync(true); };
            folder.Click += delegate
            {
                Directory.CreateDirectory(core.GameDir);
                Process.Start("explorer.exe", "\"" + core.GameDir + "\"");
            };
            Shown += delegate { StartSync(false); };
            FormClosing += delegate(object s, FormClosingEventArgs e)
            {
                if (busy && MessageBox.Show(this, "설치/업데이트 중입니다. 정말 닫을까요?", "cosmos", MessageBoxButtons.YesNo) != DialogResult.Yes)
                    e.Cancel = true;
            };
        }

        Button MakeButton(string text, Point loc, Size size, Color back)
        {
            var b = new Button { Text = text, Location = loc, Size = size, FlatStyle = FlatStyle.Flat, BackColor = back, ForeColor = Color.White, Cursor = Cursors.Hand };
            b.FlatAppearance.BorderSize = 0;
            return b;
        }

        void Ui(Action a)
        {
            if (IsDisposed) return;
            if (InvokeRequired) { try { BeginInvoke(a); } catch { } }
            else a();
        }

        void AppendLog(string s) { Ui(delegate { log.AppendText(s + Environment.NewLine); }); }
        void SetStatus(string s) { Ui(delegate { status.Text = s; }); }
        void SetProgress(double p) { Ui(delegate { bar.Value = Math.Max(0, Math.Min(1000, (int)(p * 1000))); }); }

        void StartSync(bool full)
        {
            if (busy) return;
            busy = true;
            play.Enabled = recheck.Enabled = false;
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
                    AppendLog("오류: " + ex.Message);
                    SetStatus("문제가 생겼습니다. '다시 검사'를 눌러 보세요. 계속되면 아래 내용을 관리자에게 보내 주세요.");
                }
                Ui(delegate
                {
                    busy = false;
                    recheck.Enabled = true;
                    play.Enabled = ok;
                    if (core.PendingSelfUpdate) { Close(); }
                    if (ok) sub.Text = "Minecraft " + core.McVersion + " · NeoForge " + core.NeoForge + " · 팩 버전 " + core.PackVersion;
                });
            });
            t.IsBackground = true;
            t.Start();
        }

        void OnPlay()
        {
            if (!core.HasAccount())
            {
                MessageBox.Show(this,
                    "처음 한 번은 Microsoft 계정으로 로그인해야 합니다.\n\n" +
                    "1. 잠시 뒤 Prism Launcher 창이 열립니다.\n" +
                    "2. 'Microsoft 계정 추가'를 눌러 안내대로 로그인한 뒤 '마침'을 누릅니다.\n" +
                    "   (그 화면이 안 보이면 오른쪽 위 계정 메뉴 → '계정 관리' → 'Microsoft 추가')\n" +
                    "3. 로그인이 끝나면 Prism 창을 닫고, 여기서 다시 '플레이'를 누르세요.",
                    "cosmos - 첫 로그인", MessageBoxButtons.OK, MessageBoxIcon.Information);
                core.OpenPrism(false);
                return;
            }
            core.OpenPrism(true);
            AppendLog("게임을 실행했습니다. 게임 창이 뜰 때까지 1~3분 걸릴 수 있습니다.");
            SetStatus("게임 실행 중... 이 창은 닫아도 됩니다.");
        }
    }

    // ------------------------------------------------------------------ 핵심 로직
    class FileEntry
    {
        public string Path, Url, Sha1, Side, Kind;
        public long Size;
    }

    class Core
    {
        public Action<string> Log = delegate { };
        public Action<string> Status = delegate { };
        public Action<double> Progress = delegate { };

        public readonly string Home, ManifestSource, PrismDir, InstanceDir, GameDir;
        public string McVersion = "?", NeoForge = "?", PackVersion = "?";
        public bool PendingSelfUpdate;
        string javaw;

        public Core(string home, string manifestSource)
        {
            Home = home;
            ManifestSource = manifestSource;
            PrismDir = Path.Combine(home, "prism");
            InstanceDir = Path.Combine(PrismDir, "instances", Program.InstanceName);
            GameDir = Path.Combine(InstanceDir, "minecraft");
        }

        static readonly JavaScriptSerializer Json = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };

        // ---------- 자기 설치(바탕화면/시작 메뉴 바로 가기)
        public void SelfInstall()
        {
            string self = Application.ExecutablePath;
            string target = Path.Combine(Home, "cosmos.exe");
            Directory.CreateDirectory(Home);
            if (!string.Equals(Path.GetFullPath(self), Path.GetFullPath(target), StringComparison.OrdinalIgnoreCase))
            {
                bool same = File.Exists(target) && Hash("SHA256", target) == Hash("SHA256", self);
                if (!same)
                {
                    try { File.Copy(self, target, true); Log("cosmos 런처를 설치했습니다: " + target); }
                    catch (Exception ex) { Log("런처 복사 실패(계속 진행): " + ex.Message); return; }
                }
            }
            try
            {
                MakeShortcut(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), "cosmos.lnk"), target);
                MakeShortcut(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs), "cosmos.lnk"), target);
            }
            catch (Exception ex) { Log("바로 가기 만들기 실패(계속 진행): " + ex.Message); }
        }

        static void MakeShortcut(string lnk, string exe)
        {
            if (File.Exists(lnk)) return;
            Type t = Type.GetTypeFromProgID("WScript.Shell");
            object shell = Activator.CreateInstance(t);
            object sc = t.InvokeMember("CreateShortcut", BindingFlags.InvokeMethod, null, shell, new object[] { lnk });
            Type st = sc.GetType();
            st.InvokeMember("TargetPath", BindingFlags.SetProperty, null, sc, new object[] { exe });
            st.InvokeMember("WorkingDirectory", BindingFlags.SetProperty, null, sc, new object[] { Path.GetDirectoryName(exe) });
            st.InvokeMember("Description", BindingFlags.SetProperty, null, sc, new object[] { "cosmos 모드 서버" });
            st.InvokeMember("Save", BindingFlags.InvokeMethod, null, sc, null);
        }

        // ---------- 전체 동기화
        public bool Sync(bool full)
        {
            Directory.CreateDirectory(Home);
            Status("팩 정보를 받는 중...");
            Progress(0);
            var m = LoadManifest();
            McVersion = Str(m, "minecraft");
            NeoForge = Str(m, "neoforge");
            PackVersion = Str(m, "packVersion");
            Log("팩 '" + Str(m, "name") + "' 버전 " + PackVersion + " (Minecraft " + McVersion + ", NeoForge " + NeoForge + ")");

            if (CheckSelfUpdate(Obj(m, "launcher"))) return false;

            EnsurePrism(Obj(m, "prism"));
            EnsureJava(Obj(m, "java"));
            int mem = PickMemory(Convert.ToInt32(m["memoryMB"]));
            WritePrismConfig(mem);
            WriteInstance(m, mem);
            SyncFiles(m, full);

            Progress(1);
            Status("준비 완료! '플레이'를 누르세요.");
            return true;
        }

        Dictionary<string, object> LoadManifest()
        {
            string cache = Path.Combine(Home, "manifest.json");
            string text;
            try
            {
                if (ManifestSource.StartsWith("http", StringComparison.OrdinalIgnoreCase))
                {
                    string url = ManifestSource + (ManifestSource.Contains("?") ? "&" : "?") + "t=" + DateTime.UtcNow.Ticks;
                    using (var wc = NewClient()) text = Encoding.UTF8.GetString(wc.DownloadData(url));
                }
                else text = File.ReadAllText(ManifestSource, Encoding.UTF8);
                text = text.TrimStart((char)0xFEFF);
                var parsed = Json.Deserialize<Dictionary<string, object>>(text);
                File.WriteAllText(cache, text, new UTF8Encoding(false));
                return parsed;
            }
            catch (Exception ex)
            {
                if (!File.Exists(cache)) throw new Exception("팩 정보를 받지 못했습니다. 인터넷 연결을 확인하세요. (" + ex.Message + ")");
                Log("팩 정보를 받지 못해 마지막으로 받은 정보로 진행합니다. (" + ex.Message + ")");
                return Json.Deserialize<Dictionary<string, object>>(File.ReadAllText(cache, Encoding.UTF8));
            }
        }

        // ---------- 런처 자체 업데이트
        bool CheckSelfUpdate(Dictionary<string, object> l)
        {
            if (l == null) return false;
            Version want, have = Assembly.GetExecutingAssembly().GetName().Version;
            if (!Version.TryParse(Str(l, "version"), out want)) return false;
            if (want <= new Version(have.Major, have.Minor, have.Build)) return false;
            string url = Str(l, "url");
            if (string.IsNullOrEmpty(url)) return false;
            // 같은 버전으로 방금 업데이트했는데도 또 오래된 버전이면(업로드 실수) 무한 반복하지 않도록 막는다
            string mark = Path.Combine(Home, ".self-update");
            if (File.Exists(mark))
            {
                string[] last = File.ReadAllText(mark).Split('|');
                long ticks;
                if (last.Length == 2 && last[0] == want.ToString() && long.TryParse(last[1], out ticks) &&
                    DateTime.UtcNow - new DateTime(ticks, DateTimeKind.Utc) < TimeSpan.FromMinutes(30))
                {
                    Log("런처 업데이트(" + want + ")를 받았지만 버전이 그대로입니다. 업데이트를 건너뜁니다. 관리자에게 알려 주세요.");
                    return false;
                }
            }
            File.WriteAllText(mark, want + "|" + DateTime.UtcNow.Ticks);
            Status("새 런처(" + want + ")로 업데이트하는 중...");
            Log("런처 업데이트: " + have.ToString(3) + " -> " + want);
            string exe = Path.Combine(Home, "cosmos.exe");
            string tmp = Path.Combine(Home, "cosmos.new.exe");
            Download(url, tmp, Str(l, "sha256"), "SHA256", 0, null);
            string cmd = "/c ping 127.0.0.1 -n 3 > nul & move /y \"" + tmp + "\" \"" + exe + "\" > nul & start \"\" \"" + exe + "\"";
            var psi = new ProcessStartInfo("cmd.exe", cmd) { CreateNoWindow = true, UseShellExecute = false, WindowStyle = ProcessWindowStyle.Hidden };
            Process.Start(psi);
            PendingSelfUpdate = true;
            return true;
        }

        // ---------- Prism Launcher
        void EnsurePrism(Dictionary<string, object> p)
        {
            string ver = Str(p, "version");
            string marker = Path.Combine(PrismDir, ".cosmos-prism-version");
            string exe = Path.Combine(PrismDir, "prismlauncher.exe");
            if (File.Exists(exe) && File.Exists(marker) && File.ReadAllText(marker).Trim() == ver) return;
            if (Process.GetProcessesByName("prismlauncher").Any(x => SafePath(x).StartsWith(PrismDir, StringComparison.OrdinalIgnoreCase)))
                throw new Exception("Prism Launcher가 열려 있어서 업데이트할 수 없습니다. Prism 창을 닫고 '다시 검사'를 누르세요.");
            Status("Prism Launcher " + ver + " 설치 중...");
            Log("Prism Launcher " + ver + " 내려받는 중");
            string zip = Path.Combine(Home, "tmp", "prism.zip");
            Download(Str(p, "url"), zip, Str(p, "sha256"), "SHA256", 0, null);
            string tmpDir = Path.Combine(Home, "tmp", "prism");
            if (Directory.Exists(tmpDir)) Directory.Delete(tmpDir, true);
            ZipFile.ExtractToDirectory(zip, tmpDir);
            CopyTree(tmpDir, PrismDir);
            File.WriteAllText(Path.Combine(PrismDir, "portable.txt"), "");
            File.WriteAllText(marker, ver);
            Directory.Delete(tmpDir, true);
            File.Delete(zip);
            Log("Prism Launcher 설치 완료");
        }

        static string SafePath(Process p)
        {
            try { return p.MainModule.FileName; } catch { return ""; }
        }

        // ---------- Java (Eclipse Temurin)
        void EnsureJava(Dictionary<string, object> j)
        {
            string ver = Str(j, "version");
            string dir = Path.Combine(Home, "java", ver.Replace("+", "_"));
            javaw = FindFile(dir, "javaw.exe");
            if (javaw != null) return;
            Status("Java " + ver + " (Eclipse Temurin) 설치 중...");
            Log("Java " + ver + " 내려받는 중");
            string zip = Path.Combine(Home, "tmp", "java.zip");
            Download(Str(j, "url"), zip, Str(j, "sha256"), "SHA256", 0, null);
            string tmpDir = dir + ".tmp";
            if (Directory.Exists(tmpDir)) Directory.Delete(tmpDir, true);
            ZipFile.ExtractToDirectory(zip, tmpDir);
            if (Directory.Exists(dir)) Directory.Delete(dir, true);
            Directory.Move(tmpDir, dir);
            File.Delete(zip);
            javaw = FindFile(dir, "javaw.exe");
            if (javaw == null) throw new Exception("Java 설치 파일에서 javaw.exe를 찾지 못했습니다.");
            Log("Java 설치 완료");
        }

        static string FindFile(string dir, string name)
        {
            if (!Directory.Exists(dir)) return null;
            return Directory.GetFiles(dir, name, SearchOption.AllDirectories).FirstOrDefault();
        }

        int PickMemory(int want)
        {
            try
            {
                var ci = Activator.CreateInstance(Type.GetType("Microsoft.VisualBasic.Devices.ComputerInfo, Microsoft.VisualBasic, Version=10.0.0.0, Culture=neutral, PublicKeyToken=b03f5f7f11d50a3a"));
                ulong total = (ulong)ci.GetType().GetProperty("TotalPhysicalMemory").GetValue(ci, null);
                int ramMb = (int)(total / (1024 * 1024));
                int half = (ramMb / 2) / 1024 * 1024;
                int mem = Math.Max(4096, Math.Min(want, half));
                Log("PC 메모리 " + (ramMb / 1024) + "GB -> 게임에 " + (mem / 1024) + "GB 할당");
                return mem;
            }
            catch { return want; }
        }

        // ---------- Prism 설정 (첫 실행 마법사 건너뛰기, Java 지정)
        void WritePrismConfig(int mem)
        {
            string cfg = Path.Combine(PrismDir, "prismlauncher.cfg");
            var ini = Ini.Load(cfg);
            ini.SetIfMissing("Language", "ko");
            ini.SetIfMissing("ApplicationTheme", "dark");
            ini.SetIfMissing("IconTheme", "flat_white");
            ini.Set("JavaPath", javaw.Replace('\\', '/'));
            ini.Set("AutomaticJavaDownload", "false");
            ini.Set("AutomaticJavaSwitch", "false");
            ini.Set("IgnoreJavaWizard", "true");
            ini.Set("UserAskedAboutAutomaticJavaDownload", "true");
            ini.SetIfMissing("LastHostname", Environment.MachineName);
            ini.Set("MaxMemAlloc", mem.ToString());
            ini.SetIfMissing("MinMemAlloc", "2048");
            ini.Set("SelectedInstance", Program.InstanceName);
            ini.Save(cfg);
        }

        void WriteInstance(Dictionary<string, object> m, int mem)
        {
            Directory.CreateDirectory(GameDir);
            string cfg = Path.Combine(InstanceDir, "instance.cfg");
            var ini = Ini.Load(cfg);
            ini.SetIfMissing("ConfigVersion", "1.3");
            ini.Set("InstanceType", "OneSix");
            ini.Set("name", Program.InstanceName);
            ini.SetIfMissing("iconKey", "default");
            ini.Set("OverrideJavaLocation", "true");
            ini.Set("AutomaticJava", "false");
            ini.Set("JavaPath", javaw.Replace('\\', '/'));
            ini.Set("OverrideMemory", "true");
            ini.Set("MaxMemAlloc", mem.ToString());
            ini.Set("MinMemAlloc", "2048");
            string server = Str(m, "server");
            ini.Set("JoinServerOnLaunch", string.IsNullOrEmpty(server) ? "false" : "true");
            ini.Set("JoinServerOnLaunchAddress", server ?? "");
            ini.Save(cfg);

            string pack = Path.Combine(InstanceDir, "mmc-pack.json");
            string want = "{\n    \"components\": [\n        {\n            \"important\": true,\n            \"uid\": \"net.minecraft\",\n            \"version\": \"" + McVersion +
                          "\"\n        },\n        {\n            \"uid\": \"net.neoforged\",\n            \"version\": \"" + NeoForge + "\"\n        }\n    ],\n    \"formatVersion\": 1\n}\n";
            bool rewrite = true;
            if (File.Exists(pack))
            {
                string cur = File.ReadAllText(pack);
                rewrite = !(cur.Contains("\"" + McVersion + "\"") && cur.Contains("\"" + NeoForge + "\""));
            }
            if (rewrite) File.WriteAllText(pack, want, new UTF8Encoding(false));
        }

        // ---------- 모드/설정 파일 동기화
        void SyncFiles(Dictionary<string, object> m, bool full)
        {
            Status("모드 파일 확인 중...");
            var files = new List<FileEntry>();
            foreach (var o in (System.Collections.ArrayList)m["files"])
            {
                var d = (Dictionary<string, object>)o;
                var f = new FileEntry
                {
                    Path = Str(d, "path"), Url = Str(d, "url"), Sha1 = Str(d, "sha1").ToLowerInvariant(),
                    Side = Str(d, "side"), Kind = Str(d, "kind"), Size = Convert.ToInt64(d["size"])
                };
                if (f.Side == "server") continue;
                if (f.Path.Contains("..") || Path.IsPathRooted(f.Path)) throw new Exception("잘못된 파일 경로: " + f.Path);
                files.Add(f);
            }

            string statePath = Path.Combine(GameDir, "cosmos-state.json");
            var state = new Dictionary<string, Dictionary<string, object>>();
            if (File.Exists(statePath))
            {
                try { state = Json.Deserialize<Dictionary<string, Dictionary<string, object>>>(File.ReadAllText(statePath)); }
                catch { state = new Dictionary<string, Dictionary<string, object>>(); }
            }

            var todo = new List<FileEntry>();
            foreach (var f in files)
            {
                string target = Full(f.Path);
                Dictionary<string, object> st;
                state.TryGetValue(f.Path, out st);
                bool exists = File.Exists(target);
                if (f.Kind == "config" && exists && st != null && Str(st, "sha1") == f.Sha1 && !full)
                    continue; // 팩 쪽 변경 없음 -> 사용자가 고친 설정은 그대로 둔다
                if (exists && !full && st != null && Str(st, "sha1") == f.Sha1)
                {
                    var fi = new FileInfo(target);
                    if (fi.Length == Convert.ToInt64(st["size"]) && fi.LastWriteTimeUtc.Ticks.ToString() == Str(st, "mtime")) continue;
                }
                if (exists && Hash("SHA1", target) == f.Sha1) continue;
                todo.Add(f);
            }

            // 팩에서 빠진 모드 삭제 (설정 파일은 남겨 둠)
            var wanted = new HashSet<string>(files.Select(x => x.Path), StringComparer.OrdinalIgnoreCase);
            foreach (var kv in state.ToList())
            {
                if (wanted.Contains(kv.Key)) continue;
                if (Str(kv.Value, "kind") == "mod")
                {
                    string target = Full(kv.Key);
                    if (File.Exists(target)) { File.Delete(target); Log("삭제: " + kv.Key); }
                }
                state.Remove(kv.Key);
            }

            if (todo.Count == 0) Log("모든 파일이 최신입니다. (" + files.Count + "개)");
            else
            {
                long total = todo.Sum(x => x.Size), done = 0;
                int count = 0;
                Log("받을 파일 " + todo.Count + "개, " + (total / 1048576.0).ToString("0.0") + "MB");
                var errors = new List<string>();
                var opts = new ParallelOptions { MaxDegreeOfParallelism = 4 };
                Parallel.ForEach(todo, opts, delegate(FileEntry f)
                {
                    try
                    {
                        Download(f.Url, Full(f.Path), f.Sha1, "SHA1", 0, delegate(long n)
                        {
                            long d = Interlocked.Add(ref done, n);
                            Progress(total > 0 ? (double)d / total : 0);
                        });
                        int c = Interlocked.Increment(ref count);
                        Status("파일 받는 중... " + c + " / " + todo.Count);
                        Log("받음: " + f.Path);
                    }
                    catch (Exception ex)
                    {
                        lock (errors) errors.Add(f.Path + ": " + ex.Message);
                    }
                });
                if (errors.Count > 0)
                {
                    foreach (var e in errors) Log("실패: " + e);
                    SaveState(statePath, state, files);
                    throw new Exception(errors.Count + "개 파일을 받지 못했습니다.");
                }
            }
            SaveState(statePath, state, files);
        }

        void SaveState(string statePath, Dictionary<string, Dictionary<string, object>> state, List<FileEntry> files)
        {
            foreach (var f in files)
            {
                string target = Full(f.Path);
                if (!File.Exists(target)) continue;
                var fi = new FileInfo(target);
                Dictionary<string, object> old;
                bool userEditedConfig = f.Kind == "config" && state.TryGetValue(f.Path, out old) && Str(old, "sha1") == f.Sha1;
                if (userEditedConfig) continue;
                if (f.Kind == "mod" || Hash("SHA1", target) == f.Sha1)
                    state[f.Path] = new Dictionary<string, object> {
                        { "sha1", f.Sha1 }, { "size", fi.Length }, { "mtime", fi.LastWriteTimeUtc.Ticks.ToString() }, { "kind", f.Kind } };
            }
            File.WriteAllText(statePath, Json.Serialize(state), new UTF8Encoding(false));
        }

        string Full(string rel) { return Path.Combine(GameDir, rel.Replace('/', '\\')); }

        // ---------- 실행
        public bool HasAccount()
        {
            string acc = Path.Combine(PrismDir, "accounts.json");
            if (!File.Exists(acc)) return false;
            try
            {
                var d = Json.Deserialize<Dictionary<string, object>>(File.ReadAllText(acc));
                var list = d.ContainsKey("accounts") ? d["accounts"] as System.Collections.ArrayList : null;
                return list != null && list.Count > 0;
            }
            catch { return false; }
        }

        public void OpenPrism(bool launch)
        {
            string exe = Path.Combine(PrismDir, "prismlauncher.exe");
            var psi = new ProcessStartInfo(exe, launch ? "--launch " + Program.InstanceName : "") { WorkingDirectory = PrismDir, UseShellExecute = false };
            Process.Start(psi);
        }

        // ---------- 공통
        static WebClient NewClient()
        {
            var wc = new WebClient();
            wc.Headers[HttpRequestHeader.UserAgent] = "cosmos-launcher/1.0";
            return wc;
        }

        static void Download(string url, string dest, string expectHash, string algo, int attempt, Action<long> onBytes)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(dest));
            string tmp = dest + ".part";
            for (int i = 0; ; i++)
            {
                long got = 0;
                try
                {
                    var req = (HttpWebRequest)WebRequest.Create(url);
                    req.UserAgent = "cosmos-launcher/1.0";
                    req.Timeout = 30000;
                    req.ReadWriteTimeout = 60000;
                    req.AutomaticDecompression = DecompressionMethods.GZip | DecompressionMethods.Deflate;
                    using (var resp = req.GetResponse())
                    using (var s = resp.GetResponseStream())
                    using (var outF = File.Create(tmp))
                    using (var h = HashAlgorithm.Create(algo))
                    {
                        var buf = new byte[81920];
                        int n;
                        while ((n = s.Read(buf, 0, buf.Length)) > 0)
                        {
                            outF.Write(buf, 0, n);
                            h.TransformBlock(buf, 0, n, null, 0);
                            got += n;
                            if (onBytes != null) onBytes(n);
                        }
                        h.TransformFinalBlock(buf, 0, 0);
                        string hex = Hex(h.Hash);
                        if (!string.IsNullOrEmpty(expectHash) && hex != expectHash.ToLowerInvariant())
                            throw new Exception("파일 검증 실패(해시 불일치)");
                    }
                    if (File.Exists(dest)) File.Delete(dest);
                    File.Move(tmp, dest);
                    return;
                }
                catch (Exception)
                {
                    if (onBytes != null && got > 0) onBytes(-got);
                    try { if (File.Exists(tmp)) File.Delete(tmp); } catch { }
                    if (i >= 2) throw;
                    Thread.Sleep(1500 * (i + 1));
                }
            }
        }

        static string Hash(string algo, string path)
        {
            using (var h = HashAlgorithm.Create(algo))
            using (var f = File.OpenRead(path))
                return Hex(h.ComputeHash(f));
        }

        static string Hex(byte[] b)
        {
            var sb = new StringBuilder(b.Length * 2);
            foreach (var x in b) sb.Append(x.ToString("x2"));
            return sb.ToString();
        }

        static void CopyTree(string src, string dst)
        {
            Directory.CreateDirectory(dst);
            foreach (var d in Directory.GetDirectories(src, "*", SearchOption.AllDirectories))
                Directory.CreateDirectory(dst + d.Substring(src.Length));
            foreach (var f in Directory.GetFiles(src, "*", SearchOption.AllDirectories))
                File.Copy(f, dst + f.Substring(src.Length), true);
        }

        static string Str(Dictionary<string, object> d, string k)
        {
            object v;
            return d != null && d.TryGetValue(k, out v) && v != null ? v.ToString() : "";
        }

        static Dictionary<string, object> Obj(Dictionary<string, object> d, string k)
        {
            object v;
            return d != null && d.TryGetValue(k, out v) ? v as Dictionary<string, object> : null;
        }
    }

    // ------------------------------------------------------------------ 간단한 INI ([General] 한 섹션)
    class Ini
    {
        readonly List<string> lines = new List<string>();

        public static Ini Load(string path)
        {
            var ini = new Ini();
            if (File.Exists(path)) ini.lines.AddRange(File.ReadAllLines(path, Encoding.UTF8));
            if (!ini.lines.Any(l => l.Trim() == "[General]")) ini.lines.Insert(0, "[General]");
            return ini;
        }

        int Find(string key)
        {
            for (int i = 0; i < lines.Count; i++)
            {
                int eq = lines[i].IndexOf('=');
                if (eq > 0 && lines[i].Substring(0, eq).Trim() == key) return i;
            }
            return -1;
        }

        public void Set(string key, string value)
        {
            int i = Find(key);
            string line = key + "=" + value;
            if (i >= 0) lines[i] = line;
            else
            {
                int g = lines.FindIndex(l => l.Trim() == "[General]");
                lines.Insert(g + 1, line);
            }
        }

        public void SetIfMissing(string key, string value)
        {
            if (Find(key) < 0) Set(key, value);
        }

        public void Save(string path)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            File.WriteAllLines(path, lines, new UTF8Encoding(false));
        }
    }
}
