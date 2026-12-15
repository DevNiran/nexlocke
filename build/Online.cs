using System;
using System.IO;
using System.Net;
using System.Security.Cryptography;

// Mises à jour : lit version.txt (« version empreinte ») sur la dernière publication GitHub,
// puis télécharge l'app si elle est plus récente. Rien n'est envoyé.
static class Online {
  static readonly string Home = Path.Combine(Program.Dir, "maj");
  public static readonly string Ready = Path.Combine(Home, "Nexlocke.exe");

  public static void Check() {
    string[] latest = Read("version.txt").Trim().Split(' ');
    Version v;
    if (latest.Length != 2 || !Version.TryParse(latest[0], out v) || v <= Program.Mine || (File.Exists(Ready) && Program.Of(Ready) >= v)) return;
    Directory.CreateDirectory(Home);
    string part = Ready + ".part";
    using (Client c = new Client()) c.DownloadFile(Build.Site + "Nexlocke.exe", part);
    string print;
    using (SHA256 h = SHA256.Create()) using (FileStream f = File.OpenRead(part)) print = BitConverter.ToString(h.ComputeHash(f)).Replace("-", "");
    // Fichier coupé ou différent de celui annoncé : on l'oublie.
    if (!print.Equals(latest[1], StringComparison.OrdinalIgnoreCase) || Program.Of(part) != v) { File.Delete(part); return; }
    File.Delete(Ready); File.Move(part, Ready);
  }

  public static void Clean() { try { if (File.Exists(Ready) && Program.Of(Ready) <= Program.Mine) Directory.Delete(Home, true); } catch (Exception) { } }

  static string Read(string name) { using (Client c = new Client()) return c.DownloadString(Build.Site + name); }

  class Client : WebClient {
    protected override WebRequest GetWebRequest(Uri u) { HttpWebRequest r = (HttpWebRequest)base.GetWebRequest(u); r.UserAgent = "Nexlocke"; r.Timeout = 20000; return r; }
  }
}
