const CACHE='ideagenie-v1-5';
const ASSETS=['./','./index.html','./styles.css','./app.js','./data-loader.js','./manifest.webmanifest','./icon.svg','./data/opportunities-01.json','./data/opportunities-02.json','./data/opportunities-03.json','./data/opportunities-04.json','./data/opportunity-details-01.json','./data/opportunity-details-02.json','./data/opportunity-details-03.json','./data/opportunity-details-04.json','./data/signals.json'];
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(ASSETS)).then(()=>self.skipWaiting())));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(key=>key!==CACHE).map(key=>caches.delete(key)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',event=>{
  if(event.request.method!=='GET')return;
  const url=new URL(event.request.url);
  if(url.pathname.includes('/data/opportunities-')||url.pathname.includes('/data/opportunity-details-')||url.pathname.endsWith('/data/signals.json')){
    event.respondWith(fetch(event.request,{cache:'no-store'}).then(response=>{if(response.ok)caches.open(CACHE).then(cache=>cache.put(event.request,response.clone()));return response;}).catch(()=>caches.match(event.request)));
    return;
  }
  event.respondWith(caches.match(event.request).then(cached=>cached||fetch(event.request).then(response=>{if(response.ok){const copy=response.clone();caches.open(CACHE).then(cache=>cache.put(event.request,copy));}return response;})));
});