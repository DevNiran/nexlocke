"""Fabrique le site (docs/) : accueil français et anglais, conditions et confidentialité. docs/ipad/ vient de assemble.py, ce script n'y touche pas."""
import os
DL = 'https://github.com/DevNiran/nexlocke/releases/latest'
GH = 'https://github.com/DevNiran/nexlocke'
LOGO = '<svg viewBox="0 0 256 256" aria-hidden="true"><path d="M178.5 40.5 229 69.5V186.5L128 244.5 27 186.5V69.5L128 11.5Z" fill="#11121c" stroke="#f4f2ee" stroke-width="11"/><path d="M56 77 98 131V186H56Z" fill="#f25c6b"/><path d="M200 179 158 125V74H200Z" fill="#5fd6ff"/><path d="M52 56 104 74 204 200 152 182Z" fill="#f4f2ee"/></svg>'
LEGAL = "Nexlocke isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc."
CSS = '''
:root{color-scheme:dark;--bg:#0f0f14;--panel:#17171f;--line:#30303d;--text:#f4f2ee;--soft:#b3b2c0;--red:#f25c6b;--gold:#f0c878;--mint:#7fdcc0;--blue:#5fd6ff;--cond:"Bahnschrift Condensed",Bahnschrift,"Arial Narrow",system-ui,sans-serif}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:radial-gradient(1000px 620px at 88% -6%,#4a1724,transparent 70%),var(--bg);color:var(--text);font:17px/1.6 "Segoe UI",system-ui,sans-serif}
a{color:var(--gold)}a:focus-visible{outline:3px solid var(--gold);outline-offset:3px}
h1,h2,h3,.brand,.go{font-family:var(--cond);font-stretch:condensed;line-height:1.05;text-wrap:balance}
header,main,footer{max-width:1160px;margin:auto;padding:0 24px}
header{display:flex;flex-wrap:wrap;align-items:center;gap:10px 26px;padding-top:20px;padding-bottom:20px}
.brand{display:flex;align-items:center;gap:10px;font-size:27px;font-weight:700;color:var(--text);text-decoration:none;margin-right:auto}.brand svg{width:38px;height:38px}
header a:not(.brand){color:var(--soft);text-decoration:none}header a:not(.brand):hover{color:var(--text)}
.hero{padding:56px 0 30px}.hero h1{font-size:clamp(44px,7.4vw,86px);margin:0;max-width:15ch}.hero p{font-size:20px;max-width:56ch;color:var(--soft);margin:20px 0 28px}
.go{display:inline-block;background:var(--mint);color:#0f1a17;font-size:24px;font-weight:700;text-decoration:none;padding:14px 26px;border-radius:7px}.go:hover{background:#a2ead3}
.note{display:block;margin-top:12px;font-size:15px;color:var(--soft)}
img{display:block;width:100%;height:auto;border:1px solid var(--line);border-radius:10px;box-shadow:0 26px 70px #0009}
section{margin:84px 0}h2{font-size:clamp(32px,4.4vw,48px);margin:0 0 18px}section>p{max-width:66ch;color:var(--soft)}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:40px;margin-bottom:34px}.duo h3{font-size:28px;margin:0 0 8px;color:var(--red)}.tft .duo h3{color:var(--blue)}
ul{padding-left:20px;margin:0}li{margin:7px 0}li::marker{color:var(--gold)}
footer{border-top:1px solid var(--line);margin-top:90px;padding-top:24px;padding-bottom:44px;color:var(--soft);font-size:14px}footer nav{display:flex;flex-wrap:wrap;gap:8px 24px;margin-bottom:14px}
.tft{background:radial-gradient(1000px 620px at 88% -6%,#1d3f86,transparent 70%),#090e22;--line:#2a3868;--soft:#aab4d8;--gold:#ffcf4a}.tft .go{background:var(--blue);color:#04202e}.tft .go:hover{background:#9be6ff}
.doors{display:grid;grid-template-columns:1fr 1fr;gap:28px;margin:34px 0}.door{display:block;color:var(--text);text-decoration:none;border-radius:12px}.door h2{margin:22px 0 8px}.door p{margin:0 0 12px;color:var(--soft)}.door.l h2,.door.l b{color:var(--red)}.door.t h2,.door.t b{color:var(--blue)}.door b{font-family:var(--cond);font-size:22px}.door:hover b{text-decoration:underline}.door:hover img{border-color:var(--soft)}.door.t{background:none}
.doc{max-width:760px}.doc h1{font-size:52px;margin:44px 0 6px}.doc h2{font-size:27px;margin:34px 0 6px}.doc hr{border:0;border-top:1px solid var(--line);margin:60px 0}
@media(max-width:760px){.duo,.doors{grid-template-columns:1fr}section{margin:60px 0}.hero{padding-top:26px}}
'''
CHECKED = ('en.html', 'lol.html', 'lol-en.html', 'tft.html', 'tft-en.html')
def page(file, lang, title, desc, body, other, game=''):
    fr = lang == 'fr'
    home = 'index.html' if fr else 'en.html'
    html = f'''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="icon" href="icone.svg"><link rel="stylesheet" href="style.css"></head>
<body class="{game}"><header><a class="brand" href="{home}">{LOGO}NEXLOCKE</a><a href="lol{'' if fr else '-en'}.html">LoL</a><a href="tft{'' if fr else '-en'}.html">TFT</a><a href="ipad/">{'Version iPad (TFT)' if fr else 'iPad version (TFT)'}</a><a href="{DL}">{'Télécharger' if fr else 'Download'}</a><a href="{GH}">{'Code source' if fr else 'Source code'}</a>{other}</header>
<main>{body}</main>
<footer><nav><a href="conditions.html{'' if fr else '#en'}">{"Conditions d'utilisation" if fr else 'Terms of Service'}</a><a href="confidentialite.html{'' if fr else '#en'}">{'Confidentialité' if fr else 'Privacy Policy'}</a><a href="{GH}/issues">Contact</a></nav><div lang="en">{LEGAL}</div></footer></body></html>
'''
    if file in CHECKED:  # Dossier : Riot vérifie le site à l'adresse page.html/riot.txt.
        os.makedirs('docs/' + file, exist_ok=True)
        file, html = file + '/index.html', html.replace('<head>', '<head><base href="../">', 1)
    open('docs/' + file, 'w', encoding='utf-8', newline='\n').write(html)

FR, EN = '<a href="%s" lang="fr">Français</a>', '<a href="%s" lang="en">English</a>'
GET = f'<a class="go" href="{DL}">Télécharger pour Windows 11</a><span class="note">Windows peut afficher un avertissement à l\'ouverture : l\'app n\'est pas signée.</span>'
GET_EN = f'<a class="go" href="{DL}">Download for Windows 11</a><span class="note">The app is in French. Windows may show a warning when you open it, because it is not signed.</span>'
SIZE = {'lol-trajet': (1424, 890), 'tft-plateau': (818, 862)}
def shot(f, alt):
    w, h = SIZE.get(f, (1480, 925))
    return f'<img src="img/{f}.png" width="{w}" height="{h}" style="max-width:{w}px" loading="lazy" alt="{alt}">'


page('index.html', 'fr', 'Nexlocke, le défi Nuzlocke pour LoL et TFT', 'Une app Windows gratuite pour jouer un Nuzlocke sur League of Legends et Teamfight Tactics.', f'''
<div class="hero"><h1>Ici, une défaite coûte cher.</h1><p>Nexlocke transforme tes parties de League of Legends et de Teamfight Tactics en défi Nuzlocke. Ce que tu perds en route ne revient pas. L'app est gratuite, et chaque jeu a ses règles.</p>{GET}</div>
<div class="doors"><a class="door l" href="lol.html">{shot('equipe', '')}<h2>League of Legends</h2><p>Ton équipe est faite de champions. Tu perds la partie, tu perds le champion.</p><b>Voir le défi LoL</b></a>
<a class="door t" href="tft.html">{shot('tft', '')}<h2>Teamfight Tactics</h2><p>Ton équipe est faite de compos. Tu finis dans le top 4, ou la compo est éliminée.</p><b>Voir le défi TFT</b></a></div>
<section><h2>Tes parties sont lues, jamais jouées</h2><p>Nexlocke lit le client LoL ouvert sur ton PC pour reconnaître tes parties. Elle ne joue pas, ne clique pas et ne change rien. Tes runs restent sur ton PC. Le détail est dans la page <a href="confidentialite.html">Confidentialité</a>.</p></section>''', EN % 'en.html')

page('en.html', 'en', 'Nexlocke, a Nuzlocke challenge for LoL and TFT', 'A free Windows app to play a Nuzlocke challenge in League of Legends and Teamfight Tactics.', f'''
<div class="hero"><h1>Here, losing has a price.</h1><p>Nexlocke turns your League of Legends and Teamfight Tactics games into a Nuzlocke challenge. What you lose on the way does not come back. The app is free, and each game has its own rules.</p>{GET_EN}</div>
<div class="doors"><a class="door l" href="lol-en.html">{shot('equipe', '')}<h2>League of Legends</h2><p>Your team is made of champions. Lose the game, lose the champion.</p><b>See the LoL challenge</b></a>
<a class="door t" href="tft-en.html">{shot('tft', '')}<h2>Teamfight Tactics</h2><p>Your team is made of comps. Finish top 4, or the comp is eliminated.</p><b>See the TFT challenge</b></a></div>
<section><h2>It reads your games, it never plays them</h2><p>Nexlocke reads the League client running on your PC to recognise your games. It only sends read requests: it never plays, clicks or changes anything, and it shows nothing about other players in champion select. It does not use the Riot Games API. Your runs stay on your PC. Details are in the <a href="confidentialite.html#en">Privacy Policy</a>.</p></section>''', FR % 'index.html')

page('lol.html', 'fr', 'Nexlocke pour League of Legends', 'Le défi Nuzlocke sur League of Legends : une défaite, et ton champion est perdu.', f'''
<div class="hero"><h1>Une défaite, et ton champion est perdu.</h1><p>Tu pars avec quelques champions tirés au hasard sur League of Legends. Garde-les en vie le plus longtemps possible. Quand il n'en reste aucun, la run est finie.</p>{GET}</div>
{shot('equipe', "Une équipe de trois champions dans Nexlocke, avec leurs builds")}
<section><h2>Les règles</h2><div class="duo"><div><h3>Perdre un champion</h3><ul><li>Un champion qui perd une partie est perdu pour toute la run.</li><li>Une note S peut le sauver, une seule fois.</li><li>Un champion de l'équipe qui passe 10 parties sans jouer est perdu aussi.</li></ul></div>
<div><h3>En gagner un nouveau</h3><ul><li>En normale et en ARAM : tous les 25 kills, tu gagnes un des ennemis que tu viens de tuer.</li><li>En classée : tous les 100 LP gagnés, tu gagnes un champion au hasard.</li><li>L'équipe a 6 places. Les suivants attendent dans le PC, et tu peux les échanger.</li></ul></div></div>
<div class="duo"><div><h3>À deux</h3><ul><li>En mode Soul Link, ton champion est lié à celui de ton duo. Si l'un tombe, l'autre aussi.</li></ul></div><div><h3>En hardcore</h3><ul><li>La note S ne sauve plus personne.</li><li>8 morts ou plus dans une partie, et le champion est perdu même si tu gagnes.</li></ul></div></div></section>
<section><h2>Un build pour chaque champion</h2><p>Tu tombes sur un champion que tu ne joues jamais ? Sa fiche donne un build par rôle, les runes et les sorts conseillés par Riot, et ses compétences.</p>{shot('lol-build', "La fiche d'Ahri avec ses objets, ses runes et ses compétences")}</section>
<section><h2>Un trajet qui avance avec toi</h2><p>Chaque champion gagné t'emmène une étape plus loin, de la campagne jusqu'aux sommets.</p>{shot('lol-trajet', "Le trajet d'une run, avec les champions gagnés en route")}</section>
<section><h2>Quand tout le monde est tombé</h2><p>La run se termine sur un bilan : ton meilleur champion, tes chiffres et chaque partie. Tu peux en faire une image à envoyer à tes amis.</p>{shot('fin', "Le bilan d'une run terminée avec 11 victoires")}</section>
<section><h2>Avec le client LoL ouvert</h2><p>L'app reconnaît tes parties, ton rang et tes skins. En sélection, elle te prévient si ton champion ne fait pas partie de ta run. Elle ne montre rien sur les autres joueurs et ne touche jamais au jeu. <a href="tft.html">Voir aussi le défi TFT</a>.</p></section>''', EN % 'lol-en.html', 'lol')

page('lol-en.html', 'en', 'Nexlocke for League of Legends', 'A Nuzlocke challenge in League of Legends: lose a game, lose your champion.', f'''
<div class="hero"><h1>Lose a game, lose your champion.</h1><p>You start with a few random champions in League of Legends. Keep them alive as long as you can. When none are left, the run is over.</p>{GET_EN}</div>
{shot('equipe', "A team of three champions in Nexlocke, with their builds")}
<section><h2>The rules</h2><div class="duo"><div><h3>Losing a champion</h3><ul><li>A champion that loses a game is gone for the whole run.</li><li>An S grade can save it, only once.</li><li>A champion on the team that goes 10 games without being played is lost too.</li></ul></div>
<div><h3>Winning a new one</h3><ul><li>In normal games and ARAM: every 25 kills, you win one of the enemies you just killed.</li><li>In ranked: every 100 LP gained, you win a random champion.</li><li>The team has 6 slots. Extra champions wait in the box, and you can swap them in.</li></ul></div></div>
<div class="duo"><div><h3>With a friend</h3><ul><li>In Soul Link mode, your champion is linked to your duo's. If one falls, so does the other.</li></ul></div><div><h3>Hardcore</h3><ul><li>An S grade no longer saves anyone.</li><li>With 8 deaths or more in a game, the champion is lost even if you win.</li></ul></div></div></section>
<section><h2>A build for every champion</h2><p>Got a champion you never play? Its page gives a build for each role, the runes and spells recommended by Riot, and its abilities.</p>{shot('lol-build', "Ahri's page with her items, runes and abilities")}</section>
<section><h2>A journey that moves with you</h2><p>Each champion you win takes you one step further, from the countryside to the summits.</p>{shot('lol-trajet', "The journey of a run, with the champions won on the way")}</section>
<section><h2>When everyone has fallen</h2><p>The run ends with a summary: your best champion, your numbers and every game. You can turn it into a picture to send to friends.</p>{shot('fin', "Summary of a finished run with 11 wins")}</section>
<section><h2>With the League client open</h2><p>The app recognises your games, rank and skins. In champion select, it warns you if your own pick is not part of your run. It shows nothing about other players and never acts on the game. <a href="tft-en.html">See the TFT challenge too</a>.</p></section>''', FR % 'lol.html', 'lol')

page('tft.html', 'fr', 'Nexlocke pour Teamfight Tactics', 'Le défi Nuzlocke sur Teamfight Tactics : top 4, ou ta compo est éliminée.', f'''
<div class="hero"><h1>Top 4, ou ta compo est éliminée.</h1><p>Tu tires des compos au hasard sur Teamfight Tactics et tu dois jouer avec, même les plus faibles. Quand il n'en reste aucune, la run est finie.</p>{GET}</div>
{shot('tft', "Les compos d'une run TFT dans Nexlocke, avec le guide de la compo choisie")}
<section><h2>Les règles</h2><div class="duo"><div><h3>Perdre une compo</h3><ul><li>De la 1re à la 4e place, elle survit.</li><li>En partie normale, une 5e place est pardonnée, une seule fois.</li><li>De la 6e à la 8e place, elle est éliminée.</li><li>Une compo active qui passe 10 parties sans être jouée est éliminée aussi.</li></ul></div>
<div><h3>En gagner une nouvelle</h3><ul><li>La 1re place donne 4 points, la 2e 3, la 3e 2 et la 4e 1.</li><li>Tous les 5 points, tu gagnes une nouvelle compo.</li><li>En classée et en Double Up classé, ce sont les mêmes points, mais rien n'est pardonné : de la 5e à la 8e place, la compo est éliminée.</li><li>En hardcore, il faut finir dans le top 3, et rien n'est pardonné.</li></ul></div></div></section>
<section><h2>Un guide pour chaque compo</h2><p>Avant ta partie, tu peux lire comment la jouer : le rythme, ce qui change à chaque niveau, l'ordre des objets, les augments conseillés et ses transitions. L'onglet Guide regroupe les règles, les techniques, les chances par niveau et le nombre d'exemplaires de chaque champion. Le guide est fixe. Il ne suit pas ta partie et ne te dicte rien en direct.</p>{shot('tft-plateau', "Le plateau conseillé d'une compo et l'ordre de ses objets")}</section>
<section><h2>Toute la méta, classée</h2><p>Les compos sont rangées de S à D. Tu peux chercher un champion ou une synergie, et voir ce qui est déjà dans ta run. Les statistiques viennent d'OP.GG et les placements des guides TFT Academy.</p>{shot('tft-meta', "La liste des compos du set, rangées par niveau")}</section>
<section><h2>Avec TFT ou le client LoL ouvert</h2><p>Que tu lances TFT directement ou depuis LoL, l'app lit ta place et ton plateau final après la partie pour reconnaître la compo jouée. Elle ne montre rien sur les autres joueurs. <a href="lol.html">Voir aussi le défi LoL</a>.</p></section>
<section><h2>Tu joues sur iPad ?</h2><p>La version iPad fonctionne sans PC et sans compte. Après ta partie, tu touches ta compo puis ta place, et la run se met à jour avec les mêmes règles. Ouvre-la dans Safari, touche Partager, puis « Sur l'écran d'accueil ». <a href="ipad/">Ouvrir la version iPad (TFT)</a>.</p></section>''', EN % 'tft-en.html', 'tft')

page('tft-en.html', 'en', 'Nexlocke for Teamfight Tactics', 'A Nuzlocke challenge in Teamfight Tactics: finish top 4 or your comp is eliminated.', f'''
<div class="hero"><h1>Top 4, or your comp is eliminated.</h1><p>You draw random comps in Teamfight Tactics and have to play them, even the weakest. When none are left, the run is over.</p>{GET_EN}</div>
{shot('tft', "The comps of a TFT run in Nexlocke, with the guide of the selected comp")}
<section><h2>The rules</h2><div class="duo"><div><h3>Losing a comp</h3><ul><li>From 1st to 4th place, it survives.</li><li>In normal games, a 5th place is forgiven, only once.</li><li>From 6th to 8th place, it is eliminated.</li><li>An active comp that goes 10 games without being played is eliminated too.</li></ul></div>
<div><h3>Winning a new one</h3><ul><li>1st place gives 4 points, 2nd gives 3, 3rd gives 2 and 4th gives 1.</li><li>Every 5 points, you win a new comp.</li><li>In ranked and ranked Double Up, the points are the same, but nothing is forgiven: from 5th to 8th place, the comp is eliminated.</li><li>In hardcore, you must finish top 3, and nothing is forgiven.</li></ul></div></div></section>
<section><h2>A guide for every comp</h2><p>Before your game, you can read how to play it: the pace, what changes at each level, the item order, the recommended augments and its transitions. The Guide tab gathers the rules, the techniques, the shop odds by level and the number of copies of each champion. The guide is static. It does not follow your game and gives no live advice.</p>{shot('tft-plateau', "The suggested board of a comp and its item order")}</section>
<section><h2>The whole meta, ranked</h2><p>Comps are sorted from S to D. You can search for a champion or a trait, and see what is already in your run. Statistics come from OP.GG and board positions from TFT Academy guides.</p>{shot('tft-meta', "The list of comps of the set, sorted by tier")}</section>
<section><h2>With TFT or the League client open</h2><p>Whether you start TFT directly or from League, the app reads your placement and final board after the game to recognise the comp you played. It shows nothing about other players. <a href="lol-en.html">See the LoL challenge too</a>.</p></section>
<section><h2>Playing on iPad?</h2><p>The iPad version works without a PC or an account. After your game, tap your comp, then your placement, and the run updates with the same rules. The app is in French. Open it in Safari, tap Share, then “Add to Home Screen”. <a href="ipad/">Open the iPad version (TFT)</a>.</p></section>''', FR % 'tft.html', 'tft')

page('conditions.html', 'fr', "Conditions d'utilisation de Nexlocke", "Conditions d'utilisation de Nexlocke", f'''<div class="doc">
<h1>Conditions d'utilisation</h1><p>Version du 15 décembre 2026.</p>
<h2>L'app</h2><p>Nexlocke est un projet de fan gratuit, sans publicité ni achat. En l'utilisant, tu acceptes ces conditions.</p>
<h2>Ton usage</h2><p>Tu restes responsable de ton compte Riot et tu dois respecter les conditions de Riot Games. N'utilise pas Nexlocke pour tricher ou pour nuire à d'autres joueurs.</p>
<h2>Sans garantie</h2><p>L'app est fournie telle quelle. Elle peut contenir des erreurs, perdre des données ou cesser de marcher après une mise à jour du jeu. Dans la limite permise par la loi, son auteur n'est pas responsable des dommages liés à son utilisation.</p>
<h2>Contenus</h2><p>Les noms et images des jeux appartiennent à Riot Games. Les statistiques des compos TFT viennent d'OP.GG. Les placements, les augments conseillés et les tableaux du set viennent de TFT Academy.</p>
<h2>Changements et contact</h2><p>Ces conditions peuvent changer : la date en haut de la page le montre. Pour une question ou une demande de retrait, écris sur <a href="{GH}/issues">la page de contact du projet</a>. Elle est publique, n'y mets rien de privé.</p>
<hr><div lang="en" id="en"><h1>Terms of Service</h1><p>Version of 15 December 2026.</p>
<h2>The app</h2><p>Nexlocke is a free fan project, with no ads and no purchases. By using it, you accept these terms.</p>
<h2>Your use</h2><p>You remain responsible for your Riot account and must follow the Riot Games terms. Do not use Nexlocke to cheat or to harm other players.</p>
<h2>No warranty</h2><p>The app is provided as is. It may contain errors, lose data or stop working after a game update. To the extent allowed by law, its author is not liable for damage related to its use.</p>
<h2>Content</h2><p>Game names and images belong to Riot Games. TFT comp statistics come from OP.GG. Board positions, recommended augments and set tables come from TFT Academy.</p>
<h2>Changes and contact</h2><p>These terms may change: the date at the top shows it. For a question or a removal request, write on <a href="{GH}/issues">the project contact page</a>. It is public, so do not post anything private.</p></div></div>''', '<a href="#en" lang="en">English</a>')

page('confidentialite.html', 'fr', 'Confidentialité de Nexlocke', 'Ce que Nexlocke lit, garde et envoie', f'''<div class="doc">
<h1>Confidentialité</h1><p>Version du 16 décembre 2026.</p>
<p>Nexlocke n'a ni compte, ni serveur, ni publicité, ni mesure d'audience. Son auteur ne reçoit aucune donnée sur toi.</p>
<h2>Ce que l'app lit</h2><p>Dans le client LoL ouvert sur ton PC : ton pseudo, ton niveau et ton icône, ton rang, tes maîtrises, tes parties LoL et TFT récentes, tes skins, l'état du client, le champion que tu choisis en sélection, les runes conseillées et la version du jeu. Pour savoir quels ennemis tu as tués, elle lit le déroulé de tes parties et n'en garde que les champions. Pour se connecter au client, elle utilise le code temporaire que celui-ci crée sur ton PC à chaque lancement. Elle ne le garde pas, ne l'envoie pas et ne lit jamais ton mot de passe Riot.</p><p>Quand TFT est lancé sans le client LoL : le résultat de ta dernière partie et l'identifiant de ton compte, dans les fichiers que TFT écrit sur ton PC. Ce résultat contient tous les joueurs, mais l'app n'en garde que ton pseudo, ton icône, ta place et ton plateau.</p>
<h2>Ce qui est gardé</h2><p>Tes runs, leur historique, un résumé de ton profil et 14 jours de copies de secours, seulement sur ton PC, dans le dossier <code>%LOCALAPPDATA%\\NuzlockeLoL</code>.</p>
<h2>Les connexions à internet</h2><ul><li>Les serveurs de Riot Games (ddragon.leagueoflegends.com), pour les noms et les images du jeu.</li><li>GitHub, pour vérifier et télécharger les mises à jour.</li></ul><p>Comme pour tout site, ces services voient ton adresse IP. Nexlocke ne leur envoie ni ton pseudo ni tes runs. Ce site est hébergé par GitHub et n'ajoute aucun cookie.</p>
<h2>La version iPad (TFT)</h2><p>Elle ne lit ni ton compte ni tes parties : tu entres toi-même ta compo et ta place. Tes runs, leur historique et les données utiles hors ligne restent sur l'iPad, dans le stockage du navigateur ou de l'app installée. Rien n'est synchronisé avec le PC. Un fichier ou une image ne sort de l'iPad que si tu l'exportes ou le partages.</p><p>L'app vient de GitHub, qui héberge ce site. Les images et le numéro du dernier patch viennent des serveurs de Riot Games (ddragon.leagueoflegends.com). Pour tout effacer, supprime l'app de l'écran d'accueil et les données de devniran.github.io dans les réglages de Safari.</p>
<h2>Tout effacer sur PC</h2><p>Désinstaller l'app garde tes runs. Pour tout effacer, supprime ensuite le dossier ci-dessus.</p>
<h2>Contact</h2><p>Écris sur <a href="{GH}/issues">la page de contact du projet</a>. Elle est publique, n'y mets rien de privé.</p>
<hr><div lang="en" id="en"><h1>Privacy Policy</h1><p>Version of 16 December 2026.</p>
<p>Nexlocke has no account, server, ads or analytics. Its author receives no data about you.</p>
<h2>What the app reads</h2><p>From the League client running on your PC: your name, level and icon, rank, champion mastery, recent LoL and TFT games, owned skins, client state, the champion you pick in champion select, recommended runes and the game version. To know which enemies you killed, it reads your game timelines and keeps only the champions. To connect to the client, it uses the temporary code the client creates on your PC at each start. It does not keep or send it, and never reads your Riot password.</p><p>When TFT is started without the League client: the result of your last game and your account identifier, from the files TFT writes on your PC. This result covers every player, but the app keeps only your own name, icon, placement and board.</p>
<h2>What is kept</h2><p>Your runs, their history, a summary of your profile and 14 days of backups, only on your PC, in the folder <code>%LOCALAPPDATA%\\NuzlockeLoL</code>.</p>
<h2>Internet connections</h2><ul><li>Riot Games servers (ddragon.leagueoflegends.com), for game names and images.</li><li>GitHub, to check for and download updates.</li></ul><p>Like any website, these services see your IP address. Nexlocke sends them neither your name nor your runs. This site is hosted by GitHub and adds no cookies.</p>
<h2>The iPad version (TFT)</h2><p>It reads neither your account nor your games: you enter your comp and your placement yourself. Your runs, their history and the data needed offline stay on the iPad, in the storage of the browser or the installed app. Nothing is synced with the PC. A file or a picture only leaves the iPad if you export or share it.</p><p>The app comes from GitHub, which hosts this site. Images and the latest patch number come from Riot Games servers (ddragon.leagueoflegends.com). To erase everything, remove the app from the Home Screen and delete the devniran.github.io data in the Safari settings.</p>
<h2>Deleting everything on PC</h2><p>Uninstalling the app keeps your runs. To erase everything, then delete the folder above.</p>
<h2>Contact</h2><p>Write on <a href="{GH}/issues">the project contact page</a>. It is public, so do not post anything private.</p></div></div>''', '<a href="#en" lang="en">English</a>')
open('docs/style.css', 'w', encoding='utf-8', newline='\n').write(CSS.lstrip())
open('docs/icone.svg', 'w', encoding='utf-8', newline='\n').write(LOGO.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" '))
open('docs/.nojekyll', 'w').close()
for f in ('docs/riot.txt', *(f'docs/{x}/riot.txt' for x in CHECKED)):  # Preuve demandée par Riot que le site est à nous.
    open(f, 'w', newline='').write('ee9d714d-7e94-409d-b78c-95e725c860f0' if '/lol' in f else '3775f144-9dbc-49f2-923e-6b673439b19b')  # Un code par produit : LoL, puis TFT.
