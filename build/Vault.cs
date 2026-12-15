using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;
using System.Web.Script.Serialization;

// Copies de secours des runs : une par jour, les 14 dernières, à côté du stockage de la page.
class Vault {
  const int Keep = 14;
  const string Before = "avant-retour";
  readonly string dir;
  public Vault(string dir) { this.dir = dir; }

  // Renvoie la réponse à donner à la page, ou null.
  public string Handle(string message) {
    int i = message.IndexOf('|'); string verb = i < 0 ? message : message.Substring(0, i), rest = i < 0 ? "" : message.Substring(i + 1);
    try {
      if (verb == "save") { Write(DateTime.Now.ToString("yyyy-MM-dd"), rest); Prune(); return "copies|" + List(); }
      if (verb == "keep") { Write(Before, rest); return "kept"; }
      if (verb == "copies") return "copies|" + List();
      if (verb == "read" && Regex.IsMatch(rest, @"^(\d{4}-\d\d-\d\d|" + Before + ")$")) return "copy|" + File.ReadAllText(Name(rest), Encoding.UTF8);
    } catch (IOException) { return "copyfail|" + verb; } catch (UnauthorizedAccessException) { return "copyfail|" + verb; }
    return null;
  }

  string Name(string day) { return Path.Combine(dir, day + ".json"); }

  void Write(string name, string text) {
    Directory.CreateDirectory(dir);
    string to = Name(name), tmp = to + ".tmp";
    File.WriteAllText(tmp, text, new UTF8Encoding(false));
    if (File.Exists(to)) File.Replace(tmp, to, null); else File.Move(tmp, to);
  }

  List<string> Days() {
    List<string> days = new List<string>();
    if (Directory.Exists(dir)) foreach (string f in Directory.GetFiles(dir, "????-??-??.json")) days.Add(Path.GetFileNameWithoutExtension(f));
    days.Sort(StringComparer.Ordinal); days.Reverse(); return days;
  }

  void Prune() { List<string> days = Days(); for (int i = Keep; i < days.Count; i++) File.Delete(Name(days[i])); }

  string List() {
    List<string> all = Days(); if (File.Exists(Name(Before))) all.Add(Before);
    return new JavaScriptSerializer().Serialize(all);
  }
}
