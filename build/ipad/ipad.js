// ---------- Version iPad : installation, sauvegarde, hors ligne ----------
// Les règles de TFT restent dans page.html, communes avec le PC.
const APART='Le PC et l\'iPad ne se synchronisent pas. Pour passer une run de l\'un à l\'autre, exporte-la d\'un côté et importe-la de l\'autre.';
const standalone=()=>navigator.standalone===true||matchMedia('(display-mode: standalone)').matches;
// Une mise à jour peut retirer des compos, ou tout changer avec un nouveau set. On garde celles de la run pour pouvoir la finir.
const DEFS='nuzlocke-ipad-compos';
function keepComps(){
  if(!S)return;const d={comps:{},ch:{},cs:{},it:{}};
  for(const e of S.team){const x=COMP[e.c[0]];if(!x)continue;d.comps[x.id]=x;const t=JSON.stringify(x);
    for(const q of new Set(t.match(/"[^"]+"/g)))for(const k of ['ch','cs','it']){const v=TFT[k][q.slice(1,-1)];if(v)d[k][q.slice(1,-1)]=v}}
  store.set(DEFS,d)}
function backComps(){const d=store.get(DEFS);if(!d)return;
  for(const [id,x] of Object.entries(d.comps||{}))COMP[id]??=x;
  for(const k of ['ch','cs','it'])for(const [q,v] of Object.entries(d[k]||{}))TFT[k][q]??=v}

// Message de la dernière action, avec Annuler à côté : une erreur de saisie se corrige tout de suite.
function lastMove(){
  const old=S.set&&S.set!==TFT.set?[el('p',{className:'stale',textContent:`Cette run date du set ${S.set}. Tu peux la finir, mais ses compos ne sont plus à jour.`})]:[];
  if(!S.msg)return old;const m=el('p',{className:'say-t',textContent:S.msg});m.setAttribute('role','status');
  return [...old,el('div',{className:'last'},m,...(past.length?[btn('Annuler',undo)]:[]))]}

// Bilan : toucher une partie affiche son détail, sans survol.
function beadBtn(g,t){const b=btn(g.p,()=>{const l=b.closest('ol');let m=l.nextElementSibling;if(!m?.matches('.bead-t')){m=el('p',{className:'bead-t'});m.setAttribute('role','status');l.after(m)}m.textContent=t});
  b.setAttribute('aria-label',t);return el('li',{className:(g.w?'w':'l')+(g.g?' got':'')},b)}

function askLp(p){
  const F=$('editF'),up=p<=4,n=el('input',{type:'number',inputMode:'numeric',min:0,max:150,step:1,value:up?[40,30,20,10][p-1]:10*(p-3),required:true});
  const side=(v,t)=>el('label',{className:'side2 '+v},el('input',{type:'radio',name:'lp',value:v,checked:(v==='plus')===up}),c(t));
  F.replaceChildren(el('h2',{id:'editT',textContent:nth(p)}),el('div',{className:'sides',role:'radiogroup',ariaLabel:'LP gagnés ou perdus'},side('plus','Gagnés'),side('moins','Perdus')),el('label',{},'Nombre de LP',n),el('div',{className:'row'},el('button',{className:'go',textContent:'Valider'}),btn('Fermer',()=>$('edit').close())));
  F.onsubmit=ev=>{ev.preventDefault();const v=Math.abs(+n.value),lp=F.elements.lp.value==='moins'&&v?-v:v;$('edit').close();placed(p,{lp})};$('edit').showModal()}

// Feuille de partage si l'iPad l'accepte, sinon téléchargement.
async function give(file){
  if(navigator.canShare?.({files:[file]}))try{await navigator.share({files:[file]});return 'partage'}catch(e){if(e.name==='AbortError')return ''}
  const u=URL.createObjectURL(file);el('a',{href:u,download:file.name}).click();setTimeout(()=>URL.revokeObjectURL(u),6e4);return 'fichier'}
function shareButtons(blob,r,share,keep,m){
  const file=new File([blob],`nexlocke-tft-run-${r.run}.png`,{type:'image/png'});
  if(!navigator.canShare?.({files:[file]}))share.hidden=true;
  share.onclick=async()=>{if(await give(file))m.textContent='Image partagée.'};
  const old=keep.onclick;keep.onclick=()=>{old();m.textContent='Image enregistrée dans Fichiers, dossier Téléchargements.'}}
// Même format que sur PC. Les parties jouées avant l'export sont déjà dans la run : le PC ne doit pas les recompter.
function saveFile(){
  const d={...S,start:S.start||S.since,since:Date.now(),auto:null};if(ranked()&&S.lp!==null)d.rel=true;
  return new File([JSON.stringify(d)],'nexlocke-tft.json',{type:'application/json'})}
async function exportRun(){const r=await give(saveFile());if(r)tell('Run exportée',r==='fichier'?'Elle est dans Fichiers, dossier Téléchargements.':'Garde bien ce fichier.')}
// Une fenêtre ouverte passe devant les messages : on écrit alors dedans.
function tell(t,x,bad){if(!$('edit').open)return toast(t,x,bad);$('editF').querySelector('.tell')?.remove();$('editF').append(el('p',{className:'tell'+(bad?' bad':''),role:'status'},el('b',{textContent:t+'. '}),x))}
function saveSheet(){
  const F=$('editF');
  F.replaceChildren(el('h2',{id:'editT',textContent:'Sauvegarde'}),el('p',{textContent:'Ta run est enregistrée toute seule sur cet iPad, après chaque partie.'}),el('p',{className:'soft',textContent:APART}),
    el('p',{className:'soft',textContent:'Si tu supprimes l\'app ou les données du site, tes runs partent avec. Exporte ta run de temps en temps.'}),
    el('div',{className:'row'},btn('Exporter ma run',exportRun,'go'),btn('Importer une sauvegarde',()=>$('file').click()),btn('Fermer',()=>$('edit').close())));
  F.onsubmit=ev=>ev.preventDefault();$('edit').showModal()}

const whole=n=>Number.isInteger(n)&&n>=0;
function readRun(t){
  const no=m=>{throw Error(m)};let d;try{d=JSON.parse(t)}catch{no('Ce fichier n\'est pas une sauvegarde de Nexlocke.')}
  if(d?.v!==1||!Array.isArray(d.log)||!Array.isArray(d.team)||!d.team.length||!d.team.every(e=>e&&whole(e.id)&&Array.isArray(e.c)&&e.c.every(x=>typeof x==='string')))no('Ce fichier n\'est pas une sauvegarde de Nexlocke.');
  if((d.game||'lol')!=='tft')no('C\'est une sauvegarde LoL. La version iPad ne gère que TFT.');
  if(!whole(d.seed>>>0)||!whole(d.next)||d.path&&!(Array.isArray(d.path)&&d.path.every(g=>g&&Array.isArray(g.c))))no('Cette sauvegarde est abîmée.');
  if(d.team.some(e=>!COMP[e.c[0]]))no(d.set!==TFT.set?`Cette run vient du set ${d.set}, et l'app est au set ${TFT.set}.`:'Cette run contient des compos que cette version ne connaît pas. Mets Nexlocke à jour des deux côtés, puis réessaie.');
  d.auto=null;return upgrade(d)}
async function takeFile(file){
  let d;try{d=readRun(await file.text())}catch(e){return tell('Import impossible',e.message,true)}
  const born=r=>r.start||r.since,same=S&&S.seed!==undefined&&S.run===d.run&&born(S)===born(d);
  const go=()=>{
    if(S&&!same)store.set(SK()+'-hist',[recap(),...(store.get(SK()+'-hist')||[])].slice(0,50));
    store.set(SK()+'-run',Math.max(store.get(SK()+'-run')||0,S?.run||0,d.run-1));
    S=d;past=[];sel=null;view='team';save();render();scrollTo(0,0);toast('Run importée',`Run #${S.run}, ${many(alive().length,'compo')} en vie.`);warm()};
  if(!S){$('edit').close();return go()}
  const F=$('editF'),say=r=>`Run #${r.run}, ${many(r.team.filter(e=>!e.dead).length,'compo')} en vie, ${many(r.path.length,'partie')}`;
  F.replaceChildren(el('h2',{id:'editT',textContent:'Remplacer ta run ?'}),el('ul',{className:'list swap'},...[['Sur cet iPad',S],['Dans le fichier',d]].map(([t,r])=>el('li',{},el('span',{},c(t),el('span',{className:'soft',textContent:say(r)}))))),
    el('p',{className:'soft',textContent:same?'C\'est la même run : celle du fichier prendra sa place.':'Ta run actuelle s\'arrêtera. Tu garderas son bilan dans Runs, mais tu ne pourras plus la continuer, sauf si tu l\'exportes avant.'}),
    el('div',{className:'row'},el('button',{className:'go',textContent:'Remplacer'}),btn('Exporter ma run d\'abord',exportRun),btn('Garder ma run',()=>$('edit').close())));
  F.onsubmit=ev=>{ev.preventDefault();$('edit').close();go()};if(!$('edit').open)$('edit').showModal()}

// Aide d'installation, seulement dans un navigateur sur iPad ou iPhone.
function installHelp(){
  if(standalone()||store.get('nuzlocke-ipad-aide')||!(navigator.maxTouchPoints>1&&/iPad|iPhone|Macintosh/.test(navigator.userAgent)))return;
  const b=el('section',{id:'install',className:'play'},el('div',{},c('Installe Nexlocke sur ton iPad','big2'),el('p',{textContent:'Touche Partager, puis « Sur l\'écran d\'accueil ». Fais-le avant de lancer une run : Safari et l\'app installée gardent chacun leurs runs.'})),btn('J\'ai compris',()=>{store.set('nuzlocke-ipad-aide',1);b.remove()},'go'));
  $('game').before(b)}

// Garde hors ligne les images des compos de la run.
let warmed='';
function warm(){
  if(!S||!navigator.serviceWorker?.controller||!navigator.onLine)return;
  const u=new Set();for(const e of alive()){const x=COMP[e.c[0]];u.add(RI('champion',TFT.ch[x.u[0][0]][3]));for(const [k,,,it] of x.u){u.add(RI('champion',TFT.ch[k][2]));for(const q of it)u.add(RI('item',TFT.it[q][1]))}for(const r of x.tr)u.add(RI('trait',r[3]))}
  const key=[...u].join();if(key===warmed)return;warmed=key;const l=[...u];
  const next=()=>{const x=l.shift();if(x)fetch(x,{mode:'cors'}).catch(()=>{}).then(next)};next();next();next()}

// Nouvelle version : elle se télécharge en fond et ne prend la place qu'à l'ouverture de l'app, avant toute saisie.
let fresh=true;for(const k of ['pointerdown','keydown'])addEventListener(k,()=>fresh=false,{once:true,capture:true});
async function offline(){
  const w=navigator.serviceWorker;if(!w)return;
  let asked=false;const had=!!w.controller;w.addEventListener('controllerchange',()=>{if(asked&&fresh)location.reload();else warm()});
  try{
    const r=await w.register('sw.js',{scope:'./',updateViaCache:'none'}),told=n=>n?.addEventListener('statechange',()=>{if(n.state==='installed'&&had)toast('Nouvelle version prête','Elle sera là à la prochaine ouverture de l\'app.')});
    if(r.waiting&&w.controller&&fresh){asked=true;r.waiting.postMessage('remplace');return}
    r.addEventListener('updatefound',()=>told(r.installing));
    document.addEventListener('visibilitychange',()=>{if(document.hidden)return;r.update().catch(()=>{});warm()});
    await w.ready;warm()
  }catch{}}

function startIpad(){
  app='tft';home=false;document.body.append($('file'));for(const q of ['.apps','#full','#sync'])document.querySelector(q).remove();$('setup').replaceChildren();$('status').hidden=true;
  champs=Object.fromEntries(Object.entries(DATA.art).map(([id,n])=>[id,{n}]));ver=store.get('nuzlocke-ipad-ver')||TFT.ver;
  $('export').textContent='Sauvegarde';$('export').onclick=saveSheet;
  backComps();loadRun();render();installHelp();reveal();
  navigator.storage?.persist?.().catch(()=>{});
  // Sert seulement à prévenir qu'un patch est sorti depuis les statistiques.
  fetch(DD+'/api/versions.json').then(r=>r.json()).then(([v])=>{if(typeof v!=='string'||v===ver)return;ver=v;store.set('nuzlocke-ipad-ver',v);if(view==='stats'&&!document.querySelector('dialog[open]')&&document.activeElement?.tagName!=='INPUT')render()}).catch(()=>{});
  offline()}
