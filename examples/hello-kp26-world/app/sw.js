// Hello, KP26 World: service worker. Written by build_app.py from sw.template.js; do not edit sw.js by hand.
// Rule (the same as Vidya Open's): a new version is downloaded beside the old one, every file is checked
// against its SHA-256, and the app switches only if all of them match and the person presses the button.
"use strict";

const RELEASE = {
  "entries": [
    {
      "revision": "5af46fd4bfbc761c1ed40883c6760b97860908542a98415027b5b96e5f988052",
      "url": "./app.js"
    },
    {
      "revision": "4869cbb2a5f0e51cf7942612a5dccb6c147fa8d90767d5e91abc0f63f4591509",
      "url": "./facts.json"
    },
    {
      "revision": "77363c9f0416c54c40f2f8ca28633178723c665721025ab26470a52f02e9d090",
      "url": "./icon-192.png"
    },
    {
      "revision": "11e66b826ac7ddc096e894aaa4f3a5e37b43a8877ca938ccca9387d0abdf2f56",
      "url": "./icon-512.png"
    },
    {
      "revision": "d09891bb481670eb601a9c14bd24dbc411a580ca17ed4c28d37e08f43117767a",
      "url": "./icon.svg"
    },
    {
      "revision": "393240100cdf06b213432d566c6869159d026812c95182425fcf6f4a9e43b847",
      "url": "./index.html"
    },
    {
      "revision": "cf54199071a80ff18eb1f5d25a8a685eb51ef0aeb706c7bdb4ca14de72a2ff3c",
      "url": "./manifest.webmanifest"
    },
    {
      "revision": "1a809b252f55f42d036fde232ec3c2b95f1c5eab7286aa8b13d75281e2a909db",
      "url": "./style.css"
    }
  ],
  "merkle_root": "2891d2649f8c4464cc058ab744f48c6b51312bc19e366bf7591759dea19e752c",
  "merkle_rule": "kp26-v2"
};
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
