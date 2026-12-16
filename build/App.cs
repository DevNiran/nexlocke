using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

[assembly: AssemblyTitle("Nexlocke")]
[assembly: AssemblyProduct("Nexlocke")]

static class Program {
  public const string Folder = "NuzlockeLoL"; // Ancien nom gardé exprès : les sauvegardes sont là.
  public static readonly string Dir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), Folder);

  [STAThread]
  static void Main(string[] args) {
    Args = args;
    AppDomain.CurrentDomain.AssemblyResolve += delegate(object o, ResolveEventArgs a) {
      byte[] b = Resource(new AssemblyName(a.Name).Name + ".dll");
      return b == null ? null : Assembly.Load(b);
    };
    SetProcessDPIAware();
    Application.EnableVisualStyles();
    string verb = args.Length > 0 ? args[0] : "";
    if (verb == "--installer" || verb == "--desinstaller") {
      try { if (verb == "--installer") Setup.Install(); else Setup.Remove(args.Length > 1 && args[1] == "--silencieux"); }
      catch (Exception e) { Fail(e); Environment.ExitCode = 1; }
      return;
    }
    bool first;
    using (Mutex gate = new Mutex(true, Folder + "-app", out first)) {
      // Après une mise à jour, l'ancienne fenêtre finit de se fermer.
      if (!first && Updated) try { first = gate.WaitOne(15000); } catch (AbandonedMutexException) { first = true; }
      if (!first) {
        foreach (Process q in Process.GetProcesses()) if ((q.ProcessName.StartsWith("Nexlocke") || q.ProcessName.StartsWith("Nuzlocke")) && q.MainWindowHandle != IntPtr.Zero) {
          IntPtr w = q.MainWindowHandle; if (IsIconic(w)) ShowWindow(w, 9); SetForegroundWindow(w); break;
        }
        return;
      }
      try { Start(); }
      catch (Exception e) { Fail(e); }
      if (Relaunch != null) { gate.ReleaseMutex(); Process.Start(Next, Relaunch); }
    }
  }

  // --- Mise à jour automatique ---
  // Une version plus récente peut être posée à la place de ce fichier, ou téléchargée (Online).
  public static string[] Args;
  public static string Relaunch;
  static string Next = Application.ExecutablePath;
  public static readonly string Exe = Application.ExecutablePath;
  public static bool Updated { get { return Args.Length > 0 && Args[0] == "--maj"; } }
  public static readonly Version Mine = Assembly.GetExecutingAssembly().GetName().Version;
  public static Version Of(string f) { try { return AssemblyName.GetAssemblyName(f).Version; } catch (Exception) { return new Version(0, 0); } }

  public static string Newer() {
    string best = null; Version top = Mine;
    foreach (string f in new string[] { Exe, Online.Ready }) if (File.Exists(f)) { Version v = Of(f); if (v > top) { top = v; best = f; } }
    return best;
  }
  // Un exe ouvert ne peut pas être écrasé, mais il peut être renommé.
  public static bool Install(string from) {
    if (string.Equals(from, Exe, StringComparison.OrdinalIgnoreCase)) return true;
    string fresh = Exe + ".new", old = Exe + ".old";
    try {
      File.Copy(from, fresh, true);
      if (Of(fresh) <= Mine) return false;
      File.Delete(old); File.Move(Exe, old);
      try { File.Move(fresh, Exe); } catch (Exception) { File.Move(old, Exe); throw; }
      return true;
    } catch (Exception) { return false; }
  }
  static void Clean() { foreach (string x in new string[] { ".old", ".new" }) try { File.Delete(Exe + x); } catch (Exception) { } }

  // Méthode à part : les composants embarqués doivent pouvoir se charger avant elle.
  static void Start() {
    ServicePointManager.SecurityProtocol = SecurityProtocolType.Tls12;
    Directory.CreateDirectory(Dir);
    Environment.CurrentDirectory = Dir; // Ne pas retenir le dossier d'où l'app a été lancée.
    Clean(); Online.Clean();
    // L'app est installée : on ouvre toujours cette copie-là, à jour.
    if (!Setup.Here && (File.Exists(Setup.Target) || Setup.HasOld)) try {
      if (Setup.HasOld) Setup.Rename(); else if (Of(Setup.Target) < Mine) Setup.Place();
      Next = Setup.Target; Relaunch = string.Join(" ", Args); return;
    } catch (Exception) { }
    if (!Setup.Here && !Updated && MessageBox.Show("Installer Nexlocke sur ce PC ?\n\nElle sera dans le menu Démarrer et sur le Bureau, et se mettra à jour toute seule.\nRéponds Non pour l'ouvrir une fois sans l'installer.", "Nexlocke", MessageBoxButtons.YesNo, MessageBoxIcon.Question) == DialogResult.Yes) {
      Setup.Install(); Next = Setup.Target; Relaunch = ""; return;
    }
    if (Setup.Here) Setup.Sweep();
    if (Setup.Here && Updated) try { Setup.Register(); } catch (Exception) { }
    string newer = Updated ? null : Newer();
    if (newer != null && Install(newer)) { Relaunch = "--maj"; return; }
    if (!Migrate()) return;
    File.WriteAllBytes(Path.Combine(Dir, "index.html"), Resource("index.html"));
    string loader = Path.Combine(Dir, "WebView2Loader.dll");
    byte[] bytes = Resource("WebView2Loader.dll");
    if (!File.Exists(loader) || new FileInfo(loader).Length != bytes.Length) File.WriteAllBytes(loader, bytes);
    CoreWebView2Environment.SetLoaderDllFolderPath(Dir);
    Application.Run(new Shell());
  }

  // Reprend la run de l'ancienne version, qui s'ouvrait dans une fenêtre Edge. L'original est conservé.
  static bool Migrate() {
    string old = Path.Combine(Dir, "profil", "Default", "Local Storage"), now = Path.Combine(Dir, "fenetre");
    if (Directory.Exists(now) || !Directory.Exists(old)) return true;
    while (File.Exists(Path.Combine(Dir, "profil", "lockfile")))
      if (MessageBox.Show("L'ancienne fenêtre de Nuzlocke LoL est encore ouverte.\n\nFerme-la, puis clique sur OK pour reprendre ta run ici.", "Nexlocke", MessageBoxButtons.OKCancel, MessageBoxIcon.Information) != DialogResult.OK) return false;
    string tmp = now + ".tmp";
    if (Directory.Exists(tmp)) Directory.Delete(tmp, true);
    Copy(old, Path.Combine(tmp, "EBWebView", "Default", "Local Storage"));
    Directory.Move(tmp, now);
    return true;
  }

  static void Copy(string from, string to) {
    Directory.CreateDirectory(to);
    foreach (string f in Directory.GetFiles(from)) if (Path.GetFileName(f) != "LOCK") File.Copy(f, Path.Combine(to, Path.GetFileName(f)), true);
    foreach (string d in Directory.GetDirectories(from)) Copy(d, Path.Combine(to, Path.GetFileName(d)));
  }

  static byte[] Resource(string name) {
    using (Stream s = Assembly.GetExecutingAssembly().GetManifestResourceStream(name)) {
      if (s == null) return null;
      using (MemoryStream m = new MemoryStream()) { s.CopyTo(m); return m.ToArray(); }
    }
  }

  public static void Fail(Exception e) {
    string why = e is WebView2RuntimeNotFoundException ? "Il manque le composant Microsoft WebView2, normalement fourni avec Windows 11." : e.Message;
    MessageBox.Show("Impossible de lancer Nexlocke.\n\n" + why, "Nexlocke", MessageBoxButtons.OK, MessageBoxIcon.Error);
  }

  [DllImport("user32.dll")] static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] static extern bool ShowWindow(IntPtr h, int cmd);
  [DllImport("user32.dll")] static extern bool IsIconic(IntPtr h);
}

class Shell : Form {
  readonly WebView2 view = new WebView2();
  readonly string page = new Uri(Path.Combine(Program.Dir, "index.html")).AbsoluteUri;

  public Shell() {
    Text = "Nexlocke";
    Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
    BackColor = Color.FromArgb(15, 15, 20);
    StartPosition = FormStartPosition.Manual;
    float k; using (Graphics g = CreateGraphics()) k = g.DpiX / 96f;
    MinimumSize = new Size((int)(420 * k), (int)(500 * k));
    Center(Screen.FromPoint(Cursor.Position).WorkingArea, (int)(1500 * k), (int)(960 * k));
    view.Dock = DockStyle.Fill;
    view.DefaultBackgroundColor = BackColor;
    Controls.Add(view);
    int dark = 1; DwmSetWindowAttribute(Handle, 20, ref dark, 4);
    if (Program.Updated && Program.Args.Length == 6) try {
      int[] n = new int[5]; for (int i = 0; i < 5; i++) n[i] = int.Parse(Program.Args[i + 1]);
      // Même place qu'avant, sauf si la fenêtre débordait de l'écran.
      Rectangle r = new Rectangle(n[0], n[1], n[2], n[3]), area = Screen.FromRectangle(r).WorkingArea;
      if (Rectangle.Inflate(area, 12, 12).Contains(r)) Bounds = r; else Center(area, r.Width, r.Height);
      if (n[4] == 1) WindowState = FormWindowState.Maximized;
      if (n[4] >= 2) Shown += delegate { if (n[4] == 3) WindowState = FormWindowState.Maximized; Full(true); };
    } catch (FormatException) { }
    Load += delegate { Open(); };
    watch.Interval = 3000; watch.Tick += delegate { Look(); }; watch.Start();
  }

  readonly System.Windows.Forms.Timer watch = new System.Windows.Forms.Timer();
  string ready;
  void Look() {
    if (view.CoreWebView2 == null || (ready = Program.Newer()) == null) return;
    watch.Stop(); view.CoreWebView2.PostWebMessageAsString("update");
  }
  void Renew() {
    if (ready == null || !Program.Install(ready)) { ready = null; view.CoreWebView2.Reload(); return; }
    Rectangle r = full ? before : WindowState == FormWindowState.Normal ? Bounds : RestoreBounds;
    int mode = full ? (wasMax ? 3 : 2) : WindowState == FormWindowState.Maximized ? 1 : 0;
    Program.Relaunch = string.Format("--maj {0} {1} {2} {3} {4}", r.X, r.Y, r.Width, r.Height, mode);
    Close();
  }

  // Au milieu de l'écran, calculé avec la taille finale de la fenêtre.
  void Center(Rectangle area, int w, int h) {
    w = Math.Min(w, area.Width); h = Math.Min(h, area.Height);
    Bounds = new Rectangle(area.X + (area.Width - w) / 2, area.Y + (area.Height - h) / 2, w, h);
  }

  bool full, wasMax; Rectangle before; DateTime toggled;
  void Full(bool on) {
    if (on == full || (DateTime.UtcNow - toggled).TotalMilliseconds < 250) return;
    toggled = DateTime.UtcNow; full = on;
    if (on) {
      wasMax = WindowState == FormWindowState.Maximized;
      if (WindowState != FormWindowState.Normal) WindowState = FormWindowState.Normal;
      before = Bounds; Rectangle screen = Screen.FromControl(this).Bounds;
      FormBorderStyle = FormBorderStyle.None; Bounds = screen;
    } else {
      FormBorderStyle = FormBorderStyle.Sizable; Bounds = before;
      if (wasMax) WindowState = FormWindowState.Maximized;
      int dark = 1; DwmSetWindowAttribute(Handle, 20, ref dark, 4);
    }
    if (view.CoreWebView2 != null) view.CoreWebView2.PostWebMessageAsString(on ? "full" : "window");
  }
  // Quand le clavier n'est pas dans la page.
  protected override bool ProcessCmdKey(ref Message m, Keys k) {
    if (k == Keys.F11) { Full(!full); return true; }
    if (k == Keys.Escape && full && !view.ContainsFocus) { Full(false); return true; }
    return base.ProcessCmdKey(ref m, k);
  }

  async void Open() {
    try {
      Lcu lcu = new Lcu(Path.Combine(Program.Dir, "lol.js"), new Tft(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), @"TFT\Saved\Logs"), Path.Combine(Program.Dir, "tft-parties.json")));
      lcu.Closed();
      Vault vault = new Vault(Path.Combine(Program.Dir, "sauvegardes"));
      await view.EnsureCoreWebView2Async(await CoreWebView2Environment.CreateAsync(null, Path.Combine(Program.Dir, "fenetre")));
      CoreWebView2 web = view.CoreWebView2;
      web.Settings.AreDefaultContextMenusEnabled = false;
      web.Settings.AreBrowserAcceleratorKeysEnabled = false;
      web.Settings.IsStatusBarEnabled = false;
      web.Settings.AreDevToolsEnabled = false;
      // La fenêtre n'affiche que l'application, jamais un site.
      web.NavigationStarting += (s, e) => { if (e.Uri != page) e.Cancel = true; };
      web.NewWindowRequested += (s, e) => { e.Handled = true; };
      web.WebMessageReceived += (s, e) => { string k = e.TryGetWebMessageAsString(); if (k == "full") Full(!full); else if (k == "leave") Full(false); else if (k == "restart") Renew(); else if (k == "flash") Flash(); else if (k != null) { string answer = vault.Handle(k); if (answer != null) web.PostWebMessageAsString(answer); } };
      web.NavigationCompleted += (s, e) => { if (full) web.PostWebMessageAsString("full"); };
      web.Navigate(page);
      // Windows ralentit les minuteurs d'une page cachée derrière le jeu : on la prévient directement.
      lcu.Changed = () => { try { BeginInvoke((Action)(() => web.PostWebMessageAsString("lol"))); } catch (InvalidOperationException) { } };
      Thread t = new Thread(() => { while (true) { try { lcu.Poll(); } catch (Exception) { lcu.Closed(); } Thread.Sleep(lcu.Fast ? 1000 : 3000); } });
      t.IsBackground = true; t.Start();
      Thread o = new Thread(() => { while (true) { Thread.Sleep(5000); try { Online.Check(); } catch (Exception) { } Thread.Sleep(TimeSpan.FromHours(3)); } }); // pas d'internet : on réessaiera
      o.IsBackground = true; o.Start();
      string advice = Path.Combine(Program.Dir, "riot.js");
      Thread a = new Thread(() => { while (true) { Thread.Sleep(20000); try { if (lcu.Advice(advice)) BeginInvoke((Action)(() => web.PostWebMessageAsString("riot"))); } catch (Exception) { } } }); // le client se ferme ou redémarre : on réessaiera
      a.IsBackground = true; a.Start();
    } catch (Exception e) { Program.Fail(e); Close(); }
  }

  // Fait clignoter l'icône dans la barre des tâches, sans prendre la place du jeu.
  void Flash() {
    if (ActiveForm == this) return;
    FlashInfo f = new FlashInfo(); f.size = (uint)Marshal.SizeOf(f); f.window = Handle; f.flags = 2 | 12; f.count = 5; // barre des tâches, jusqu'au retour sur la fenêtre
    FlashWindowEx(ref f);
  }
  [StructLayout(LayoutKind.Sequential)] struct FlashInfo { public uint size; public IntPtr window; public uint flags, count, rate; }
  [DllImport("user32.dll")] static extern bool FlashWindowEx(ref FlashInfo f);
  [DllImport("dwmapi.dll")] static extern int DwmSetWindowAttribute(IntPtr h, int attribute, ref int value, int size);
}
