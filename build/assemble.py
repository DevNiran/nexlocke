"""Assemble la page Windows (nuzlocke-lol.html) et la version iPad (docs/ipad), depuis la même source page.html."""
import hashlib, json, os, re, unicodedata
R = lambda n: open('build/' + n, encoding='utf-8').read().strip()
def write(path, text):
    open(path, 'w', encoding='utf-8', newline='\n').write(text)
def build(**parts):
    p = R('page.html')
    for k, v in parts.items():
        p = p.replace(f'@@{k}@@', v)
    return p + '\n'
safe = lambda t: t.replace('</', '<\\/')
TFT = R('tft.json')

write('nuzlocke-lol.html', build(ICON=R('icon.txt'), IPADCSS='', IPADJS='', IPAD='false', RANGS=R('rangs.json'), TFT=safe(TFT), DATA=safe(R('data.json'))))

# iPad : TFT seul. De LoL, il ne reste que le nom des champions qui donnent les grandes illustrations des compos.
bare = lambda s: re.sub('[^a-z]', '', unicodedata.normalize('NFD', s).lower())
t, ids = json.loads(TFT), {bare(k): k for k in json.loads(R('data.json'))['champs']}
names = sorted({t['ch'][x['u'][0][0]][0] for x in t['comps']})
data = {'ver': '', 'champs': {}, 'items': {}, 'alt': {}, 'info': {}, 'art': {ids[bare(n)]: n for n in names if bare(n) in ids}}
HEAD = '''<link rel="icon" type="image/png" href="icone-192.png">
<link rel="apple-touch-icon" href="icone-180.png">
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#0b1129">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Nexlocke">
<meta name="description" content="Le défi Nuzlocke pour Teamfight Tactics, sur iPad.">'''
page = build(ICON=HEAD, IPADCSS=R('ipad/ipad.css') + '\n', IPADJS=R('ipad/ipad.js') + '\n', IPAD='true', RANGS='{}', TFT=safe(TFT), DATA=safe(json.dumps(data, ensure_ascii=False)))
for a, b in (('<html lang="fr">', '<html lang="fr" class="ipad">'), ('content="width=device-width,initial-scale=1"', 'content="width=device-width,initial-scale=1,viewport-fit=cover"')):
    assert page.count(a) == 1
    page = page.replace(a, b)
icon = lambda n: {'src': f'icone-{n}.png', 'sizes': f'{n}x{n}', 'type': 'image/png', 'purpose': 'any'}
manifest = json.dumps({'id': './', 'name': 'Nexlocke', 'short_name': 'Nexlocke', 'description': 'Le défi Nuzlocke pour Teamfight Tactics.', 'lang': 'fr', 'start_url': './', 'scope': './', 'display': 'standalone', 'background_color': '#0c0d15', 'theme_color': '#0b1129', 'icons': [icon(192), icon(512)]}, ensure_ascii=False, indent=1) + '\n'
os.makedirs('docs/ipad', exist_ok=True)
write('docs/ipad/index.html', page)
write('docs/ipad/manifest.webmanifest', manifest)
# La version change dès qu'un fichier change : c'est ce qui déclenche la mise à jour sur l'iPad.
h = hashlib.sha256((page + manifest + R('ipad/sw.js')).encode())
for n in (180, 192, 512):
    h.update(open(f'docs/ipad/icone-{n}.png', 'rb').read())
write('docs/ipad/sw.js', R('ipad/sw.js').replace('@@VERSION@@', h.hexdigest()[:12]) + '\n')
