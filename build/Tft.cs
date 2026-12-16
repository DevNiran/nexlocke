using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;
using System.Web.Script.Serialization;

// TFT lancé sans le client LoL : il n'ouvre aucun accès local, mais écrit le résultat de chaque partie dans un fichier.
// Lecture seule. On n'en garde que la place et le plateau final du joueur de ce PC.
class Tft {
  readonly string logs, output;
  readonly JavaScriptSerializer json = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };
  List<object> kept = new List<object>(); // { key : compte, game : partie }, la plus récente d'abord
  string session, me;
  DateTime seen;

  public Dictionary<string, object> Account { get; private set; }

  public Tft(string logs, string output) {
    this.logs = logs; this.output = output;
    try { kept.AddRange((object[])json.DeserializeObject(File.ReadAllText(output))); } catch (Exception) { } // premier lancement
  }

  public static bool Running { get {
    Process[] all = Process.GetProcessesByName("TFTClient-Win64-Shipping");
    foreach (Process p in all) p.Dispose();
    return all.Length > 0;
  } }

  public void Poll() {
    try { Who(); Last(); } catch (IOException) { } catch (UnauthorizedAccessException) { } catch (ArgumentException) { } // fichier en cours d'écriture : on réessaie au prochain passage
  }

  // Ajoute les parties retenues à celles lues dans le client LoL, sans doublon.
  public object[] With(object games, object key) {
    List<object> list = new List<object>(); HashSet<string> ids = new HashSet<string>();
    IEnumerable read = games as IEnumerable;
    if (read != null) foreach (object g in read) { list.Add(g); ids.Add(Convert.ToString(Lcu.Val(g, "id"))); }
    foreach (object k in kept) if (key != null && key.Equals(Lcu.Val(k, "key")) && ids.Add(Convert.ToString(Lcu.Val(Lcu.Val(k, "game"), "id")))) list.Add(Lcu.Val(k, "game"));
    return list.ToArray();
  }

  static StreamReader Open(string file) { return new StreamReader(new FileStream(file, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete), Encoding.UTF8); }

  // Le journal dit quel compte est connecté. Une nouvelle première ligne veut dire une nouvelle ouverture de TFT.
  void Who() {
    string file = Path.Combine(logs, "TFT.log");
    if (!File.Exists(file)) return;
    using (StreamReader r = Open(file)) {
      string line = r.ReadLine();
      if (line != session) { session = line; me = null; Account = null; seen = DateTime.MinValue; }
      while (me == null && (line = r.ReadLine()) != null) {
        if (line.IndexOf("gaps-session-service", StringComparison.Ordinal) < 0) continue;
        Match m = Regex.Match(line, "puuid\\\\*\"\\s*:\\s*\\\\*\"([0-9a-f-]{36})");
        if (m.Success) { me = m.Groups[1].Value; Account = new Dictionary<string, object> { { "key", Lcu.Key(me) } }; }
      }
    }
  }

  // TFT écrit aussi ce fichier à chaque coupure réseau, avec le classement du moment.
  // La place est définitive quand le joueur n'a plus de vie, ou quand il ne reste que lui (ou son équipe en Double Up).
  static bool Over(object me, IEnumerable people) {
    if (Life(me) <= 0) return true;
    int team = Convert.ToInt32(Lcu.Val(me, "partnerGroupId"));
    foreach (object p in people) if (p != me && Life(p) > 0 && (team == 0 || Convert.ToInt32(Lcu.Val(p, "partnerGroupId")) != team)) return false;
    return true;
  }
  static double Life(object p) { return Convert.ToDouble(Lcu.Val(p, "health")); }

  void Last() {
    string file = Path.Combine(logs, "TFTEoGStats.json");
    if (me == null || !File.Exists(file)) return;
    DateTime at = File.GetLastWriteTimeUtc(file);
    if (at == seen) return;
    object o;
    using (StreamReader r = Open(file)) o = json.DeserializeObject(r.ReadToEnd());
    object block = Lcu.Val(o, "statsBlock"); IEnumerable people = Lcu.Val(block, "players") as IEnumerable;
    object id = Lcu.Val(o, "gameId");
    if (people != null && id != null) foreach (object p in people) {
      if (!me.Equals(Lcu.Val(p, "PUUID"))) continue;
      Account["name"] = Lcu.Val(p, "riotIdGameName"); Account["tag"] = Lcu.Val(p, "riotIdTagLine"); Account["icon"] = Lcu.Val(p, "summonerIconID");
      int place = Convert.ToInt32(Lcu.Val(p, "ffaStanding"));
      if (place < 1 || place > 8 || !Over(p, people)) break;
      List<object> units = new List<object>(); IEnumerable board = Lcu.Val(p, "boardPieces") as IEnumerable;
      if (board != null) foreach (object u in board) units.Add(new object[] { Lcu.Val(u, "championName"), Lcu.Val(u, "starLevel") });
      int set; int.TryParse(Regex.Match(Convert.ToString(Lcu.Val(block, "setCoreName")), "\\d+$").Value, out set);
      long start = (long)(at - new DateTime(1970, 1, 1)).TotalMilliseconds - Convert.ToInt64(Lcu.Val(block, "gameLengthSeconds")) * 1000;
      string key = (string)Account["key"], game = Convert.ToString(id);
      kept.RemoveAll(k => key.Equals(Lcu.Val(k, "key")) && Convert.ToString(Lcu.Val(Lcu.Val(k, "game"), "id")) == game);
      kept.Insert(0, new Dictionary<string, object> { { "key", key }, { "game", new Dictionary<string, object> { { "id", id }, { "at", start }, { "queue", Lcu.Val(o, "queueId") }, { "set", set }, { "place", place }, { "level", null }, { "units", units } } } });
      if (kept.Count > 20) kept.RemoveRange(20, kept.Count - 20);
      File.WriteAllText(output, json.Serialize(kept), new UTF8Encoding(false));
      break;
    }
    seen = at;
  }
}
