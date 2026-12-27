// Home hero. Left of the line: the real product. Right of it: the same product drawn out of the words that found it.
(() => {
  const ITEMS = [
    { name: "Forest", say: "Smells like a forest after rain. Nothing sweet.", img: "scan-forest", title: "Hermann à mes côtés",
      where: "Etat Libre d'Orange · $195 at Ministry of Scent", why: "It's like walking through a damp forest right after a storm.", alt: "Hermann à mes côtés perfume by Etat Libre d'Orange" },
    { name: "Watch", say: "A clean dress watch, not too big, under $500.", img: "scan-watch", title: "Baltic HMS 002 Black",
      where: "Baltic · $400 at Baltic Watches", why: "Understated, elegant, and perfectly sized. The watch you reach for when you want something timeless.", alt: "Baltic HMS 002 watch with a black dial and black leather strap" },
    { name: "Citrus", say: "Citrus, but darker. A little smoky.", img: "scan-citrus", title: "Black Citrus",
      where: "Vilhelm Parfumerie · $205 at La Jetée", why: "Fresh bergamot mixed with smoky tea and vetiver, so it starts bright and finishes dry and earthy.", alt: "Black Citrus perfume by Vilhelm Parfumerie in a gold bottle" },
  ];
  const root = document.getElementById("scan");
  if (!root) return;
  const stage = root.querySelector(".stage"), cv = root.querySelector("canvas"), img = root.querySelector("img"), ctx = cv.getContext("2d");
  const you = root.querySelector(".you span"), got = root.querySelector(".got"), picks = root.querySelector(".picks");
  const base = img.getAttribute("src").replace(/scan-forest\.webp$/, "");
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

  const line = document.createElement("div");
  line.className = "line";
  line.innerHTML = '<button type="button" class="grip" role="slider" aria-label="Drag between your words and the real find" aria-valuemin="0" aria-valuemax="100"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 7l-5 5 5 5M16 7l5 5-5 5"/></svg></button>';
  stage.append(line);
  const grip = line.firstChild;

  let x = 100, now = 0, raf = 0, cells = null;
  function put(v) {
    x = Math.max(0, Math.min(100, v));
    stage.style.setProperty("--x", x + "%");
    grip.setAttribute("aria-valuenow", Math.round(x));
    grip.setAttribute("aria-valuetext", x > 95 ? "The real find" : x < 5 ? "Your words" : Math.round(x) + "% revealed");
  }

  // The photo, read as a grid of darkness; each spot takes the next letter of what they said.
  function read() {
    const cols = stage.clientWidth < 420 ? 52 : 66, rows = Math.round(cols * 0.62);
    const c = document.createElement("canvas"); c.width = cols; c.height = rows;
    const g = c.getContext("2d", { willReadFrequently: true });
    g.fillStyle = "#fff"; g.fillRect(0, 0, cols, rows); g.drawImage(img, 0, 0, cols, rows);
    const d = g.getImageData(0, 0, cols, rows).data, v = [];
    for (let i = 0; i < d.length; i += 4) {
      const lum = (d[i] * .3 + d[i + 1] * .59 + d[i + 2] * .11) / 255, sat = (Math.max(d[i], d[i + 1], d[i + 2]) - Math.min(d[i], d[i + 1], d[i + 2])) / 255;
      v.push(Math.min(1, Math.max(1 - lum, sat * .75)));
    }
    cells = { cols, rows, v };
  }
  function draw() {
    if (!cells) return;
    const w = stage.clientWidth, dpr = Math.min(2, devicePixelRatio || 1), { cols, rows, v } = cells;
    cv.width = cv.height = Math.round(w * dpr); ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, w, w);
    const cw = w / cols, ch = w / rows, text = ITEMS[now].say.toLowerCase().replace(/[^a-z$0-9]+/g, " ").trim().replace(/ /g, "") ;
    ctx.font = `700 ${(ch * .98).toFixed(1)}px ui-monospace, Menlo, Consolas, monospace`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    let n = 0;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const k = v[r * cols + c], on = k > .045;
      ctx.fillStyle = !on ? "rgba(120,150,220,.13)" : k > .62 ? `rgba(238,243,255,${(.7 + k * .3).toFixed(2)})` : `rgba(37,208,232,${Math.min(1, .5 + k).toFixed(2)})`;
      ctx.fillText(text[n++ % text.length], (c + .5) * cw, (r + .5) * ch);
    }
  }
  const ready = () => img.complete && img.naturalWidth ? Promise.resolve() : new Promise((ok) => { img.onload = ok; img.onerror = ok; });

  function sweep(from, to, ms, then) {
    cancelAnimationFrame(raf);
    if (still) { put(to); return then && then(); }
    const t0 = performance.now(), ease = (t) => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
    raf = requestAnimationFrame(function step(t) {
      const p = Math.min(1, (t - t0) / ms); put(from + (to - from) * ease(p));
      if (p < 1) raf = requestAnimationFrame(step); else if (then) then();
    });
  }
  // Words first, then the line crosses to show the real thing and settles in the middle, ready to be dragged.
  const play = () => { put(0); setTimeout(() => sweep(0, 100, 1900, () => setTimeout(() => { if (x === 100) sweep(100, 52, 900); }, 700)), still ? 0 : 450); };

  async function show(i) {
    now = i; const it = ITEMS[i];
    cancelAnimationFrame(raf); put(0);
    you.textContent = `“${it.say}”`;
    got.querySelector("b").textContent = it.title; got.querySelector("span").textContent = it.where; got.querySelector("p").textContent = it.why;
    [...picks.children].forEach((b, k) => b.setAttribute("aria-pressed", k === i));
    if (!img.src.endsWith(it.img + ".webp")) { img.src = base + it.img + ".webp"; img.alt = it.alt; }
    await ready(); if (now !== i) return;
    try { read(); draw(); } catch { put(100); return; }   // can't read the photo: just show it
    play();
  }

  picks.hidden = false;
  ITEMS.forEach((it, i) => { const b = document.createElement("button"); b.type = "button"; b.textContent = it.name; b.onclick = () => show(i); picks.append(b); });

  const at = (e) => { const r = stage.getBoundingClientRect(); return (e.clientX - r.left) / r.width * 100; };
  let held = false;
  stage.addEventListener("pointerdown", (e) => { held = true; stage.setPointerCapture(e.pointerId); const to = at(e); if (Math.abs(to - x) > 8) sweep(x, to, 220); else { cancelAnimationFrame(raf); put(to); } });
  stage.addEventListener("pointermove", (e) => { if (held) { cancelAnimationFrame(raf); put(at(e)); } });
  for (const k of ["pointerup", "pointercancel"]) stage.addEventListener(k, () => { held = false; });
  grip.addEventListener("keydown", (e) => {
    const d = { ArrowLeft: -5, ArrowDown: -5, ArrowRight: 5, ArrowUp: 5, Home: -100, End: 100 }[e.key];
    if (d) { e.preventDefault(); cancelAnimationFrame(raf); put(x + d); }
  });
  let wide = 0;
  new ResizeObserver(() => { if (stage.clientWidth !== wide && cells) { wide = stage.clientWidth; read(); draw(); } }).observe(stage);

  // Starts when it's on screen, so the sweep isn't missed on a phone.
  const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { io.disconnect(); show(0); ITEMS.slice(1).forEach((it) => { new Image().src = base + it.img + ".webp"; }); } }, { threshold: .35 });
  io.observe(stage);
})();
