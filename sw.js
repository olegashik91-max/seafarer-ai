/* Seafarer AI: offline public assets only. Version replaced during Pages build. */
const BUILD='__BUILD_VERSION__';
const SCOPE=new URL(self.registration.scope);
const PREFIX='seafarer-ai-public-'+encodeURIComponent(SCOPE.pathname)+'-';
const CACHE=PREFIX+BUILD;
const FILES=__OFFLINE_FILES__;
const allowed=new Set(FILES.map(file=>new URL(file,SCOPE).href));
function offlineRoute(url,mode,method){if(method!=='GET'||url.origin!==SCOPE.origin||!url.pathname.startsWith(SCOPE.pathname))return null;if(mode==='navigate'){if(url.pathname===SCOPE.pathname||url.pathname===SCOPE.pathname+'index.html')return new URL('index.html',SCOPE).href;return null}if(url.search||!allowed.has(url.href))return null;return url.href}
self.addEventListener('install',event=>{event.waitUntil((async()=>{const c=await caches.open(CACHE);try{for(let i=0;i<FILES.length;i+=4){await Promise.all(FILES.slice(i,i+4).map(async f=>{const url=new URL(f,SCOPE).href;const r=await fetch(url,{cache:'reload',credentials:'omit',redirect:'error'});if(!r.ok||r.type==='opaque')throw Error('Offline asset unavailable: '+f);await c.put(url,r)}))}}catch(e){await caches.delete(CACHE);throw e}})())});
self.addEventListener('activate',event=>{event.waitUntil((async()=>{for(const name of await caches.keys())if(name.startsWith(PREFIX)&&name!==CACHE)await caches.delete(name);await self.clients.claim()})())});
self.addEventListener('fetch',event=>{const req=event.request,url=new URL(req.url),key=offlineRoute(url,req.mode,req.method);if(!key)return;event.respondWith((async()=>{const c=await caches.open(CACHE),hit=await c.match(key);return hit||fetch(req)})())});
