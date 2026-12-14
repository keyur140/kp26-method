// Hello, KP26 World: page logic. No library, no network address other than this app's own folder.
"use strict";

const $ = (id) => document.getElementById(id);

async function sha256Hex(buffer) {
  const digest = await crypto.subtle.digest("SHA-256", buffer);
  return Array.from(new Uint8Array(digest), (b) => b.toString(16).padStart(2, "0")).join("");
}

function showConnection() {
  $("net").textContent = navigator.onLine ? "online" : "offline: served from this device";
}

async function showFacts() {
  try {
    const f = await (await fetch("facts.json")).json();
    const pct = (x) => (x * 100).toFixed(1) + "%";
    $("heads").textContent = f.heads;
    $("flips").textContent = f.n_flips.toLocaleString("en-GB");
    $("share").textContent = pct(f.share);
    $("master").textContent = f.master_seed;
    $("seed").textContent = f.flips_seed;
    $("proof").textContent = "a rigged coin was caught (" + pct(f.rigged_share) + " heads) and a fair one passed (" + pct(f.fair_share) + ")";
    const ok = f.share >= f.low && f.share <= f.high;
    $("verdict").textContent = "The plan expected a share between " + (f.low * 100).toFixed(0) + "% and " + (f.high * 100).toFixed(0) +
      "%. Result: " + (ok ? "as expected." : "NOT as expected, and reported anyway.");
  } catch (e) {
    $("verdict").textContent = "The counted facts could not be read: " + e.message;
  }
}

// The same rule as kp26kit.check_release: every file must have its listed SHA-256, and the digest over the
// sorted "path sha256\n" lines must equal the digest in the list.
async function checkApp() {
  const body = $("check-table").tBodies[0];
  body.replaceChildren();
  $("check-table").hidden = false;
  $("check-summary").textContent = "Checking.";
  let bad = 0;
  try {
    const release = await (await fetch("version.json")).json();
    $("version").textContent = release.version;
    const names = Object.keys(release.files).sort();
    for (const name of names) {
      let got = "", note = "";
      try {
        const res = await fetch(name);
        if (!res.ok) throw new Error("HTTP " + res.status);
        got = await sha256Hex(await res.arrayBuffer());
      } catch (e) { note = "MISSING (" + e.message + ")"; }
      const same = got === release.files[name];
      if (!same) bad += 1;
      const row = body.insertRow();
      row.insertCell().textContent = name;
      row.insertCell().textContent = got.slice(0, 16);
      const cell = row.insertCell();
      cell.textContent = same ? "matches" : (note || "CHANGED");
      cell.className = same ? "ok" : "bad";
    }
    const lines = names.map((n) => n + " " + release.files[n] + "\n").join("");
    const digest = await sha256Hex(new TextEncoder().encode(lines));
    if (digest !== release.digest) bad += 1;
    $("check-summary").textContent = bad === 0
      ? "All " + names.length + " files match the release list, and the list matches its own digest."
      : bad + " problem(s): this copy is not the released app.";
  } catch (e) {
    $("check-summary").textContent = "The check could not run: " + e.message;
  }
}

async function startOffline() {
  if (!("serviceWorker" in navigator)) return;
  try {
    const reg = await navigator.serviceWorker.register("sw.js");
    const offer = (worker) => {
      if (!worker) return;
      const show = () => { if (worker.state === "installed" && navigator.serviceWorker.controller) $("update").hidden = false; };
      worker.addEventListener("statechange", show);
      show();
    };
    offer(reg.waiting);
    reg.addEventListener("updatefound", () => offer(reg.installing));
    $("update").addEventListener("click", () => { if (reg.waiting) reg.waiting.postMessage("switch"); });
    let reloaded = false;
    navigator.serviceWorker.addEventListener("controllerchange", () => { if (!reloaded) { reloaded = true; location.reload(); } });
  } catch (e) {
    $("net").textContent = "offline mode is not available here: " + e.message;
  }
}

window.addEventListener("online", showConnection);
window.addEventListener("offline", showConnection);
$("check").addEventListener("click", checkApp);
showConnection();
showFacts();
fetch("version.json").then((r) => r.json()).then((v) => { $("version").textContent = v.version; }).catch(() => {});
startOffline();
