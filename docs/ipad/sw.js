// Hors ligne pour la version iPad. Ne s'occupe que de /ipad/ et des images de Riot.
const APP='nexlocke-ipad-f00dcd61f847', IMAGES='nexlocke-ipad-images', MAX=500;
const FILES=['./','manifest.webmanifest','icone-180.png','icone-192.png','icone-512.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(APP).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'}))))));
self.addEventListener('activate',e=>e.waitUntil((async()=>{
  for(const k of await caches.keys())if(k.startsWith('nexlocke-ipad-')&&k!==APP&&k!==IMAGES)await caches.delete(k);
  await self.clients.claim()})()));
self.addEventListener('message',e=>{if(e.data==='remplace')self.skipWaiting()});
async function image(u){
  const c=await caches.open(IMAGES),k=u.origin+u.pathname,old=await c.match(k);if(old)return old;
  const r=await fetch(k,{mode:'cors',credentials:'omit'});
  // Plus de place : l'image s'affiche quand même, sans être gardée.
  if(r.ok)try{await c.put(k,r.clone());const l=await c.keys();for(const x of l.slice(0,Math.max(0,l.length-MAX)))await c.delete(x)}catch{}
  return r}
self.addEventListener('fetch',e=>{
  const q=e.request,u=new URL(q.url);if(q.method!=='GET')return;
  if(u.origin==='https://ddragon.leagueoflegends.com'&&u.pathname.includes('/img/'))return e.respondWith(image(u).catch(()=>Response.error()));
  if(!u.href.startsWith(self.registration.scope))return;
  e.respondWith((async()=>{const c=await caches.open(APP);return await c.match(q.mode==='navigate'?'./':q,{ignoreSearch:true})||fetch(q)})())});
