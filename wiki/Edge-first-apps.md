# Edge-first and offline apps (PWAs)

For an app that runs on people's own devices with no network, the question becomes: **is the code and content
on this device exactly what was released, and did nothing change without the user's say?**

The reference design is **Vidya Open**, the lab's free offline learning app ([repository](https://github.com/keyur140/Vidya-Open)):

1. Each release lists every app file with its SHA-256, plus one digest over the sorted `path sha256` lines.
   The digest can be signed (ECDSA P-256) with a private key kept outside the repository.
2. The service worker serves the pinned version from the cache. **Nothing updates by itself**: the user presses Update.
3. A new version is downloaded next to the old one. Every file, the digest and the signature are checked.
4. The app switches only if every check passes. Otherwise, or if the connection drops, the old version stays.
5. Content packs are fetched when first opened and checked against their fingerprint before use.
6. User data stays on the device, encrypted.

The same rule in `kp26kit`:

```bash
python -m kp26kit release version.json 0.2.0 index.html app.js packs/maths.json --root app
python -m kp26kit check-release version.json --root staged/     # SAFE TO SWITCH, or KEEP THE OLD VERSION
python -m kp26kit precache precache.json index.html app.js --root dist   # {url, revision} for Workbox
python -m kp26kit sri dist/app.js                                # sha384-... for <script integrity>
```
