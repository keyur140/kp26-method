// Hello, KP26 World: service worker. Written by build_app.py from sw.template.js; do not edit sw.js by hand.
// Rule (the same as Vidya Open's): a new version is downloaded beside the old one, every file is checked
// against its SHA-256, and the app switches only if all of them match and the person presses the button.
"use strict";

const RELEASE = /*RELEASE*/;
const CACHE = "hello-kp26-" + RELEASE.merkle_root;

async function sha256Hex(buffer) {
  const digest = await crypto.subtle.digest("SHA-256", buffer);
  return Array.from(new Uint8Array(digest), (b) => b.toString(16).padStart(2, "0")).join("");
}

async function download() {
  const cache = await caches.open(CACHE);
  for (const entry of RELEASE.entries) {
    const res = await fetch(entry.url, { cache: "no-store" });
    if (!res.ok) throw new Error("could not download " + entry.url);
    const got = await sha256Hex(await res.clone().arrayBuffer());
    if (got !== entry.revision) throw new Error("fingerprint mismatch: " + entry.url);   // the old version stays
    await cache.put(entry.url, res);
  }
  // The release list and this script cannot list their own fingerprints. They are kept so that the page's
  // "Check every file" button can read them offline; that check compares this script with the release list.
  for (const name of ["version.json", "sw.js"]) {
    const res = await fetch(name, { cache: "no-store" });
    if (!res.ok) throw new Error("could not download " + name);
    await cache.put(name, res);
  }
}

self.addEventListener("install", (event) => { event.waitUntil(download()); });

self.addEventListener("activate", (event) => {
  event.waitUntil((async () => {
    for (const name of await caches.keys()) {
      if (name.startsWith("hello-kp26-") && name !== CACHE) await caches.delete(name);
    }
    await self.clients.claim();
  })());
});

self.addEventListener("message", (event) => { if (event.data === "switch") self.skipWaiting(); });

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET" || new URL(req.url).origin !== self.location.origin) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const hit = await cache.match(req.mode === "navigate" ? "./index.html" : req, { ignoreSearch: true });
    return hit || fetch(req);
  })());
});
