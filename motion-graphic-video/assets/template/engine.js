// Motion-graphic engine. Deterministic: window.render(t) draws the exact frame for time t,
// so a renderer can screenshot any frame in any order. No CSS transitions/animations here.
(function () {
  const C = window.CONFIG, V = C.video, T = C.theme, W = V.w, H = V.h;
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const seg = (t, a, b) => clamp((t - a) / (b - a));
  const eOut3 = x => 1 - Math.pow(1 - x, 3), eOut5 = x => 1 - Math.pow(1 - x, 5);
  const eIO = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  const eBack = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
  const lerp = (a, b, x) => a + (b - a) * x;
  window.M = { clamp, seg, eOut3, eOut5, eIO, eBack, lerp };

  // ---------- theme -> CSS variables, fonts, canvas size ----------
  const rootEl = document.documentElement;
  const vars = { accent: T.accent, text: T.text, muted: T.muted, panel: T.panel, serif: T.serif, sans: T.sans, 'btn-text': T.btnText, 'serif-style': T.serifStyle || 'italic' };
  Object.entries(vars).forEach(([k, v]) => v && rootEl.style.setProperty('--' + k, v));
  (T.fonts || []).forEach(f => { const s = document.createElement('style');
    s.textContent = `@font-face{font-family:'${f.family}';src:url('${f.src}');font-style:${f.style || 'normal'};font-weight:${f.weight || '400'};}`; document.head.appendChild(s); });
  const root = document.getElementById('root'); root.style.width = W + 'px'; root.style.height = H + 'px';
  document.body.style.width = W + 'px'; document.body.style.height = H + 'px';
  const cv = document.getElementById('bg'); cv.width = W; cv.height = H; const cx = cv.getContext('2d');

  // ---------- helpers ----------
  const mk = (parent, cls, html, style) => { const d = document.createElement('div'); if (cls) d.className = cls;
    if (html != null) d.innerHTML = html; if (style) Object.assign(d.style, style); parent.appendChild(d); return d; };
  const put = (el, { x = 0, y = 0, s = 1, o = 1, b = 0, r = 0 } = {}) => {
    el.style.transform = `translate(-50%,-50%) translate(${x}px,${y}px) rotate(${r}deg) scale(${s})`;
    el.style.opacity = o; el.style.filter = b > .05 ? `blur(${b}px)` : 'none'; };
  const wordIn = (el, lt, t0, dur = .7, rise = 50, blur = 14) => { const p = eOut5(seg(lt, t0, t0 + dur));
    el.style.transform = `translateY(${(1 - p) * rise}px)`; el.style.opacity = p; el.style.filter = blur && p < 1 ? `blur(${(1 - p) * blur}px)` : 'none'; };
  const sceneFx = (el, o, s = 1, b = 0, y = 0) => { el.style.opacity = o; el.style.transform = `translateY(${y}px) scale(${s})`;
    el.style.filter = b > .05 ? `blur(${b}px)` : 'none'; el.style.display = o <= .001 ? 'none' : 'block'; };
  const words = (parent, ws, masked) => ws.map(w => { const inner = `<span class="w${w.accent ? ' accent' : ''}">${w.t}</span>`;
    const holder = document.createElement(masked ? 'span' : 'span'); if (masked) holder.className = 'mask'; holder.innerHTML = inner;
    if (!masked) holder.className = ''; parent.appendChild(holder); return holder.firstChild; });
  const ICON = {
    shield: '<path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
    chat: '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 10h8"/>',
    mic: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0014 0M12 18v3"/>',
    heart: '<path d="M12 20s-7-4.4-7-10a4 4 0 017-2.5A4 4 0 0119 10c0 5.6-7 10-7 10z"/>',
    spark: '<path d="M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>',
    clock: '<circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/>',
    bolt: '<path d="M13 3L5 14h6l-1 7 8-11h-6z"/>',
    lock: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 018 0v3"/>' };
  const svg = (k, size = 38, extra = '') => `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" ${extra}>${ICON[k] || ICON.spark}</svg>`;
  const CURSOR = '<svg width="46" height="60" viewBox="0 0 23 30"><path d="M2 2 L2 24 L8 18.5 L12.5 28 L16.5 26 L12 17 L20 17 Z" fill="#fff" stroke="#111" stroke-width="1.6" stroke-linejoin="round"/></svg>';

  // ---------- background: gradient + drifting glows + particles + vignette + grain ----------
  const noise = document.createElement('canvas'); noise.width = noise.height = 256;
  (() => { const n = noise.getContext('2d'), d = n.createImageData(256, 256); let s = 7;
    for (let i = 0; i < d.data.length; i += 4) { s = (s * 16807) % 2147483647; d.data[i] = d.data[i + 1] = d.data[i + 2] = s % 255; d.data[i + 3] = 255; } n.putImageData(d, 0, 0); })();
  const noisePat = cx.createPattern(noise, 'repeat');
  let seed = 11; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const PC = (T.particles && T.particles.colors) || ['255,255,255'];
  const P = [...Array((T.particles && T.particles.n) || 0)].map(() => ({ x: rnd() * W, y: rnd() * H, r: 2 + rnd() * 5, v: 14 + rnd() * 34, ph: rnd() * 6.28,
    c: PC[Math.floor(rnd() * PC.length)], a: .15 + rnd() * .35 }));
  function drawBg(t) {
    const g = cx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, T.bgTop); g.addColorStop(1, T.bgBottom); cx.fillStyle = g; cx.fillRect(0, 0, W, H);
    (T.blobs || []).forEach((b, i) => { const x = b.x * W + Math.sin(t * (.35 - i * .06) + i) * 180, y = b.y * H + Math.cos(t * (.3 - i * .03) + i * 2) * 120;
      const r = cx.createRadialGradient(x, y, 0, x, y, b.r); r.addColorStop(0, `rgba(${b.c},${b.a})`); r.addColorStop(1, `rgba(${b.c},0)`); cx.fillStyle = r; cx.fillRect(0, 0, W, H); });
    P.forEach(p => { const y = ((p.y - t * p.v) % H + H) % H, x = p.x + Math.sin(t * .7 + p.ph) * 24, a = p.a * (.6 + .4 * Math.sin(t * 1.5 + p.ph));
      const r = cx.createRadialGradient(x, y, 0, x, y, p.r * 3); r.addColorStop(0, `rgba(${p.c},${a})`); r.addColorStop(1, `rgba(${p.c},0)`); cx.fillStyle = r; cx.beginPath(); cx.arc(x, y, p.r * 3, 0, 6.283); cx.fill(); });
    if (T.vignette) { const v = cx.createRadialGradient(W / 2, H / 2, H * .45, W / 2, H / 2, H); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(0,0,0,${T.vignette})`); cx.fillStyle = v; cx.fillRect(0, 0, W, H); }
    if (T.grain) { cx.globalAlpha = T.grain; cx.fillStyle = noisePat; cx.fillRect(0, 0, W, H); cx.globalAlpha = 1; }   // grain also prevents banding in H.264
  }

  const scenes = [];

  // ---------- INTRO ----------
  function buildIntro(c) {
    const el = mk(root, 'scene'); const rings = mk(el, null);
    const ringEls = [0, 1, 2].map(() => mk(rings, 'ring', null, { left: '50%', top: H * .37 + 'px' }));
    const logo = c.logo && Object.assign(document.createElement('img'), { src: c.logo, className: 'c logo' });
    if (logo) { Object.assign(logo.style, { top: H * .37 + 'px', width: c.logoSize + 'px', height: c.logoSize + 'px', borderRadius: (c.logoRadius ?? c.logoSize / 4) + 'px' }); el.appendChild(logo); }
    const title = mk(el, 'c serif row', null, { top: H * .567 + 'px', fontSize: (c.titleSize || 104) + 'px' }); const tw = words(title, c.title, false);
    const sub = c.sub && mk(el, 'c sans', c.sub, { top: H * .672 + 'px', fontSize: '30px', color: 'var(--muted)' });
    const btn = c.button && mk(el, 'c sans btn', c.button, { top: H * .793 + 'px' });
    const cur = c.button && mk(root, null, CURSOR, { position: 'absolute', left: 0, top: 0, opacity: 0 });
    const rip = c.button && mk(root, 'ring', null, { left: '50%', top: H * .793 + 'px', width: '100px', height: '100px', opacity: 0 });
    return (t, lt, dur) => {
      const ex = eIO(seg(lt, dur - .8, dur)); sceneFx(el, 1 - ex, 1 + .12 * ex, 14 * ex);
      const lp = seg(lt, .25, 1.15);
      if (logo) put(logo, { y: lt > 1.2 ? Math.sin(lt * 1.7) * 7 : 0, s: lerp(.2, 1, eBack(lp)), o: clamp(lp * 3), b: (1 - clamp(lp * 2)) * 10 });
      ringEls.forEach((r, i) => { const p = seg(lt, 1 + i * .5, 2.6 + i * .5); r.style.width = r.style.height = (c.logoSize + 620 * eOut3(p)) + 'px'; r.style.opacity = p > 0 && p < 1 ? (1 - p) * .55 : 0; });
      tw.forEach((w, i) => wordIn(w, lt, 1.15 + i * .17, .75, 54, 14));
      if (sub) { const sp = eOut5(seg(lt, 2.0, 2.8)); put(sub, { y: (1 - sp) * 26, o: sp }); }
      if (btn) {
        const bp = seg(lt, 2.6, 3.25), d = seg(lt, 3.72, 3.8) - seg(lt, 3.8, 3.95);
        put(btn, { s: lerp(.6, 1, eBack(bp)) * (1 - .07 * d), o: clamp(bp * 3), y: (1 - clamp(bp * 3)) * 30 });
        const cp = eIO(seg(lt, 3.05, 3.7)); cur.style.left = lerp(W * .72, W / 2 + 50, cp) + 'px'; cur.style.top = lerp(H * .95, H * .793 + 12, cp) + 'px';
        cur.style.opacity = seg(lt, 3, 3.25) * (1 - seg(lt, 4, 4.35)); cur.style.transform = `scale(${1 - .12 * d})`;
        const rp = seg(lt, 3.8, 4.7); rip.style.width = rip.style.height = (100 + 2600 * eOut3(rp)) + 'px'; rip.style.opacity = rp > 0 && rp < 1 ? (1 - rp) * .7 : 0;
      }
    };
  }

  // ---------- KINETIC TEXT ----------
  function buildKinetic(c) {
    const el = mk(root, 'scene'); const L = c.lines || [];
    const glow = c.orb && mk(el, 'c', null, { top: H * .333 + 'px', width: '520px', height: '520px', borderRadius: '50%', background: 'radial-gradient(circle,rgba(255,150,150,.35),rgba(255,150,150,0) 68%)' });
    const orb = c.orb && Object.assign(document.createElement('img'), { src: c.orb, className: 'c' });
    if (orb) { Object.assign(orb.style, { top: H * .333 + 'px', width: (c.orbSize || 200) + 'px', height: (c.orbSize || 200) + 'px', borderRadius: '50%' }); el.appendChild(orb); }
    const rows = L.map((ws, i) => { const r = mk(el, 'c serif row', null, { top: (H * (L.length > 1 ? .40 + i * .157 : .5)) + 'px', fontSize: (c.lineSize || 124) + 'px' }); return { r, ws: words(r, ws, true) }; });
    const hero = c.hero && mk(el, 'c serif row', null, { top: H * .593 + 'px', fontSize: (c.heroSize || 150) + 'px' }); const hw = hero ? words(hero, c.hero, true) : [];
    const ul = c.hero && mk(el, 'c', `<svg width="560" height="30" viewBox="0 0 560 30"><path d="M6 18 C 120 4, 240 28, 340 14 S 500 8, 554 16" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round"/></svg>`, { top: H * .688 + 'px', color: 'var(--accent)' });
    const ulp = ul && ul.querySelector('path'); let ULEN = 0; if (ulp) { ULEN = ulp.getTotalLength(); ulp.style.strokeDasharray = ULEN; }
    return (t, lt, dur) => {
      const n = L.length, tL = .15, step = .75, tExit = tL + n * step + .05, tOrb = tExit + .05, tHero = tExit + .5;
      const ex = eIO(seg(lt, dur - .65, dur)); sceneFx(el, seg(lt, 0, .1) * (1 - ex), 1 + .12 * ex, 16 * ex);
      rows.forEach((row, i) => { row.ws.forEach((w, j) => { const p = eOut5(seg(lt, tL + i * step + j * .12, tL + i * step + j * .12 + .75)); w.style.transform = `translateY(${(1 - p) * 118}%)`; });
        const lx = c.hero || c.orb ? eIO(seg(lt, tExit, tExit + .55)) : 0; row.r.style.transform = `translate(-50%,-50%) translateY(${-90 * lx}px)`; row.r.style.opacity = 1 - lx; row.r.style.filter = lx > .02 ? `blur(${10 * lx}px)` : 'none'; });
      if (orb) { const op = seg(lt, tOrb, tOrb + .8), fl = Math.sin(lt * 1.8) * 8; put(orb, { y: fl, s: lerp(.3, 1, eBack(op)), o: clamp(op * 3) });
        put(glow, { y: fl, s: lerp(.5, 1.1, eOut3(op)) + Math.sin(lt * 2) * .03, o: clamp(op * 2) }); }
      hw.forEach((w, j) => { const p = eOut5(seg(lt, tHero + j * .14, tHero + j * .14 + .75)); w.style.transform = `translateY(${(1 - p) * 118}%)`; });
      if (ulp) { ulp.style.strokeDashoffset = ULEN * (1 - eIO(seg(lt, tHero + .4, tHero + 1.0))); ul.style.opacity = seg(lt, tHero + .4, tHero + .45); }
    };
  }

  // ---------- DEVICE (3D screenshot + camera + callouts + taps) ----------
  function buildDevice(c, img) {
    const DW = c.width, DH = DW * img.naturalHeight / img.naturalWidth;
    const el = mk(root, 'scene'); const wrap = mk(el, null); wrap.id = 'stageWrap'; const stage = mk(wrap, null); stage.id = 'stage';
    mk(stage, null, null, { position: 'absolute', left: DW / 2 + 'px', top: DH * 1.04 + 'px', width: DW * .9 + 'px', height: DH * .19 + 'px', transform: 'translate(-50%,-50%)', background: 'radial-gradient(ellipse,rgba(0,0,0,.6),rgba(0,0,0,0) 70%)' });
    mk(stage, null, null, { position: 'absolute', left: DW / 2 + 'px', top: DH * .47 + 'px', width: DW * 1.2 + 'px', height: DH * 1.3 + 'px', transform: 'translate(-50%,-50%)', background: 'radial-gradient(ellipse,rgba(255,255,255,.07),rgba(255,255,255,0) 65%)' });
    const dev = Object.assign(document.createElement('img'), { src: c.src }); Object.assign(dev.style, { position: 'absolute', left: 0, top: 0, width: DW + 'px' }); stage.appendChild(dev);
    const taps = (c.taps || []).map(k => ({ k,
      hi: mk(stage, null, null, { position: 'absolute', left: k.x - k.w / 2 + 'px', top: k.y - k.h / 2 + 'px', width: k.w + 'px', height: k.h + 'px', borderRadius: k.h / 2 + 'px', border: '3px solid var(--accent)', background: 'rgba(255,255,255,.18)', boxShadow: '0 0 40px var(--accent)', opacity: 0 }),
      rr: mk(stage, 'pr', null, { left: k.x + 'px', top: k.y + 'px', width: '60px', height: '60px', opacity: 0 }),
      cur: mk(stage, null, CURSOR, { position: 'absolute', left: 0, top: 0, transformOrigin: '0 0', opacity: 0 }) }));
    const cos = (c.callouts || []).map(k => { const above = k.side !== 'below', gap = k.gap || 95, cy = above ? k.y - gap : k.y + gap, cxp = k.cardX ?? k.x;
      return { k, above,
        ln: mk(stage, 'line', null, { left: k.x - 1.5 + 'px', top: Math.min(cy, k.y) + 'px', height: Math.abs(k.y - cy) + 'px', transformOrigin: above ? '50% 0' : '50% 100%' }),
        dt: mk(stage, 'dot', null, { left: k.x + 'px', top: k.y + 'px' }), pr: mk(stage, 'pr', null, { left: k.x + 'px', top: k.y + 'px', width: '40px', height: '40px' }),
        card: mk(stage, 'card', `<div class="ic">${svg(k.icon)}</div><div><div class="t1">${k.title}</div><div class="t2">${k.sub || ''}</div></div>`, { left: cxp + 'px', top: cy + 'px' }) }; });
    const keys = c.keys;
    const cam = lt => { if (lt <= keys[0].t) return keys[0]; for (let i = 0; i < keys.length - 1; i++) { const a = keys[i], b = keys[i + 1];
      if (lt >= a.t && lt < b.t) { const x = eIO(seg(lt, a.t, b.t)); return { s: lerp(a.s, b.s, x), cx: lerp(a.cx, b.cx, x), cy: lerp(a.cy, b.cy, x), rx: lerp(a.rx, b.rx, x), ry: lerp(a.ry, b.ry, x) }; } } return keys[keys.length - 1]; };
    return (t, lt, dur) => {
      const o = seg(lt, 0, .5) * (1 - seg(lt, dur - .6, dur)); el.style.opacity = o; el.style.display = o <= .001 ? 'none' : 'block';
      const k = cam(lt), ent = eOut5(seg(lt, 0, 1.4));
      stage.style.transform = `rotateX(${k.rx + Math.sin(lt * .7 + 1) * 1.2}deg) rotateY(${k.ry + Math.sin(lt * .9) * 2.2}deg) scale(${k.s}) translate(${-k.cx}px,${-(k.cy - (1 - ent) * 420)}px)`;
      dev.style.opacity = clamp(seg(lt, 0, .8) * 1.4);
      cos.forEach(({ k: q, ln, dt, pr, card }) => {
        const i = eBack(seg(lt, q.in, q.in + .5)), op = clamp(seg(lt, q.in, q.in + .25)) * (1 - seg(lt, q.out, q.out + .3));
        card.style.opacity = op; card.style.transform = `translate(-50%,-50%) scale(${lerp(.7, 1, i)}) translateY(${(1 - i) * 20}px)`;
        const lp = eOut3(seg(lt, q.in + .25, q.in + .7)); ln.style.transform = `scaleY(${lp})`; ln.style.opacity = op * .8;
        dt.style.opacity = op * clamp(lp * 2); dt.style.transform = `translate(-50%,-50%) scale(${lerp(.2, 1, eBack(seg(lt, q.in + .5, q.in + .85)))})`;
        const pp = ((lt - q.in - .6) % 1.2 + 1.2) % 1.2 / 1.2; pr.style.opacity = lt > q.in + .6 ? op * (1 - pp) * .9 : 0; pr.style.transform = `translate(-50%,-50%) scale(${1 + pp * 2.6})`; });
      taps.forEach(({ k: q, hi, rr, cur }) => {
        const hp = seg(lt, q.at, q.at + .2), hf = 1 - seg(lt, q.at + .6, q.at + 1.0);
        hi.style.opacity = hp * hf; hi.style.transform = `scale(${lerp(.96, 1, eOut3(hp)) + .02 * Math.sin(clamp(seg(lt, q.at, q.at + .5)) * 3.14)})`;
        const rp = seg(lt, q.at, q.at + .7); rr.style.opacity = rp > 0 && rp < 1 ? (1 - rp) * .9 : 0; rr.style.transform = `translate(-50%,-50%) scale(${1 + eOut3(rp) * 9})`;
        const cp = eIO(seg(lt, q.at - .65, q.at - .02)), press = seg(lt, q.at - .02, q.at + .06) - seg(lt, q.at + .06, q.at + .2);
        cur.style.left = lerp(q.from.x, q.x + 20, cp) + 'px'; cur.style.top = lerp(q.from.y, q.y + 12, cp) + 'px';
        cur.style.opacity = seg(lt, q.at - .7, q.at - .5) * (1 - seg(lt, q.at + .5, q.at + .8)); cur.style.transform = `scale(${1 - .14 * press})`; });
    };
  }

  // ---------- END CARD ----------
  function buildEnd(c) {
    const el = mk(root, 'scene');
    mk(el, 'c', null, { top: H * .435 + 'px', width: '1500px', height: '1500px', borderRadius: '50%', background: 'radial-gradient(circle,rgba(255,255,255,.10),rgba(255,255,255,0) 62%)' });
    const ringEls = [0, 1, 2].map(() => mk(el, 'ring', null, { left: '50%', top: H * .305 + 'px' }));
    const logo = c.logo && Object.assign(document.createElement('img'), { src: c.logo, className: 'c logo' });
    if (logo) { Object.assign(logo.style, { top: H * .305 + 'px', width: c.logoSize + 'px', height: c.logoSize + 'px', borderRadius: (c.logoRadius ?? c.logoSize / 4) + 'px' }); el.appendChild(logo); }
    const wm = mk(el, 'c serif row accent', null, { top: H * .48 + 'px', fontSize: (c.wordmarkSize || 170) + 'px', gap: 0 });
    const letters = [...c.wordmark].map(ch => { const s = document.createElement('span'); s.className = 'w'; s.textContent = ch; wm.appendChild(s); return s; });
    const tag = c.tagline && mk(el, 'c sans', c.tagline, { top: H * .645 + 'px', fontSize: '36px', color: 'var(--muted)' });
    const url = c.url && mk(el, 'c sans pill', `${svg('lock', 30)}${c.url}`, { top: H * .757 + 'px' });
    return (t, lt, dur) => {
      const en = eOut3(seg(lt, 0, .7)); el.style.opacity = en; el.style.display = en <= .001 ? 'none' : 'block';
      const lp = seg(lt, .1, .9); if (logo) put(logo, { s: lerp(.3, 1, eBack(lp)), o: clamp(lp * 3), y: lt > .9 ? Math.sin(lt * 1.7) * 6 : 0 });
      ringEls.forEach((r, i) => { const p = ((lt - .8 - i * .7) % 2.1 + 2.1) % 2.1 / 2.1; r.style.width = r.style.height = (c.logoSize + 560 * eOut3(p)) + 'px'; r.style.opacity = lt > .8 ? (1 - p) * .45 : 0; });
      letters.forEach((w, i) => wordIn(w, lt, .55 + i * .08, .7, 70, 16));
      if (tag) { const p = eOut5(seg(lt, 1.2, 1.9)); put(tag, { y: (1 - p) * 24, o: p }); }
      if (url) { const p = eOut5(seg(lt, 1.6, 2.3)); put(url, { y: (1 - p) * 30, o: p, s: lerp(.9, 1, p) }); }
    };
  }

  // ---------- assemble ----------
  const srcs = [C.intro && C.intro.logo, C.kinetic && C.kinetic.orb, C.device && C.device.src, C.end && C.end.logo].filter(Boolean);
  const load = s => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(new Error('missing asset: ' + s)); i.src = s; });
  Promise.all([...new Set(srcs)].map(load).concat((T.fonts || []).map(f => document.fonts.load(`${f.style || 'normal'} ${(f.weight || '400').split(' ')[0]} 40px '${f.family}'`)),
      [document.fonts.load(`500 30px ${T.sans}`)])).then(imgs => {
    const byS = Object.fromEntries([...new Set(srcs)].map((s, i) => [s, imgs[i]]));
    const add = (cfg, fn) => cfg && scenes.push({ start: cfg.start, end: cfg.end, fn });
    if (C.intro) add(C.intro, buildIntro(C.intro)); if (C.kinetic) add(C.kinetic, buildKinetic(C.kinetic));
    if (C.device) add(C.device, buildDevice(C.device, byS[C.device.src])); if (C.end) add(C.end, buildEnd(C.end));
    window.READY = true; window.render(0);
  }).catch(e => { window.READY_ERROR = String(e); console.error(e); });

  window.render = t => {
    drawBg(t); root.style.opacity = seg(t, 0, .5) * (1 - seg(t, V.duration - .5, V.duration));
    // lt is clamped to the scene's own range: at lt=0 / lt=dur every scene is fully hidden or fully exited
    scenes.forEach(s => { const dur = s.end - s.start; s.fn(t, Math.min(dur, Math.max(0, t - s.start)), dur); });
  };
  window.READY = false;
})();
