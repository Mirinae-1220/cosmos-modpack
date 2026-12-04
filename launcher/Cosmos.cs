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
[assembly: AssemblyVersion("1.2.3.0")]
[assembly: AssemblyFileVersion("1.2.3.0")]

namespace Cosmos
{
    static class Program
    {
        public const string DefaultManifestUrl = "https://raw.githubusercontent.com/Mirinae-1220/cosmos-modpack/main/manifest.json";
        public const string InstanceName = "cosmos";

        [System.Runtime.InteropServices.DllImport("user32.dll")]
        static extern bool SetProcessDPIAware();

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
            // 예전에 받은 cosmos.exe(다운로드 폴더 등)를 다시 실행해도, 설치된 쪽이 더 새 버전이면 그걸 대신 켠다
            if (!noInstall)
            {
                string installed = Path.Combine(home, "cosmos.exe");
                string self = Application.ExecutablePath;
                if (File.Exists(installed) && !string.Equals(Path.GetFullPath(installed), Path.GetFullPath(self), StringComparison.OrdinalIgnoreCase)
                    && Core.FileVer(installed) > Core.FileVer(self))
                {
                    try
                    {
                        Process.Start(new ProcessStartInfo(installed, string.Join(" ", args.Select(a => "\"" + a + "\"").ToArray())) { UseShellExecute = false });
                        return;
                    }
                    catch { }
                }
            }
            try { SetProcessDPIAware(); } catch { }
            Theme.LoadFonts();
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            var core = new Core(home, manifest);
            Application.Run(new MainForm(core, noInstall));
            if (core.SwapOnExit)
            {
                // 창이 닫힌 뒤 받아 둔 새 런처로 교체 (다음 실행부터 새 버전)
                string exe = Path.Combine(home, "cosmos.exe"), tmp = Path.Combine(home, "cosmos.new.exe");
                string cmd = "/c for /L %i in (1,1,15) do @(ping 127.0.0.1 -n 3 > nul & move /y \"" + tmp + "\" \"" + exe + "\" > nul 2>&1 && exit)";
                try { Process.Start(new ProcessStartInfo("cmd.exe", cmd) { CreateNoWindow = true, UseShellExecute = false, WindowStyle = ProcessWindowStyle.Hidden }); } catch { }
            }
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
        public bool PendingSelfUpdate, SwapOnExit;
        public string SyncedStamp = "";
        public bool DeferredSync;
        public string ServerAddress = "", Notice = "";
        public List<Dictionary<string, object>> Changelog = new List<Dictionary<string, object>>();
        public Settings Settings;
        public int RamMb = 8192, ModCount;
        Dictionary<string, object> lastManifest;
        int lastWantMem = 8192;
        string javaw;

        public Core(string home, string manifestSource)
        {
            Home = home;
            ManifestSource = manifestSource;
            PrismDir = Path.Combine(home, "prism");
            InstanceDir = Path.Combine(PrismDir, "instances", Program.InstanceName);
            GameDir = Path.Combine(InstanceDir, "minecraft");
            Settings = Settings.Load(home);
            try { SyncedStamp = File.ReadAllText(Path.Combine(home, "synced.txt")).Trim(); } catch { }
            RamMb = DetectRamMb();
            // 지난번에 받은 팩 정보로 화면을 먼저 채운다
            try
            {
                string cache = Path.Combine(home, "manifest.json");
                if (File.Exists(cache))
                {
                    var cm = Json.Deserialize<Dictionary<string, object>>(File.ReadAllText(cache, Encoding.UTF8).TrimStart((char)0xFEFF));
                    ReadInfo(cm);
                    if (!SyncedStamp.StartsWith("v2:")) SyncedStamp = PackStamp(cm);
                }
            }
            catch { }
        }

        void ReadInfo(Dictionary<string, object> m)
        {
            McVersion = Str(m, "minecraft");
            NeoForge = Str(m, "neoforge");
            PackVersion = Str(m, "packVersion");
            ServerAddress = Str(m, "server");
            Notice = Str(m, "notice");
            var files = m.ContainsKey("files") ? m["files"] as System.Collections.ArrayList : null;
            if (files != null)
                ModCount = files.Cast<object>().Select(o => o as Dictionary<string, object>)
                    .Count(d => d != null && Str(d, "kind") == "mod" && Str(d, "side") != "server");
            var list = new List<Dictionary<string, object>>();
            var cl = m.ContainsKey("changelog") ? m["changelog"] as System.Collections.ArrayList : null;
            if (cl != null) foreach (var o in cl) { var d = o as Dictionary<string, object>; if (d != null) list.Add(d); }
            Changelog = list;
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
                bool older = File.Exists(target) && FileVer(self) < FileVer(target);
                if (!same && !older)
                {
                    try { File.Copy(self, target, true); Log("cosmos 런처를 설치했습니다: " + target); }
                    catch (Exception ex) { Log("런처를 복사하지 못했습니다. 계속 진행합니다: " + ex.Message); return; }
                }
            }
            try
            {
                MakeShortcut(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), "cosmos.lnk"), target);
                MakeShortcut(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs), "cosmos.lnk"), target);
            }
            catch (Exception ex) { Log("바로 가기를 만들지 못했습니다. 계속 진행합니다: " + ex.Message); }
        }

        public static Version FileVer(string path)
        {
            try { return new Version(FileVersionInfo.GetVersionInfo(path).FileVersion); }
            catch { return new Version(0, 0); }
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
            st.InvokeMember("Description", BindingFlags.SetProperty, null, sc, new object[] { "COSMOS 마인크래프트" });
            st.InvokeMember("Save", BindingFlags.InvokeMethod, null, sc, null);
        }

        // ---------- 전체 동기화
        public bool Sync(bool full)
        {
            Directory.CreateDirectory(Home);
            Status("팩 정보 확인 중");
            Progress(0);
            var m = LoadManifest();
            ReadInfo(m);
            lastManifest = m;
            Log("팩 '" + Str(m, "name") + "' 버전 " + PackVersion + " (Minecraft " + McVersion + ", NeoForge " + NeoForge + ")");

            if (CheckSelfUpdate(Obj(m, "launcher"))) return false;
            if (GameRunning())
            {
                // 게임이 켜져 있으면 모드 파일이 잠겨 있으므로 파일 동기화는 게임을 끈 뒤에 한다
                javaw = FindFile(Path.Combine(Home, "java", Str(Obj(m, "java"), "version").Replace("+", "_")), "javaw.exe");
                DeferredSync = true;
                Log("게임이 켜져 있어서 모드 확인은 게임을 끈 뒤에 합니다.");
                Progress(-1);
                Status("모드 확인 대기 (게임 종료 후)");
                return true;
            }
            DeferredSync = false;

            EnsurePrism(Obj(m, "prism"));
            EnsureJava(Obj(m, "java"));
            lastWantMem = Convert.ToInt32(m["memoryMB"]);
            int mem = PickMemory(lastWantMem);
            WritePrismConfig(mem);
            WriteInstance(m, mem);
            SyncFiles(m, full);
            SyncedStamp = PackStamp(m);
            try { File.WriteAllText(Path.Combine(Home, "synced.txt"), SyncedStamp); } catch { }

            Progress(1);
            Status("준비 완료");
            return true;
        }

        // 켜 둔 상태에서 새 업데이트가 있는지 확인 (파일은 건드리지 않음)
        public UpdateInfo CheckRemote()
        {
            var info = new UpdateInfo();
            if (!ManifestSource.StartsWith("http", StringComparison.OrdinalIgnoreCase) && !File.Exists(ManifestSource)) return info;
            var m = Json.Deserialize<Dictionary<string, object>>(FetchManifestText());
            Version want, have = Assembly.GetExecutingAssembly().GetName().Version;
            var l = Obj(m, "launcher");
            if (l != null && Version.TryParse(Str(l, "version"), out want) && want > new Version(have.Major, have.Minor, have.Build))
                info.Launcher = want.ToString();
            if (PackStamp(m) != SyncedStamp)
                info.Pack = Str(m, "packVersion");
            return info;
        }

        public bool GameRunning() { return OurGame().Any(); }

        string FetchManifestText()
        {
            if (!ManifestSource.StartsWith("http", StringComparison.OrdinalIgnoreCase))
                return File.ReadAllText(ManifestSource, Encoding.UTF8).TrimStart((char)0xFEFF);
            string url = ManifestSource;
            // raw.githubusercontent.com 은 브랜치 주소를 5분 캐시한다. 최신 커밋 번호로 받으면 캐시를 피한다. 실패하면 브랜치 주소로 받는다.
            var gh = System.Text.RegularExpressions.Regex.Match(ManifestSource, @"^https://raw\.githubusercontent\.com/([^/]+)/([^/]+)/([^/]+)/(.+)$");
            if (gh.Success)
            {
                try
                {
                    var req = (HttpWebRequest)WebRequest.Create("https://api.github.com/repos/" + gh.Groups[1].Value + "/" + gh.Groups[2].Value + "/commits/" + gh.Groups[3].Value);
                    req.UserAgent = "cosmos-launcher/1.0";
                    req.Accept = "application/vnd.github.sha";
                    req.Timeout = 10000;
                    using (var resp = req.GetResponse())
                    using (var sr = new StreamReader(resp.GetResponseStream()))
                    {
                        string sha = sr.ReadToEnd().Trim();
                        if (System.Text.RegularExpressions.Regex.IsMatch(sha, "^[0-9a-f]{40}$"))
                            url = "https://raw.githubusercontent.com/" + gh.Groups[1].Value + "/" + gh.Groups[2].Value + "/" + sha + "/" + gh.Groups[4].Value;
                    }
                }
                catch (Exception ex) { Log("[manifest] commit lookup failed: " + ex.Message); }
            }
            using (var wc = NewClient()) return Encoding.UTF8.GetString(wc.DownloadData(url)).TrimStart((char)0xFEFF);
        }

        static string PackStamp(Dictionary<string, object> m)
        {
            var parts = new List<string> { Str(m, "minecraft"), Str(m, "neoforge") };
            var files = m.ContainsKey("files") ? m["files"] as System.Collections.ArrayList : null;
            if (files != null)
                foreach (var o in files)
                {
                    var d = o as Dictionary<string, object>;
                    if (d == null || Str(d, "side") == "server") continue;
                    parts.Add(Str(d, "path") + "|" + Str(d, "sha1"));
                }
            parts.Sort(StringComparer.Ordinal);
            using (var h = SHA1.Create())
                return "v2:" + Hex(h.ComputeHash(Encoding.UTF8.GetBytes(string.Join("\n", parts.ToArray()))));
        }

        Dictionary<string, object> LoadManifest()
        {
            string cache = Path.Combine(Home, "manifest.json");
            string text;
            try
            {
                text = FetchManifestText();
                var parsed = Json.Deserialize<Dictionary<string, object>>(text);
                File.WriteAllText(cache, text, new UTF8Encoding(false));
                return parsed;
            }
            catch (Exception ex)
            {
                if (!File.Exists(cache)) throw new Exception("팩 정보를 받지 못했습니다. 인터넷 연결을 확인해 주십시오. (" + ex.Message + ")");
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
                    string pending = Path.Combine(Home, "cosmos.new.exe");
                    if (File.Exists(pending))
                    {
                        Log("런처 업데이트(" + want + ") 파일을 받았지만 교체하지 못했습니다(파일 사용 중). 이 창을 닫으면 다시 교체를 시도합니다.");
                        SwapOnExit = true;
                    }
                    else
                        Log("런처 업데이트(" + want + ") 파일이 사라졌습니다. 백신(Windows 보안)이 지웠을 수 있습니다. 보호 기록을 확인하거나 새 cosmos.exe를 직접 받아 주십시오.");
                    Status("런처를 새 버전으로 바꾸지 못했습니다. '기록'을 확인해 주십시오.");
                    return false;
                }
            }
            // 다른 cosmos 창이 같은 exe 로 떠 있으면 파일을 바꿀 수 없으니 이번엔 미룬다
            string exePath = Path.Combine(Home, "cosmos.exe");
            int me = Process.GetCurrentProcess().Id;
            var others = Process.GetProcessesByName("cosmos").Where(x => x.Id != me &&
                string.Equals(SafePath(x), exePath, StringComparison.OrdinalIgnoreCase)).ToList();
            if (others.Count > 0)
            {
                Log("다른 COSMOS 창이 열려 있어서 런처 업데이트(" + want + ")를 미뤘습니다.");
                Status("다른 COSMOS 창을 모두 닫고 다시 켜면 새 런처로 바뀝니다.");
                return false;
            }
            File.WriteAllText(mark, want + "|" + DateTime.UtcNow.Ticks);
            Status("런처 업데이트 중 " + want);
            Log("런처를 업데이트합니다: " + have.ToString(3) + " -> " + want);
            string exe = Path.Combine(Home, "cosmos.exe");
            string tmp = Path.Combine(Home, "cosmos.new.exe");
            Download(url, tmp, Str(l, "sha256"), "SHA256", 0, null);
            // 이 창이 완전히 꺼질 때까지 최대 30초 동안 2초마다 교체를 다시 시도한다
            string cmd = "/c for /L %i in (1,1,15) do @(ping 127.0.0.1 -n 3 > nul & move /y \"" + tmp + "\" \"" + exe + "\" > nul 2>&1 && (start \"\" \"" + exe + "\" & exit))" +
                         " & start \"\" \"" + exe + "\"";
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
                throw new Exception("Prism Launcher가 열려 있어서 업데이트할 수 없습니다. Prism 창을 닫고 런처를 다시 켜 주십시오.");
            Status("Prism Launcher " + ver + " 설치 중");
            Log("Prism Launcher " + ver + " 파일을 내려받고 있습니다.");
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
            Log("Prism Launcher를 설치했습니다.");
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
            Status("Java " + ver + " 설치 중");
            Log("Java " + ver + " 파일을 내려받고 있습니다.");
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
            Log("Java를 설치했습니다.");
        }

        static string FindFile(string dir, string name)
        {
            if (!Directory.Exists(dir)) return null;
            return Directory.GetFiles(dir, name, SearchOption.AllDirectories).FirstOrDefault();
        }

        static int DetectRamMb()
        {
            try
            {
                var ci = Activator.CreateInstance(Type.GetType("Microsoft.VisualBasic.Devices.ComputerInfo, Microsoft.VisualBasic, Version=10.0.0.0, Culture=neutral, PublicKeyToken=b03f5f7f11d50a3a"));
                ulong total = (ulong)ci.GetType().GetProperty("TotalPhysicalMemory").GetValue(ci, null);
                return (int)(total / (1024 * 1024));
            }
            catch { return 8192; }
        }

        public int AutoMemoryMb()
        {
            int half = (RamMb / 2) / 1024 * 1024;
            return Math.Max(4096, Math.Min(lastWantMem, half));
        }

        int PickMemory(int want)
        {
            lastWantMem = want;
            int mem = Settings.MemoryGB > 0 ? Settings.MemoryGB * 1024 : AutoMemoryMb();
            Log("PC 메모리 " + (RamMb / 1024) + "GB 중 게임에 " + (mem / 1024) + "GB를 할당합니다" + (Settings.MemoryGB > 0 ? " (직접 설정한 값)" : ""));
            return mem;
        }

        // 설정 창에서 저장했을 때
        public void ApplySettings()
        {
            if (lastManifest == null || javaw == null) return;
            int mem = PickMemory(lastWantMem);
            WritePrismConfig(mem);
            WriteInstance(lastManifest, mem);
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
            ini.Set("ShowConsole", "false");
            ini.Set("AutoCloseConsole", "true");
            ini.Set("ShowConsoleOnError", "true");
            // 게임 창이 뜨면 Prism 창을 닫고, 게임을 끄면 Prism 도 같이 끈다
            ini.Set("CloseAfterLaunch", "true");
            ini.Set("QuitAfterGameStop", "true");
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
            ini.Set("JoinServerOnLaunch", string.IsNullOrEmpty(server) || !Settings.AutoJoin ? "false" : "true");
            ini.Set("OverrideWindow", Settings.Window == "default" ? "false" : "true");
            ini.Set("LaunchMaximized", Settings.Window == "max" ? "true" : "false");
            if (Settings.Window.Contains("x"))
            {
                var wh = Settings.Window.Split('x');
                ini.Set("MinecraftWinWidth", wh[0]);
                ini.Set("MinecraftWinHeight", wh[1]);
            }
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
            Status("모드 확인 중");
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
                if (f.Path.Contains("..") || Path.IsPathRooted(f.Path)) throw new Exception("파일 경로가 잘못되었습니다: " + f.Path);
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
                    if (File.Exists(target)) { File.Delete(target); Log("팩에서 빠진 파일을 지웠습니다: " + kv.Key); }
                }
                state.Remove(kv.Key);
            }

            if (todo.Count == 0) Log("모든 파일이 최신입니다. (" + files.Count + "개)");
            else
            {
                long total = todo.Sum(x => x.Size), done = 0;
                int count = 0;
                Log("받을 파일은 " + todo.Count + "개, " + (total / 1048576.0).ToString("0.0") + "MB입니다.");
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
                        Status("파일 받는 중  " + c + " / " + todo.Count);
                        Log("받았습니다: " + f.Path);
                    }
                    catch (Exception ex)
                    {
                        lock (errors) errors.Add(f.Path + ": " + ex.Message);
                    }
                });
                if (errors.Count > 0)
                {
                    foreach (var e in errors) Log("받지 못했습니다: " + e);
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

        // ---------- 계정
        public string AccountName()
        {
            string acc = Path.Combine(PrismDir, "accounts.json");
            if (!File.Exists(acc)) return null;
            try
            {
                var d = Json.Deserialize<Dictionary<string, object>>(File.ReadAllText(acc));
                var list = d.ContainsKey("accounts") ? d["accounts"] as System.Collections.ArrayList : null;
                if (list == null || list.Count == 0) return null;
                string first = null;
                foreach (var o in list)
                {
                    var a = o as Dictionary<string, object>;
                    if (a == null) continue;
                    var prof = Obj(a, "profile");
                    string name = prof != null ? Str(prof, "name") : "";
                    if (string.IsNullOrEmpty(name)) name = "Microsoft 계정";
                    if (first == null) first = name;
                    if (Str(a, "active").ToLowerInvariant() == "true") return name;
                }
                return first;
            }
            catch { return null; }
        }

        IEnumerable<Process> OurPrism()
        {
            return Process.GetProcessesByName("prismlauncher").Where(x => SafePath(x).StartsWith(PrismDir, StringComparison.OrdinalIgnoreCase));
        }

        // Prism 을 열어 로그인하게 하고, 계정이 생기면 Prism 을 닫는다
        public bool LoginAndWait()
        {
            OpenPrism(false);
            Log("Prism 창에서 로그인을 기다리고 있습니다.");
            DateTime start = DateTime.UtcNow;
            while (DateTime.UtcNow - start < TimeSpan.FromMinutes(20))
            {
                Thread.Sleep(1500);
                if (AccountName() != null)
                {
                    Thread.Sleep(2000); // Prism 이 파일을 다 쓸 시간
                    ClosePrism();
                    return true;
                }
                if (DateTime.UtcNow - start > TimeSpan.FromSeconds(10) && !OurPrism().Any()) return AccountName() != null;
            }
            return false;
        }

        void ClosePrism()
        {
            foreach (var p in OurPrism().ToList())
            {
                try
                {
                    p.CloseMainWindow();
                    if (!p.WaitForExit(5000)) { p.Kill(); p.WaitForExit(3000); }
                }
                catch { }
            }
        }

        IEnumerable<Process> OurGame()
        {
            string javaDir = Path.Combine(Home, "java");
            return Process.GetProcessesByName("javaw").Concat(Process.GetProcessesByName("java"))
                .Where(x => SafePath(x).StartsWith(javaDir, StringComparison.OrdinalIgnoreCase));
        }

        public LaunchResult LaunchAndWait()
        {
            // 로그인 때 열어 둔 Prism 창이 남아 있으면 닫고 새로 실행 (메인 창 없이 게임만 뜨게)
            if (OurPrism().Any() && !OurGame().Any()) ClosePrism();
            OpenPrism(true);
            Log("게임 실행을 요청했습니다.");
            DateTime start = DateTime.UtcNow;
            bool sawPrism = false;
            while (DateTime.UtcNow - start < TimeSpan.FromMinutes(15))
            {
                Thread.Sleep(1000);
                foreach (var g in OurGame())
                {
                    try
                    {
                        g.Refresh();
                        if (g.MainWindowHandle != IntPtr.Zero && g.MainWindowTitle.StartsWith("Minecraft"))
                        {
                            Log("게임 창을 확인했습니다: " + g.MainWindowTitle);
                            return LaunchResult.Started;
                        }
                    }
                    catch { }
                }
                bool prism = OurPrism().Any();
                if (prism) sawPrism = true;
                if (sawPrism && !prism && !OurGame().Any())
                {
                    Log("Prism이 게임을 켜지 못하고 종료되었습니다. 게임 로그: " + Path.Combine(GameDir, "logs", "latest.log"));
                    return LaunchResult.Failed;
                }
            }
            return LaunchResult.Timeout;
        }

        // ---------- 셰이더 (Iris + Complementary Reimagined, Modrinth 에서 받음)
        string ShaderDir { get { return Path.Combine(GameDir, "shaderpacks"); } }

        public bool HasShaderPack()
        {
            return Directory.Exists(ShaderDir) && Directory.GetFiles(ShaderDir, "ComplementaryReimagined*.zip").Length > 0;
        }

        public void DownloadShaderPack()
        {
            string q = "https://api.modrinth.com/v2/project/complementary-reimagined/version?loaders=" + Uri.EscapeDataString("[\"iris\"]") +
                       "&game_versions=" + Uri.EscapeDataString("[\"" + McVersion + "\"]");
            string text;
            using (var wc = NewClient()) text = Encoding.UTF8.GetString(wc.DownloadData(q));
            var vs = Json.Deserialize<System.Collections.ArrayList>(text);
            if (vs == null || vs.Count == 0) throw new Exception("맞는 셰이더 버전을 찾지 못했습니다.");
            var v = (Dictionary<string, object>)vs[0];
            Dictionary<string, object> file = null;
            foreach (var o in (System.Collections.ArrayList)v["files"])
            {
                var f = (Dictionary<string, object>)o;
                if (file == null || Str(f, "primary").ToLowerInvariant() == "true") file = f;
            }
            string name = Path.GetFileName(Str(file, "filename"));
            string sha1 = Str(Obj(file, "hashes"), "sha1");
            Download(Str(file, "url"), Path.Combine(ShaderDir, name), sha1, "SHA1", 0, null);
            Log("셰이더를 받았습니다: " + name);
        }

        public void ApplyShaders()
        {
            string cfgDir = Path.Combine(GameDir, "config");
            Directory.CreateDirectory(cfgDir);
            string path = Path.Combine(cfgDir, "iris.properties");
            var lines = File.Exists(path) ? File.ReadAllLines(path).ToList() : new List<string>();
            Action<string, string> set = delegate(string k, string v)
            {
                int i = lines.FindIndex(l => l.StartsWith(k + "="));
                if (i >= 0) lines[i] = k + "=" + v; else lines.Add(k + "=" + v);
            };
            set("enableShaders", Settings.Shaders ? "true" : "false");
            if (Settings.Shaders && HasShaderPack())
                set("shaderPack", Path.GetFileName(Directory.GetFiles(ShaderDir, "ComplementaryReimagined*.zip").OrderBy(x => x).Last()));
            File.WriteAllLines(path, lines);
            Log(Settings.Shaders ? "셰이더를 켰습니다." : "셰이더를 껐습니다.");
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
                            throw new Exception("파일 검증에 실패했습니다(해시 불일치).");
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

        public static string Str(Dictionary<string, object> d, string k)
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

    enum LaunchResult { Started, Failed, Timeout }

    class UpdateInfo
    {
        public string Launcher, Pack;   // null 이면 없음
        public bool Any { get { return Launcher != null || Pack != null; } }
        public string Describe()
        {
            var parts = new List<string>();
            if (Launcher != null) parts.Add("런처 " + Launcher);
            if (Pack != null) parts.Add("모드팩 " + Pack);
            return string.Join(", ", parts.ToArray());
        }
    }

    // ------------------------------------------------------------------ 사용자 설정 (%LOCALAPPDATA%\cosmos\settings.json)
    class Settings
    {
        public int MemoryGB { get; set; }          // 0 = 자동
        public string Window { get; set; }          // default, 1280x720, ..., max
        public bool AutoJoin { get; set; }
        public bool Shaders { get; set; }

        public Settings() { Window = "default"; AutoJoin = true; }

        public static Settings Load(string home)
        {
            try
            {
                string p = Path.Combine(home, "settings.json");
                if (File.Exists(p))
                {
                    var st = new JavaScriptSerializer().Deserialize<Settings>(File.ReadAllText(p, Encoding.UTF8));
                    if (st != null) { if (string.IsNullOrEmpty(st.Window)) st.Window = "default"; return st; }
                }
            }
            catch { }
            return new Settings();
        }

        public void Save(string home)
        {
            Directory.CreateDirectory(home);
            File.WriteAllText(Path.Combine(home, "settings.json"), new JavaScriptSerializer().Serialize(this), new UTF8Encoding(false));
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
