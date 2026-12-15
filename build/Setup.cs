using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Windows.Forms;
using Microsoft.Win32;

// Installation pour l'utilisateur courant : menu Démarrer (donc la recherche Windows), Bureau et liste des applications.
static class Setup {
  const string Name = "Nexlocke", Old = "Nuzlocke", List = @"Software\Microsoft\Windows\CurrentVersion\Uninstall\", Key = List + Name;
  static readonly string Home = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Programs", Name);
  public static readonly string Target = Path.Combine(Home, Name + ".exe");
  static readonly string[] Links = {
    Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs), Name + ".lnk"),
    Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), Name + ".lnk") };
  public static bool Here { get { return string.Equals(Program.Exe, Target, StringComparison.OrdinalIgnoreCase); } }

  public static void Install() {
    Directory.CreateDirectory(Home);
    if (!Here) Place();
    foreach (string link in Links) Link(link);
    Register();
  }

  // Pose cette version à la place de celle installée, même si elle est ouverte.
  public static void Place() {
    string fresh = Target + ".new", old = Target + ".old";
    File.Copy(Program.Exe, fresh, true);
    if (File.Exists(Target)) { File.Delete(old); File.Move(Target, old); }
    File.Move(fresh, Target);
  }

  // --- Passage de l'ancien nom (Nuzlocke) au nouveau ---
  static readonly string OldHome = Path.Combine(Path.GetDirectoryName(Home), Old);
  static string OldLink(string link) { return Path.Combine(Path.GetDirectoryName(link), Old + ".lnk"); }
  public static bool HasOld { get { using (RegistryKey k = Registry.CurrentUser.OpenSubKey(List + Old)) return k != null; } }
  public static void Rename() {
    Directory.CreateDirectory(Home); Place();
    // Le raccourci du Bureau n'est recréé que s'il existait encore.
    foreach (string link in Links) if (link == Links[0] || File.Exists(OldLink(link))) Link(link);
    Register();
    foreach (string link in Links) File.Delete(OldLink(link));
    Registry.CurrentUser.DeleteSubKey(List + Old, false);
  }
  // L'ancien fichier est encore ouvert juste après le passage : on réessaie un peu plus tard.
  public static void Sweep() {
    if (!Directory.Exists(OldHome) || HasOld) return;
    System.Threading.Thread t = new System.Threading.Thread(() => { for (int i = 0; i < 10 && Directory.Exists(OldHome); i++) {
      System.Threading.Thread.Sleep(2000);
      try { foreach (string x in new string[] { "", ".old", ".new" }) File.Delete(Path.Combine(OldHome, Old + ".exe" + x)); Directory.Delete(OldHome); } catch (Exception) { }
    } });
    t.IsBackground = true; t.Start();
  }

  static void Link(string path) {
    Type t = Type.GetTypeFromProgID("WScript.Shell");
    object shell = Activator.CreateInstance(t);
    object s = t.InvokeMember("CreateShortcut", BindingFlags.InvokeMethod, null, shell, new object[] { path });
    Action<string, string> set = (k, v) => s.GetType().InvokeMember(k, BindingFlags.SetProperty, null, s, new object[] { v });
    set("TargetPath", Target); set("WorkingDirectory", Home); set("IconLocation", Target + ",0"); set("Description", "Nexlocke, le défi pour LoL et TFT");
    s.GetType().InvokeMember("Save", BindingFlags.InvokeMethod, null, s, null);
  }

  public static void Register() {
    using (RegistryKey k = Registry.CurrentUser.CreateSubKey(Key)) {
      k.SetValue("DisplayName", Name); k.SetValue("DisplayIcon", Target + ",0"); k.SetValue("InstallLocation", Home);
      k.SetValue("DisplayVersion", Assembly.GetExecutingAssembly().GetName().Version.ToString());
      k.SetValue("UninstallString", "\"" + Target + "\" --desinstaller");
      k.SetValue("EstimatedSize", (int)(new FileInfo(Target).Length / 1024), RegistryValueKind.DWord);
      k.SetValue("NoModify", 1, RegistryValueKind.DWord); k.SetValue("NoRepair", 1, RegistryValueKind.DWord);
    }
  }

  public static void Remove(bool quiet) {
    if (!quiet && MessageBox.Show("Désinstaller Nexlocke ?\n\nTes runs restent enregistrées sur ce PC : tu les retrouveras si tu réinstalles l'app.", Name, MessageBoxButtons.OKCancel, MessageBoxIcon.Question) != DialogResult.OK) return;
    foreach (string link in Links) File.Delete(link);
    Registry.CurrentUser.DeleteSubKey(Key, false);
    // Un programme ne peut pas s'effacer lui-même : Windows s'en charge juste après sa fermeture.
    ProcessStartInfo p = new ProcessStartInfo("cmd.exe", "/c ping -n 4 127.0.0.1 >nul & del /q \"" + Target + "\" \"" + Target + ".old\" \"" + Target + ".new\" & rmdir \"" + Home + "\"");
    p.CreateNoWindow = true; p.UseShellExecute = false; p.WorkingDirectory = Path.GetTempPath();
    Process.Start(p);
  }
}
