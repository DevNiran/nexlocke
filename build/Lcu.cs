using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Net;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Web.Script.Serialization;

// Lit le client LoL ouvert sur ce PC (requêtes GET vers 127.0.0.1 uniquement) et écrit
// l'essentiel dans lol.js, que la page recharge. Le mot de passe local du client n'y figure jamais.
class Lcu {
  readonly string output;
  readonly Tft tft;
  bool alone; // TFT ouvert sans le client LoL
  readonly JavaScriptSerializer json = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };
  string last, phase = "";
  object games = new object[0], tgames = new object[0], account, solo, flex, rtft, rdbl, mastery, skins, queue;
  int tick, skinWait; string skinOf;
  readonly Dictionary<string, object[]> kills = new Dictionary<string, object[]>(); // partie -> ennemis tués, équipe ennemie

  public Lcu(string output, Tft tft) { this.output = output; this.tft = tft; }

  public void Closed() { phase = ""; tick = 0; games = tgames = new object[0]; account = solo = flex = rtft = rdbl = mastery = skins = null; skinWait = 0;
    // Sans client LoL, TFT peut être ouvert seul.
    alone = Tft.Running;
    if (alone) Write(new Dictionary<string, object> { { "open", true }, { "tft", true }, { "phase", "" }, { "account", tft.Account }, { "tgames", tft.With(null, Val(tft.Account, "key")) } });
    else Write(new Dictionary<string, object> { { "open", false } });
  }

  public bool Fast { get { return alone || phase == "ChampSelect"; } }
  public Action Changed; // lol.js vient de changer

  public void Poll() {
    tft.Poll();
    string[] login = Login();
    if (login == null) { Closed(); return; }
    object p;
    try { p = Get(login, "/lol-gameflow/v1/gameflow-phase"); }
    catch { Closed(); return; }
    alone = false;
    string now = p as string ?? "";
    if (now != phase) { phase = now; tick = 0; }
    // En sélection, on ne relit que le choix du champion, pour réagir vite.
    bool select = phase == "ChampSelect";
    if (select ? account == null : tick++ % 5 == 0) {
      string me = null;
      try { object s = Get(login, "/lol-summoner/v1/current-summoner"); me = Val(s, "puuid") as string; account = Account(s); Skins(login, me, Val(s, "summonerId")); } catch { }
      try { mastery = Mastery(Get(login, "/lol-champion-mastery/v1/local-player/champion-mastery")); } catch { }
      try { games = Games(Get(login, "/lol-match-history/v1/products/lol/current-summoner/matches?begIndex=0&endIndex=19")); } catch { }
      try { object r = Get(login, "/lol-ranked/v1/current-ranked-stats"); solo = Rank(r, "RANKED_SOLO_5x5"); flex = Rank(r, "RANKED_FLEX_SR"); rtft = Rank(r, "RANKED_TFT"); rdbl = Rank(r, "RANKED_TFT_DOUBLE_UP"); } catch { }
      if (!string.IsNullOrEmpty(me)) try { tgames = Boards(Get(login, "/lol-match-history/v1/products/tft/" + Uri.EscapeDataString(me) + "/matches?begin=0&count=10"), me); } catch { }
    }
    if (!select) Kills(login);
    object pick = null;
    if (select) try {
      if (queue == null) queue = Val(Get(login, "/lol-gameflow/v1/session"), "gameData");
      pick = Pick(Get(login, "/lol-champ-select/v1/session"), queue);
    } catch { } else queue = null;
    Write(new Dictionary<string, object> { { "open", true }, { "phase", phase }, { "pick", pick }, { "account", account }, { "solo", solo }, { "flex", flex }, { "mastery", mastery }, { "games", games }, { "rtft", rtft }, { "rdbl", rdbl }, { "tgames", tft.With(tgames, Val(account, "key")) }, { "skins", skins } });
  }

  object Get(string[] login, string path) {
    HttpWebRequest r = (HttpWebRequest)WebRequest.Create(login[4] + "://127.0.0.1:" + int.Parse(login[2]) + path);
    r.Proxy = null; r.Timeout = r.ReadWriteTimeout = 8000; r.AllowAutoRedirect = false;
    r.Headers[HttpRequestHeader.Authorization] = "Basic " + Convert.ToBase64String(Encoding.ASCII.GetBytes("riot:" + login[3]));
    // Le client utilise un certificat interne à Riot ; la requête ne quitte pas ce PC.
    r.ServerCertificateValidationCallback = delegate { return true; };
    using (WebResponse a = r.GetResponse())
    using (StreamReader s = new StreamReader(a.GetResponseStream(), Encoding.UTF8)) return json.DeserializeObject(s.ReadToEnd());
  }

  // Skins possédés, hors apparence de base : [numéro, nom]. Au-delà de 10000, ce sont des copies de champions (« Annie Classic »), pas les vrais. La liste est lourde, on la relit toutes les 5 minutes environ.
  void Skins(string[] login, string me, object summoner) {
    if (skinOf != me) { skins = null; skinWait = 0; skinOf = me; }
    if (skinWait-- > 0) return;
    try {
      List<object> own = new List<object>();
      foreach (object s in (IEnumerable)Get(login, "/lol-champions/v1/inventories/" + Convert.ToInt64(summoner) + "/skins-minimal"))
        if (Convert.ToInt32(Val(s, "championId")) < 10000 && true.Equals(Val(Val(s, "ownership"), "owned")) && !true.Equals(Val(s, "isBase"))) own.Add(new object[] { Val(s, "id"), Val(s, "name") });
      skins = own; skinWait = 20;
    } catch { }
  }

  internal static object Val(object o, string key) {
    Dictionary<string, object> d = o as Dictionary<string, object>; object v;
    return d != null && d.TryGetValue(key, out v) ? v : null;
  }

  // Complète les parties avec les champions ennemis tués, les plus récentes d'abord, deux par passage.
  void Kills(string[] login) {
    IEnumerable<object> list = games as IEnumerable<object>;
    if (list == null) return;
    int left = 2;
    foreach (object o in list) {
      Dictionary<string, object> g = (Dictionary<string, object>)o; string id = Convert.ToString(g["id"]);
      if (!kills.ContainsKey(id) && left-- > 0)
        try { kills[id] = Victims(Get(login, "/lol-match-history/v1/games/" + id), Get(login, "/lol-match-history/v1/game-timelines/" + id), Convert.ToInt32(g["me"]), Convert.ToInt32(g["k"])); } catch { }
      object[] v;
      if (kills.TryGetValue(id, out v) && v != null) { g["killed"] = v[0]; g["foes"] = v[1]; }
    }
  }

  static object[] Victims(object game, object timeline, int me, int expected) {
    Dictionary<int, object> who = new Dictionary<int, object>(), team = new Dictionary<int, object>();
    foreach (object q in (IEnumerable)Val(game, "participants")) { int n = Convert.ToInt32(Val(q, "participantId")); who[n] = Val(q, "championId"); team[n] = Val(q, "teamId"); }
    List<object> foes = new List<object>(), dead = new List<object>(); int count = 0;
    foreach (int n in who.Keys) if (!team[n].Equals(team[me])) foes.Add(who[n]);
    foreach (object f in (IEnumerable)Val(timeline, "frames")) foreach (object e in (IEnumerable)Val(f, "events")) {
      if (!"CHAMPION_KILL".Equals(Val(e, "type")) || Convert.ToInt32(Val(e, "killerId")) != me) continue;
      count++; object c = who[Convert.ToInt32(Val(e, "victimId"))]; if (!dead.Contains(c)) dead.Add(c);
    }
    if (count < expected) throw new InvalidDataException(); // chronologie pas encore complète : on réessaiera
    return new object[] { dead, foes };
  }

  // Rôles, runes et sorts conseillés par Riot, lus dans le client à chaque nouveau patch (ou après 3 jours).
  // Hors partie seulement, doucement, et le fichier n'est remplacé que si la lecture est complète.
  bool Idle { get { return phase == "None" || phase == "Lobby"; } }
  public bool Advice(string file) {
    string[] login = Idle ? Login() : null;
    if (login == null) return false;
    string patch = Get(login, "/lol-patch/v1/game-version") as string;
    if (string.IsNullOrEmpty(patch)) return false;
    patch = patch.Split('+')[0];
    if (File.Exists(file) && DateTime.UtcNow - File.GetLastWriteTimeUtc(file) < TimeSpan.FromDays(3)) using (StreamReader r = new StreamReader(file)) if (r.ReadLine() == "//" + patch) return false;
    Dictionary<string, object> all = new Dictionary<string, object>(), list = (Dictionary<string, object>)Get(login, "/lol-perks/v1/recommended-champion-positions");
    int failed = 0;
    foreach (KeyValuePair<string, object> c in list) {
      if (!Idle) return false;
      int id = int.Parse(c.Key); if (id <= 0 || id >= 10000) continue;
      try {
        Dictionary<string, object> roles = new Dictionary<string, object>();
        foreach (object role in (IEnumerable)Val(c.Value, "recommendedPositions")) {
          List<object> pages = new List<object>();
          foreach (object g in (IEnumerable)Get(login, "/lol-perks/v1/recommended-pages/champion/" + id + "/position/" + Uri.EscapeDataString((string)role) + "/map/11")) {
            List<object> perks = new List<object>(); foreach (object k in (IEnumerable)Val(g, "perks")) perks.Add(Val(k, "id"));
            pages.Add(new Dictionary<string, object> { { "p", Val(g, "primaryPerkStyleId") }, { "s", Val(g, "secondaryPerkStyleId") }, { "k", perks }, { "sp", Val(g, "summonerSpellIds") } });
          }
          if (pages.Count > 0) roles[(string)role] = pages;
          System.Threading.Thread.Sleep(40);
        }
        object info = Get(login, "/lol-game-data/assets/v1/champions/" + id + ".json");
        all[c.Key] = new Dictionary<string, object> { { "roles", roles }, { "play", Val(info, "playstyleInfo") }, { "dmg", Val(Val(info, "tacticalInfo"), "damageType") }, { "diff", Val(Val(info, "tacticalInfo"), "difficulty") } };
      } catch (WebException) { if (++failed > 5) return false; }
    }
    if (all.Count < 100) return false;
    string text = "//" + patch + "\nwindow.onRiot(" + json.Serialize(new Dictionary<string, object> { { "patch", patch }, { "at", DateTime.Now.ToString("yyyy-MM-dd") }, { "champs", all } }) + ");", tmp = file + ".tmp";
    File.WriteAllText(tmp, text, new UTF8Encoding(false));
    if (File.Exists(file)) File.Replace(tmp, file, null); else File.Move(tmp, file);
    return true;
  }

  // Sélection : le champion du joueur relié, survolé ou verrouillé. Rien sur les autres joueurs.
  public static object Pick(object session, object game) {
    int me = Convert.ToInt32(Val(session, "localPlayerCellId")), champion = 0; bool turns = false, done = false;
    foreach (object q in (IEnumerable)Val(session, "myTeam")) if (Convert.ToInt32(Val(q, "cellId")) == me) {
      champion = Convert.ToInt32(Val(q, "championId") ?? 0);
      if (champion == 0) champion = Convert.ToInt32(Val(q, "championPickIntent") ?? 0);
    }
    foreach (object group in (Val(session, "actions") as IEnumerable) ?? new object[0]) foreach (object a in (IEnumerable)group)
      if ("pick".Equals(Val(a, "type")) && Convert.ToInt32(Val(a, "actorCellId")) == me) {
        turns = true; if (true.Equals(Val(a, "completed"))) done = true;
        else if (Convert.ToInt32(Val(a, "championId") ?? 0) > 0) champion = Convert.ToInt32(Val(a, "championId"));
      }
    // Sans tour de choix (ARAM), le champion reçu est déjà le bon.
    return new Dictionary<string, object> { { "champion", champion }, { "locked", champion > 0 && (done || !turns) }, { "queue", Val(Val(game, "queue"), "id") }, { "custom", true.Equals(Val(game, "isCustomGame")) } };
  }

  static object Account(object o) {
    string id = Val(o, "puuid") as string;
    if (string.IsNullOrEmpty(id)) return null;
    return new Dictionary<string, object> { { "key", Key(id) }, { "name", Val(o, "gameName") }, { "tag", Val(o, "tagLine") }, { "level", Val(o, "summonerLevel") }, { "icon", Val(o, "profileIconId") } };
  }

  // Empreinte courte : suffit pour reconnaître le compte, même après un changement de pseudo.
  internal static string Key(string id) { using (SHA256 h = SHA256.Create()) return BitConverter.ToString(h.ComputeHash(Encoding.UTF8.GetBytes(id)), 0, 8); }

  static object Mastery(object o) {
    List<object> all = new List<object>((o as object[]) ?? new object[0]);
    all.Sort((a, b) => Convert.ToInt64(Val(b, "championPoints")).CompareTo(Convert.ToInt64(Val(a, "championPoints"))));
    List<object> top = new List<object>();
    foreach (object m in all) {
      top.Add(new Dictionary<string, object> { { "champion", Val(m, "championId") }, { "level", Val(m, "championLevel") }, { "points", Val(m, "championPoints") } });
    }
    return top;
  }

  static object Rank(object o, string queue) {
    object q = Val(Val(o, "queueMap"), queue);
    return new Dictionary<string, object> { { "tier", Val(q, "tier") }, { "division", Val(q, "division") }, { "lp", Val(q, "leaguePoints") }, { "w", Val(q, "wins") }, { "l", Val(q, "losses") } };
  }

  static object Games(object o) {
    List<object> list = new List<object>();
    IEnumerable all = Val(Val(o, "games"), "games") as IEnumerable;
    if (all != null) foreach (object g in all) {
      IList people = Val(g, "participants") as IList;
      if (people == null || people.Count != 1) continue;
      object s = Val(people[0], "stats");
      if ("CUSTOM_GAME".Equals(Val(g, "gameType")) || true.Equals(Val(s, "gameEndedInEarlySurrender"))) continue;
      list.Add(new Dictionary<string, object> {
        { "id", Val(g, "gameId") }, { "me", Val(people[0], "participantId") }, { "at", Val(g, "gameCreation") }, { "queue", Val(g, "queueId") }, { "champion", Val(people[0], "championId") },
        { "win", Val(s, "win") }, { "k", Val(s, "kills") }, { "d", Val(s, "deaths") }, { "a", Val(s, "assists") } });
    }
    return list;
  }

  // Parties TFT : seulement la place, le niveau et le plateau final du joueur relié.
  static object Boards(object o, string me) {
    List<object> list = new List<object>();
    foreach (object x in (IEnumerable)Val(o, "games")) {
      object g = Val(x, "json"); IEnumerable people = Val(g, "participants") as IEnumerable;
      if (people == null) continue;
      foreach (object q in people) {
        if (!me.Equals(Val(q, "puuid"))) continue;
        List<object> units = new List<object>();
        foreach (object u in (IEnumerable)Val(q, "units")) units.Add(new object[] { Val(u, "character_id"), Val(u, "tier") });
        list.Add(new Dictionary<string, object> { { "id", Val(g, "gameId") }, { "at", Val(g, "gameCreation") }, { "queue", Val(g, "queueId") }, { "set", Val(g, "tft_set_number") }, { "place", Val(q, "placement") }, { "level", Val(q, "level") }, { "units", units } });
      }
    }
    return list;
  }

  void Write(Dictionary<string, object> data) {
    string text = "window.onLol(" + json.Serialize(data) + ");";
    if (text == last) return;
    try {
      string tmp = output + ".tmp";
      File.WriteAllText(tmp, text, new UTF8Encoding(false));
      if (File.Exists(output)) File.Replace(tmp, output, null); else File.Move(tmp, output);
      last = text;
      if (Changed != null) Changed();
    } catch (IOException) { } catch (UnauthorizedAccessException) { } // la page lit le fichier : on réessaie au prochain passage
  }

  static string[] Login() {
    foreach (string dir in Folders()) {
      try {
        using (FileStream f = new FileStream(Path.Combine(dir, "lockfile"), FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete))
        using (StreamReader s = new StreamReader(f)) { string[] p = s.ReadToEnd().Trim().Split(':'); if (p.Length == 5) return p; }
      } catch (IOException) { } catch (UnauthorizedAccessException) { }
    }
    return null;
  }

  static IEnumerable<string> Folders() {
    foreach (Process p in Process.GetProcessesByName("LeagueClient")) {
      IntPtr h = OpenProcess(0x1000, false, p.Id); p.Dispose();
      if (h == IntPtr.Zero) continue;
      StringBuilder b = new StringBuilder(1024); int n = b.Capacity;
      bool ok = QueryFullProcessImageName(h, 0, b, ref n); CloseHandle(h);
      if (ok) yield return Path.GetDirectoryName(b.ToString());
    }
  }

  [DllImport("kernel32.dll")] static extern IntPtr OpenProcess(int access, bool inherit, int id);
  [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
  [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern bool QueryFullProcessImageName(IntPtr h, int flags, StringBuilder name, ref int size);
}
