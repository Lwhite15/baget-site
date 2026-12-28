// A friend asked "Should I get this?". Vote, say why, then see how close your taste is. No account.
(() => {
  const API = "https://mzefxjyqiqgsblrsbrit.supabase.co/functions/v1/vote";
  const $ = (id) => document.getElementById(id);
  const code = new URLSearchParams(location.search).get("c") || "";
  const show = (id) => {
    for (const s of document.querySelectorAll(".vote section")) s.hidden = s.id !== id;
    scrollTo(0, 0);
    const h = $(id).querySelector("h1,h2"); if (h) { h.tabIndex = -1; h.style.outline = "none"; h.focus({ preventScroll: true }); }
  };
  // One random id per browser, so a second vote changes the first instead of adding one.
  let key = "", voted = null;
  try { key = localStorage.getItem("baget.voter") || ""; voted = localStorage.getItem("baget.vote." + code); } catch {}
  if (!/^[A-Za-z0-9-]{16,64}$/.test(key)) {
    key = [...crypto.getRandomValues(new Uint8Array(16))].map((b) => b.toString(16).padStart(2, "0")).join("");
    try { localStorage.setItem("baget.voter", key); } catch {}
  }
  const money = (p) => p == null || !(p > 0) ? "" : "$" + Number(p).toLocaleString("en-US", { minimumFractionDigits: p % 1 ? 2 : 0, maximumFractionDigits: 2 });
  const post = async (body) => {
    const r = await fetch(API, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ c: code, ...body }) });
    if (r.status === 404) { show("gone"); throw new Error("gone"); }
    if (!r.ok) throw new Error("try again");
    return r.json();
  };
  const photo = (img, src, alt) => { img.referrerPolicy = "no-referrer"; img.alt = alt || ""; if (/^https:\/\//.test(src || "")) img.src = src; else img.hidden = true; img.onerror = () => { img.style.visibility = "hidden"; }; img.onload = () => { img.style.visibility = ""; }; };

  let ask, more = [], at = 0, likes = [];
  async function start() {
    if (!/^[A-Za-z0-9_-]{12}$/.test(code)) return show("gone");
    let r;
    try { r = await fetch(API + "?c=" + encodeURIComponent(code)); } catch { return show("oops"); }
    if (r.status === 404) return show("gone");
    if (!r.ok) return show("oops");
    ask = await r.json();
    for (const n of document.querySelectorAll("[data-name]")) n.textContent = ask.name;
    $("why").placeholder = "Tell " + ask.name + " why (optional)"; $("whylabel").textContent = "Tell " + ask.name + " why";
    $("dot").textContent = (ask.name[0] || "").toUpperCase();
    $("title").textContent = ask.title;
    $("price").textContent = [(ask.about_price && ask.price > 0 ? "≈ " : "") + money(ask.price), ask.store && "at " + ask.store].filter(Boolean).join(" ");
    $("about").textContent = ask.about || ""; $("about").hidden = !ask.about;
    photo($("pic"), ask.image, ask.title); photo($("small"), ask.image, "");
    if (voted) after(); else show("ask");
  }
  async function vote(yes) {
    const b = [$("no"), $("yes")]; b.forEach((x) => { x.disabled = true; }); $("hint").textContent = "Sending…";
    try {
      await post({ k: key, yes });
      voted = yes ? "y" : "n"; try { localStorage.setItem("baget.vote." + code, voted); } catch {}
      after();
    } catch (e) { if (e.message !== "gone") $("hint").textContent = "That didn't go through. Tap again."; }
    b.forEach((x) => { x.disabled = false; });
  }
  async function after() {
    $("said").textContent = voted === "y" ? "You said get it." : "You said pass.";
    show("after");
    const game = ask.compare >= 4;
    $("play").hidden = !game; $("plain").hidden = game; $("getline").hidden = !game;
    if (!game || more.length) return;
    $("count").textContent = ask.compare;
    try { more = await (await fetch(API + "?c=" + encodeURIComponent(code) + "&more=1")).json(); } catch { more = []; }
    if (!Array.isArray(more) || more.length < 4) { more = []; $("play").hidden = true; $("plain").hidden = false; $("getline").hidden = true; return; }
    photo($("fan1"), more[0].image, ""); photo($("fan2"), more[1].image, "");
    $("go").disabled = false;
  }
  function card() {
    const m = more[at];
    $("nth").textContent = (at + 1) + " of " + more.length;
    $("gtitle").textContent = m.title; $("gprice").textContent = money(m.price);
    photo($("gpic"), m.image, m.title);
    if (more[at + 1]) new Image().src = more[at + 1].image;
  }
  async function answer(like) {
    if (at >= more.length) return;
    if (like) likes.push(more[at].id);
    if (++at < more.length) return card();
    $("pct").textContent = "…"; show("result");
    try {
      const m = await post({ likes });
      if (!m.of) return show("gone");
      $("pct").textContent = Math.round(100 * m.agreed / m.of) + "%";
      $("agreed").textContent = "You agreed on " + m.agreed + " of " + m.of + ".";
      $("pct").setAttribute("aria-label", $("pct").textContent + " match");
    } catch (e) { if (e.message !== "gone") { $("pct").textContent = "?"; $("agreed").textContent = "We couldn't work out your match. Refresh to try again."; } }
  }
  $("no").onclick = () => vote(false); $("yes").onclick = () => vote(true);
  $("change").onclick = () => { $("hint").textContent = "Tap to change your vote."; show("ask"); };
  $("form").onsubmit = async (e) => {
    e.preventDefault();
    const why = $("why").value.trim(), name = $("name").value.trim();
    if (!why && !name) return $("why").focus();
    $("send").disabled = true;
    try { await post({ k: key, name, why }); $("form").hidden = true; $("sent").hidden = false; }
    catch (x) { if (x.message !== "gone") { $("send").textContent = "Try again"; $("send").disabled = false; } }
  };
  $("go").onclick = () => { at = 0; likes = []; card(); show("game"); };
  $("gno").onclick = () => answer(false); $("gyes").onclick = () => answer(true);
  $("retry").onclick = () => location.reload();
  const get = /Android/i.test(navigator.userAgent) ? "https://play.google.com/store/apps/details?id=app.baget" : /iPhone|iPad|iPod/i.test(navigator.userAgent) ? "https://apps.apple.com/us/app/id6820232083" : "https://shopbaget.com/";
  for (const a of document.querySelectorAll("[data-get]")) a.href = get;
  start();
})();
