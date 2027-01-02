/* GREAT RADIO — the service worker.
   It keeps the shell of the radio (this page, the panel, the manifest
   and the icons) aboard so she opens with no network at all. The
   station directory, the map lookup and the streams themselves are on
   other hosts and are never touched here — they still need the net. */
var CACHE = "great-radio-shell-v6";
var SHELL = [
  "./index.html",
  "./radio.html",
  "./manifest.webmanifest",
  "./favicon.png",
  "./apple-touch-icon.png"
];

self.addEventListener("install", function(e){
  e.waitUntil(
    caches.open(CACHE).then(function(c){
      return c.addAll(SHELL);
    }).then(function(){
      return self.skipWaiting();
    })
  );
});

self.addEventListener("activate", function(e){
  e.waitUntil(
    caches.keys().then(function(keys){
      return Promise.all(keys.map(function(k){
        return k === CACHE ? null : caches.delete(k);
      }));
    }).then(function(){
      return self.clients.claim();
    })
  );
});

self.addEventListener("fetch", function(e){
  var req = e.request;
  if(req.method !== "GET") return;
  if(req.headers.has("range")) return;
  var url;
  try{ url = new URL(req.url); }catch(err){ return; }
  /* other hosts — the directory, the map, the streams — go straight out */
  if(url.origin !== self.location.origin) return;
  if(url.protocol !== "http:" && url.protocol !== "https:") return;

  if(req.mode === "navigate"){
    /* a page: fresh when the net answers, the kept copy when it does not */
    e.respondWith(
      fetch(req).then(function(res){
        if(res && res.ok){
          var copy = res.clone();
          caches.open(CACHE).then(function(c){ c.put(req, copy); });
        }
        return res;
      }).catch(function(){
        return caches.match(req).then(function(hit){
          return hit || caches.match("./radio.html") ||
                 caches.match("./index.html");
        });
      })
    );
    return;
  }

  /* everything else on her own host: the network first, the kept copy after */
  e.respondWith(
    fetch(req).then(function(res){
      if(res && res.ok && res.type === "basic"){
        var copy = res.clone();
        caches.open(CACHE).then(function(c){ c.put(req, copy); });
      }
      return res;
    }).catch(function(){
      return caches.match(req);
    })
  );
});
