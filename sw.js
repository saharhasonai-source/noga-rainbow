// Keeps the whole game on the device, so it opens with no internet.
// tools/release.py writes the two lines below. A new version is fetched in the background and shows up the next time the game opens.
const VERSION='5c517e1ce376';
const PAGE='73899805a3abbf69b21f9dd77d30d945205caf39726ecd12e706fcb22c5b428d';
const FILES=['./','manifest.webmanifest','icons/180.png','icons/192.png','icons/512.png','icons/mask.png'];
const hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
addEventListener('install',e=>e.waitUntil((async()=>{
  const got=await Promise.all(FILES.map(async f=>{const r=await fetch(f,{cache:'reload'});if(!r.ok)throw Error(f+' '+r.status);return[f,r]}));
  // just after a release the server may still hand out the old page: then stop, and try again next time
  if(hex(await crypto.subtle.digest('SHA-256',await got[0][1].clone().arrayBuffer()))!==PAGE)throw Error('page does not match this version');
  const c=await caches.open('noga-'+VERSION);await Promise.all(got.map(([f,r])=>c.put(f,r)));await skipWaiting()})()));
// the open page holds everything it needs, so changing the cache under it does not touch a running game
addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith('noga-')&&k!=='noga-'+VERSION)await caches.delete(k);await clients.claim()})()));
addEventListener('fetch',e=>{const u=new URL(e.request.url),root=new URL('./',location).pathname;
  if(e.request.method!=='GET'||u.origin!==location.origin)return;
  const f=u.pathname===root||u.pathname===root+'index.html'?'./':u.pathname.slice(root.length);if(!FILES.includes(f))return;
  e.respondWith(caches.open('noga-'+VERSION).then(c=>c.match(f)).then(r=>r||fetch(e.request)))});
