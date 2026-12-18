# Nexlocke

Le défi Nuzlocke pour League of Legends et Teamfight Tactics, sur Windows 11.

Site : https://devniran.github.io/nexlocke/

- **LoL** : une petite équipe de champions. Une défaite et le champion est perdu. Tu gagnes un nouveau champion tous les 25 kills (ou tous les 100 LP en classée).
- **TFT** : pareil avec des compos. Top 4 et elle survit, sinon elle est éliminée. Le sursis à la 5e place n'existe qu'en partie normale.

## Installer

Télécharge `Nexlocke.exe` dans la [dernière version](https://github.com/DevNiran/nexlocke/releases/latest), ouvre-la et réponds Oui. Windows peut afficher un avertissement, car l'app n'est pas signée. Elle se met ensuite à jour toute seule.

## Sur iPad (TFT seulement)

Ouvre https://devniran.github.io/nexlocke/ipad/ dans Safari, touche Partager, puis « Sur l'écran d'accueil ». Tu entres tes résultats à la main, les runs restent sur l'iPad et l'app marche hors ligne. Le PC et l'iPad ne se synchronisent pas, mais tu peux exporter une run et l'importer de l'autre côté.

## Ce que l'app lit

Nexlocke lit le client LoL ouvert sur ton PC (compte, parties, rang, skins, sélection des champions) sans jamais rien y modifier. Tes runs restent sur ton PC et rien n'est envoyé. Internet sert aux images de Riot et aux mises à jour.

## Fabriquer l'app

Il faut Windows et Python.

```powershell
python build\assemble.py
powershell -ExecutionPolicy Bypass -File build\build.ps1
```

`assemble.py` fabrique la page Windows et la version iPad (`docs/ipad/`) depuis `build/page.html`. `build/site.py` fabrique le reste du site.

## Sources

Noms, images, runes et sorts : Riot Games. Statistiques des compos TFT : OP.GG. Placements, augments conseillés et tableaux du set : TFT Academy. Fenêtre : Microsoft WebView2.

Nexlocke est un projet de fan. Il n'est ni approuvé ni soutenu par Riot Games, et ne reflète pas ses opinions. League of Legends, Teamfight Tactics et Riot Games sont des marques de Riot Games, Inc.
