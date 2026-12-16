"""Fabrique le site (docs/) : accueil français et anglais, conditions et confidentialité."""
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
.duo{display:grid;grid-template-columns:1fr 1fr;gap:40px;margin-bottom:34px}.duo h3{font-size:30px;margin:0 0 8px}.duo .lol h3{color:var(--red)}.duo .tft h3{color:var(--blue)}
ul{padding-left:20px;margin:0}li{margin:7px 0}li::marker{color:var(--gold)}
footer{border-top:1px solid var(--line);margin-top:90px;padding-top:24px;padding-bottom:44px;color:var(--soft);font-size:14px}footer nav{display:flex;flex-wrap:wrap;gap:8px 24px;margin-bottom:14px}
.doc{max-width:760px}.doc h1{font-size:52px;margin:44px 0 6px}.doc h2{font-size:27px;margin:34px 0 6px}.doc hr{border:0;border-top:1px solid var(--line);margin:60px 0}
@media(max-width:760px){.duo{grid-template-columns:1fr}section{margin:60px 0}.hero{padding-top:26px}}
'''
def page(file, lang, title, desc, body, other):
    fr = lang == 'fr'
    home = 'index.html' if fr else 'en.html'
    html = f'''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="icon" href="icone.svg"><link rel="stylesheet" href="style.css"></head>
<body><header><a class="brand" href="{home}">{LOGO}NEXLOCKE</a><a href="{DL}">{'Télécharger' if fr else 'Download'}</a><a href="{GH}">{'Code source' if fr else 'Source code'}</a>{other}</header>
<main>{body}</main>
<footer><nav><a href="conditions.html{'' if fr else '#en'}">{"Conditions d'utilisation" if fr else 'Terms of Service'}</a><a href="confidentialite.html{'' if fr else '#en'}">{'Confidentialité' if fr else 'Privacy Policy'}</a><a href="{GH}/issues">Contact</a></nav><div lang="en">{LEGAL}</div></footer></body></html>
'''
    if file == 'en.html':  # Dossier : Riot vérifie le site à l'adresse en.html/riot.txt.
        os.makedirs('docs/en.html', exist_ok=True)
        file, html = 'en.html/index.html', html.replace('<head>', '<head><base href="../">', 1)
    open('docs/' + file, 'w', encoding='utf-8', newline='\n').write(html)

page('index.html', 'fr', 'Nexlocke, le défi Nuzlocke pour LoL et TFT', 'Une app Windows gratuite pour jouer un Nuzlocke sur League of Legends et Teamfight Tactics.', f'''
<div class="hero"><h1>Une défaite, et ton champion est perdu.</h1><p>Nexlocke transforme tes parties de League of Legends et de Teamfight Tactics en défi Nuzlocke. L'app suit ton équipe, tes pertes et ton trajet. C'est gratuit.</p><a class="go" href="{DL}">Télécharger pour Windows 11</a><span class="note">Windows peut afficher un avertissement à l'ouverture : l'app n'est pas signée.</span></div>
<img src="img/equipe.png" width="1480" height="925" alt="L'équipe d'une run LoL dans Nexlocke, avec trois champions et leurs builds">
<section><h2>Les règles</h2><div class="duo"><div class="lol"><h3>League of Legends</h3><ul><li>Tu commences avec une petite équipe tirée au hasard.</li><li>Un champion qui perd une partie est perdu pour toute la run. Une note S peut le sauver une seule fois, sauf en mode hardcore.</li><li>Tous les 25 kills, tu gagnes un champion parmi les ennemis que tu as tués. En classée, c'est tous les 100 LP.</li><li>Un champion laissé 10 parties sur le banc est perdu aussi.</li></ul></div>
<div class="tft"><h3>Teamfight Tactics</h3><ul><li>Ton équipe est faite de compos.</li><li>Top 4, et la compo survit. Une 5e place est pardonnée une seule fois, sauf en mode hardcore.</li><li>De la 6e à la 8e place, elle est éliminée.</li><li>Chaque compo a un guide à lire avant ta partie.</li></ul></div></div>
<img src="img/tft.png" width="1480" height="925" loading="lazy" alt="Les compos d'une run TFT dans Nexlocke, avec le guide de la compo choisie"></section>
<section><h2>Quand tout le monde est tombé</h2><p>La run se termine sur un bilan : ton meilleur champion, tes chiffres et chaque partie. Tu peux en faire une image à envoyer à tes amis.</p><img src="img/fin.png" width="1480" height="925" loading="lazy" alt="Le bilan d'une run terminée avec 11 victoires"></section>
<section><h2>Ce que l'app fait avec LoL</h2><p>Nexlocke lit le client LoL ouvert sur ton PC pour reconnaître tes parties, ton rang, tes skins et le champion que tu choisis. Elle ne fait que lire : elle ne joue pas, ne clique pas et ne change rien. Tes runs restent sur ton PC. Le détail est dans la page <a href="confidentialite.html">Confidentialité</a>.</p></section>''', '<a href="en.html" lang="en">English</a>')

page('en.html', 'en', 'Nexlocke, a Nuzlocke challenge for LoL and TFT', 'A free Windows app to play a Nuzlocke challenge in League of Legends and Teamfight Tactics.', f'''
<div class="hero"><h1>Lose a game, lose your champion.</h1><p>Nexlocke turns your League of Legends and Teamfight Tactics games into a Nuzlocke challenge. It keeps track of your team, your losses and your journey. It is free.</p><a class="go" href="{DL}">Download for Windows 11</a><span class="note">The app is in French. Windows may show a warning when you open it, because it is not signed.</span></div>
<img src="img/equipe.png" width="1480" height="925" alt="A LoL run in Nexlocke, with three champions and their builds">
<section><h2>The rules</h2><div class="duo"><div class="lol"><h3>League of Legends</h3><ul><li>You start with a small random team.</li><li>A champion that loses a game is gone for the whole run. An S grade can save it once, except in hardcore mode.</li><li>Every 25 kills, you win a champion among the enemies you killed. In ranked, it is every 100 LP.</li><li>A champion left unplayed for 10 games is lost too.</li></ul></div>
<div class="tft"><h3>Teamfight Tactics</h3><ul><li>Your team is made of comps.</li><li>Finish top 4 and the comp survives. A 5th place is forgiven once, except in hardcore mode.</li><li>From 6th to 8th place, it is eliminated.</li><li>Each comp has a static guide to read before your game.</li></ul></div></div>
<img src="img/tft.png" width="1480" height="925" loading="lazy" alt="A TFT run in Nexlocke, with the guide of the selected comp"></section>
<section><h2>When everyone has fallen</h2><p>The run ends with a summary: your best champion, your numbers and every game. You can turn it into a picture to send to friends.</p><img src="img/fin.png" width="1480" height="925" loading="lazy" alt="Summary of a finished run with 11 wins"></section>
<section><h2>How it works with League</h2><p>Nexlocke reads the League client running on your PC to recognise your games, rank, skins and the champion you pick. It only sends read requests: it never plays, clicks or changes anything, and it shows nothing about other players in champion select. It does not use the Riot Games API. Your runs stay on your PC. Details are in the <a href="confidentialite.html#en">Privacy Policy</a>.</p></section>''', '<a href="index.html" lang="fr">Français</a>')

page('conditions.html', 'fr', "Conditions d'utilisation de Nexlocke", "Conditions d'utilisation de Nexlocke", f'''<div class="doc">
<h1>Conditions d'utilisation</h1><p>Version du 15 décembre 2026.</p>
<h2>L'app</h2><p>Nexlocke est un projet de fan gratuit, sans publicité ni achat. En l'utilisant, tu acceptes ces conditions.</p>
<h2>Ton usage</h2><p>Tu restes responsable de ton compte Riot et tu dois respecter les conditions de Riot Games. N'utilise pas Nexlocke pour tricher ou pour nuire à d'autres joueurs.</p>
<h2>Sans garantie</h2><p>L'app est fournie telle quelle. Elle peut contenir des erreurs, perdre des données ou cesser de marcher après une mise à jour du jeu. Dans la limite permise par la loi, son auteur n'est pas responsable des dommages liés à son utilisation.</p>
<h2>Contenus</h2><p>Les noms et images des jeux appartiennent à Riot Games. Les statistiques des compos TFT viennent d'OP.GG et des placements viennent des guides TFT Academy.</p>
<h2>Changements et contact</h2><p>Ces conditions peuvent changer : la date en haut de la page le montre. Pour une question ou une demande de retrait, écris sur <a href="{GH}/issues">la page de contact du projet</a>. Elle est publique, n'y mets rien de privé.</p>
<hr><div lang="en" id="en"><h1>Terms of Service</h1><p>Version of 15 December 2026.</p>
<h2>The app</h2><p>Nexlocke is a free fan project, with no ads and no purchases. By using it, you accept these terms.</p>
<h2>Your use</h2><p>You remain responsible for your Riot account and must follow the Riot Games terms. Do not use Nexlocke to cheat or to harm other players.</p>
<h2>No warranty</h2><p>The app is provided as is. It may contain errors, lose data or stop working after a game update. To the extent allowed by law, its author is not liable for damage related to its use.</p>
<h2>Content</h2><p>Game names and images belong to Riot Games. TFT comp statistics come from OP.GG and board positions come from TFT Academy guides.</p>
<h2>Changes and contact</h2><p>These terms may change: the date at the top shows it. For a question or a removal request, write on <a href="{GH}/issues">the project contact page</a>. It is public, so do not post anything private.</p></div></div>''', '<a href="#en" lang="en">English</a>')

page('confidentialite.html', 'fr', 'Confidentialité de Nexlocke', 'Ce que Nexlocke lit, garde et envoie', f'''<div class="doc">
<h1>Confidentialité</h1><p>Version du 15 décembre 2026.</p>
<p>Nexlocke n'a ni compte, ni serveur, ni publicité, ni mesure d'audience. Son auteur ne reçoit aucune donnée sur toi.</p>
<h2>Ce que l'app lit</h2><p>Dans le client LoL ouvert sur ton PC : ton pseudo, ton niveau et ton icône, ton rang, tes maîtrises, tes parties LoL et TFT récentes, tes skins, l'état du client, le champion que tu choisis en sélection, les runes conseillées et la version du jeu. Pour savoir quels ennemis tu as tués, elle lit le déroulé de tes parties et n'en garde que les champions. Pour se connecter au client, elle utilise le code temporaire que celui-ci crée sur ton PC à chaque lancement. Elle ne le garde pas, ne l'envoie pas et ne lit jamais ton mot de passe Riot.</p>
<h2>Ce qui est gardé</h2><p>Tes runs, leur historique, un résumé de ton profil et 14 jours de copies de secours, seulement sur ton PC, dans le dossier <code>%LOCALAPPDATA%\\NuzlockeLoL</code>.</p>
<h2>Les connexions à internet</h2><ul><li>Les serveurs de Riot Games (ddragon.leagueoflegends.com), pour les noms et les images du jeu.</li><li>GitHub, pour vérifier et télécharger les mises à jour.</li></ul><p>Comme pour tout site, ces services voient ton adresse IP. Nexlocke ne leur envoie ni ton pseudo ni tes runs. Ce site est hébergé par GitHub et n'ajoute aucun cookie.</p>
<h2>Tout effacer</h2><p>Désinstaller l'app garde tes runs. Pour tout effacer, supprime ensuite le dossier ci-dessus.</p>
<h2>Contact</h2><p>Écris sur <a href="{GH}/issues">la page de contact du projet</a>. Elle est publique, n'y mets rien de privé.</p>
<hr><div lang="en" id="en"><h1>Privacy Policy</h1><p>Version of 15 December 2026.</p>
<p>Nexlocke has no account, server, ads or analytics. Its author receives no data about you.</p>
<h2>What the app reads</h2><p>From the League client running on your PC: your name, level and icon, rank, champion mastery, recent LoL and TFT games, owned skins, client state, the champion you pick in champion select, recommended runes and the game version. To know which enemies you killed, it reads your game timelines and keeps only the champions. To connect to the client, it uses the temporary code the client creates on your PC at each start. It does not keep or send it, and never reads your Riot password.</p>
<h2>What is kept</h2><p>Your runs, their history, a summary of your profile and 14 days of backups, only on your PC, in the folder <code>%LOCALAPPDATA%\\NuzlockeLoL</code>.</p>
<h2>Internet connections</h2><ul><li>Riot Games servers (ddragon.leagueoflegends.com), for game names and images.</li><li>GitHub, to check for and download updates.</li></ul><p>Like any website, these services see your IP address. Nexlocke sends them neither your name nor your runs. This site is hosted by GitHub and adds no cookies.</p>
<h2>Deleting everything</h2><p>Uninstalling the app keeps your runs. To erase everything, then delete the folder above.</p>
<h2>Contact</h2><p>Write on <a href="{GH}/issues">the project contact page</a>. It is public, so do not post anything private.</p></div></div>''', '<a href="#en" lang="en">English</a>')
open('docs/style.css', 'w', encoding='utf-8', newline='\n').write(CSS.lstrip())
open('docs/icone.svg', 'w', encoding='utf-8', newline='\n').write(LOGO.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" '))
open('docs/.nojekyll', 'w').close()
for f in ('docs/riot.txt', 'docs/en.html/riot.txt'):  # Preuve demandée par Riot que le site est à nous.
    open(f, 'w', newline='').write('523146d1-3a63-404b-a9a0-965c1ceed68d')
