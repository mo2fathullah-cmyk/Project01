// Lecture engine: builds a 1920x1080 lecture video page from window.SPEC (spec.js) and window.VOX (timing.js).
// Every reveal is tied to a voice line (at = line id, fr = fraction of that line, dt = seconds offset), so the
// animation follows the narration exactly. Exposes window.ready (-> duration), window.seek(t), window.SFX_CUES.
(function () {
  const S = window.SPEC, $ = s => document.querySelector(s);
  const F = document.getElementById('frame');
  Object.entries(S.theme || {}).forEach(([k, v]) => document.documentElement.style.setProperty('--' + k, v));
  const L = S.lines, IDX = {}; L.forEach((l, i) => IDX[l.id] = i);
  // voiced spans per line; estimate if the voice is not built yet (stills preview)
  let T = window.VOX;
  if (!T) { T = []; let t = .6; L.forEach(l => { const d = Math.max(1.2, l.text.split(/\s+/).length / 2.7); T.push([t, t + d]); t += d + .6 + (l.pause || 0); }); }
  const DUR = window.NEW_DUR || (T[T.length - 1][1] + 2.5);
  const at = (id, fr = 0, dt = 0) => { const v = T[IDX[id]]; if (!v) throw new Error('no line ' + id); return v[0] + (v[1] - v[0]) * fr + dt; };
  const H = (tag, cls, html, css) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; if (css) e.style.cssText = css; return e; };
  const md = s => String(s).replace(/\*([^*]+)\*/g, '<b>$1</b>');
  const box = (b, extra = '') => `left:${b[0]}px;top:${b[1]}px;${b[2] ? 'width:' + b[2] + 'px;' : ''}${b[3] ? 'height:' + b[3] + 'px;' : ''}${extra}`;
  const IMG = n => `../shared/img/${n}`;

  // ---------- chrome ----------
  F.appendChild(H('div', 'abs', `<img src="../shared/logo-unimap.png" alt="UniMAP">`)).id = 'logo';
  const c = H('div', 'abs', `<span>${S.course}</span>`); c.id = 'course'; F.appendChild(c);
  const sc = H('div', 'abs', `<span><b>SET ${S.set} OF ${S.sets.length}</b> · ${S.sets[S.set - 1]}</span>`); sc.id = 'setchip'; F.appendChild(sc);
  const pg = H('div', 'abs', S.sets.map((_, i) => `<i class="${i + 1 < S.set ? 'done' : i + 1 === S.set ? 'now' : ''}"></i>`).join('')); pg.id = 'prog'; F.appendChild(pg);
  const wm = H('div', 'abs', 'DrFath'); wm.id = 'wm'; F.appendChild(wm);
  const cap = H('div', 'abs'); cap.id = 'cap'; F.appendChild(cap);
  const fl = H('div'); fl.id = 'flash'; F.appendChild(fl);
  F.insertAdjacentHTML('beforeend', '<svg id="grain" width="1920" height="1080"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>');

  // ---------- scenes ----------
  const tl = gsap.timeline({paused: true, defaults: {ease: 'power3.out', duration: .55}});
  const REV = [];        // {t, el, kind, hl}
  const RINGS = [];      // countdown rings
  const SC = [];         // scene in/out times
  const rev = (el, t, kind = 'rise', hl = false) => REV.push({el, t, kind, hl});
  const when = (o, def) => o && o.at ? at(o.at, o.fr || 0, o.dt || 0) : def;

  function pics(s, root, t0) {
    (s.pics || []).forEach(p => {
      const d = H('div', 'pic' + (p.cover ? ' cover' : ''), `<img src="${IMG(p.img)}">` + (p.tag ? `<div class="tagline">${p.tag}</div>` : ''), box(p.box, p.bg ? 'background:' + p.bg : ''));
      root.appendChild(d); rev(d, when(p, t0 + .1), 'pop');
    });
    (s.stamps || []).forEach(p => {
      const d = H('div', 'stamp', p.t, `left:${p.x}px;top:${p.y}px;color:${p.color || 'var(--acc)'};border-color:${p.color || 'var(--acc)'};transform:rotate(${p.rot || -5}deg)`);
      root.appendChild(d); rev(d, when(p, t0 + .3), 'stamp', true);
    });
    (s.notes || []).forEach(p => { const d = H('div', 'note', p.t, box(p.box)); root.appendChild(d); rev(d, when(p, t0 + .3), 'fade'); });
  }
  const BUILD = {
    title(s, r, t0) {
      const b = H('div', 't-big', `<div class="kick">${S.kicker}</div><div class="num">SET ${S.set}</div><div class="ttl">${S.sets[S.set - 1]}</div>` + (s.sub ? `<div class="sub">${s.sub}</div>` : ''));
      r.appendChild(b); rev(b, t0 + .15, 'rise', true);
      const row = H('div', 't-row', S.sets.map((n, i) => `<div class="${i + 1 === S.set ? 'now' : ''}">${i + 1} · ${n}</div>`).join(''));
      r.appendChild(row); rev(row, t0 + .6, 'fade');
    },
    points(s, r, t0) {
      const wrap = H('div', 'pts', null, box(s.box || [1040, 260, 760])); r.appendChild(wrap);
      s.pts.forEach((p, i) => {
        const d = H('div', 'pt', `<div class="b${p.e ? ' e' : ''}">${p.b != null ? p.b : i + 1}</div><div>${md(p.t)}</div>`);
        wrap.appendChild(d); rev(d, when(p, t0 + .3 + i * .2), 'rise', p.hl);
      });
    },
    grid(s, r, t0) {
      const g = H('div', 'grid', null, box(s.box || [120, 250, 1680]) + `grid-template-columns:repeat(${s.cols || 3},1fr)`); r.appendChild(g);
      s.items.forEach((p, i) => {
        const ic = p.img ? `<div class="ic"><img src="${IMG(p.img)}"></div>` : p.ic ? `<div class="ic">${p.ic}</div>` : '';
        const d = H('div', 'gc card', ic + `<div class="h">${p.h}</div>` + (p.d ? `<div class="d">${md(p.d)}</div>` : '') + (p.ans ? `<div class="ans">${p.ans}</div>` : ''));
        if (p.style) d.style.cssText += p.style;
        g.appendChild(d); rev(d, when(p, t0 + .3 + i * .15), 'pop', p.hl);
        if (p.ans) rev(d.querySelector('.ans'), when({at: p.ansAt, fr: p.ansFr || 0}), 'pop', false);
      });
    },
    calc(s, r, t0) {
      if (s.given) { const g = H('div', 'given', null, box(s.givenBox || [120, 250, 1680])); r.appendChild(g);
        s.given.forEach((p, i) => { const d = H('div', 'gv card', `<div class="v">${p.v}</div><div class="k">${p.k}</div>`); g.appendChild(d); rev(d, when(p, t0 + .3 + i * .15), 'pop'); }); }
      const st = H('div', 'steps', null, box(s.stepsBox || [120, 420, 1680])); r.appendChild(st);
      s.steps.forEach((p, i) => {
        const d = H('div', 'st card' + (p.hl ? ' hl' : ''), `<div class="n">${p.n != null ? p.n : i + 1}</div><div class="f">${md(p.x)}</div>`);
        st.appendChild(d); rev(d, when(p, t0 + .4 + i * .2), 'rise', p.hl);
      });
    },
    bars(s, r, t0) {
      const b = s.bars, wrap = H('div', 'bars card', `<div class="bt">${b.title}</div>`, box(b.box)); r.appendChild(wrap); rev(wrap, when(b, t0 + .3), 'rise');
      b.items.forEach(it => {
        const row = H('div', 'bar', `<div class="lb">${it.lb}</div><div class="tr">${it.segs.map(sg => `<div class="sg" style="background:${sg[1]}"></div>`).join('')}</div><div class="vl">${it.vl}</div>`);
        wrap.appendChild(row); const tt = when(it, t0 + .6);
        row.querySelectorAll('.sg').forEach((e, k) => { REV.push({el: e, t: tt + k * .5, kind: 'bar', w: (it.segs[k][0] / b.max * 100) + '%'}); });
        rev(row.querySelector('.vl'), tt + .4 * it.segs.length, 'fade', it.hl);
      });
      if (b.legend) wrap.appendChild(H('div', 'legend', b.legend.map(l => `<span><i style="background:${l[1]}"></i>${l[0]}</span>`).join('')));
    },
    quiz(s, r, t0) {
      const q = H('div', 'qcard card', `<div class="ql">PAUSE &amp; TRY</div><div class="qq">${s.q}</div>`, box(s.qBox || [120, 230, 1340])); r.appendChild(q); rev(q, t0 + .2, 'rise');
      if (s.items) BUILD.grid(s, r, t0 + .6);
      if (s.cd) { const rp = s.ringPos || [1560, 236];
        const rg = H('div', 'ring', `<svg width="230" height="230" viewBox="0 0 230 230"><circle cx="115" cy="115" r="96" fill="#fff" stroke="rgba(11,31,53,.14)" stroke-width="16"/><circle class="arc" cx="115" cy="115" r="96" fill="none" stroke="var(--acc)" stroke-width="16" stroke-linecap="round" transform="rotate(-90 115 115)" stroke-dasharray="603.2" stroke-dashoffset="0"/></svg><div class="n">${s.cd.secs}</div><div class="lb">PAUSE · THINK</div>`, box(rp));
        r.appendChild(rg); const c0 = T[IDX[s.cd.at]][1] + .25; RINGS.push({el: rg, t0: c0, secs: s.cd.secs});
        tl.fromTo(rg, {opacity: 0, scale: .6}, {opacity: 1, scale: 1, ease: 'back.out(2)', immediateRender: false}, c0 - .3);
        tl.to(rg, {opacity: 0, scale: .8, duration: .3}, c0 + s.cd.secs); }
    },
    key(s, r, t0) {
      const k = H('div', 'kcard card', `<div class="kl">${s.label || 'KEY POINT'}</div><div class="kt">${s.t}</div>`, s.box ? box(s.box) : ''); r.appendChild(k); rev(k, t0 + .25, 'rise', true);
    },
    flow(s, r, t0) {
      const f = H('div', 'flow', null, box(s.box || [100, 300, 1720])); r.appendChild(f);
      s.steps.forEach((p, i) => { const d = H('div', 'fs card', `<div class="ic">${p.ic || ''}</div><div class="n">STEP ${i + 1}</div><div class="h">${p.h}</div>`); f.appendChild(d); rev(d, when(p, t0 + .3 + i * .2), 'pop'); });
    },
  };

  S.scenes.forEach((s, si) => {
    const root = H('div', 'scene'); F.insertBefore(root, cap);
    const first = IDX[s.at], nxt = si + 1 < S.scenes.length ? IDX[S.scenes[si + 1].at] : L.length;
    const tIn = Math.max(0, T[first][0] - .5);
    const tOut = si + 1 < S.scenes.length ? T[nxt - 1][1] + .45 : DUR + 1;
    SC.push({tIn, tOut, s});
    if (s.head) root.appendChild(H('div', 'shd', s.head));
    pics(s, root, tIn);
    (Array.isArray(s.type) ? s.type : [s.type]).forEach(ty => BUILD[ty] && BUILD[ty](s, root, tIn));
    tl.fromTo(root, {opacity: 0, y: 26}, {opacity: 1, y: 0, duration: .5, immediateRender: false}, tIn);
    if (si + 1 < S.scenes.length) tl.to(root, {opacity: 0, y: -18, duration: .42, ease: 'power2.in'}, tOut);
  });
  // reveals: never before their scene is in
  REV.forEach(r => {
    const sc = SC.find(x => r.t >= x.tIn - .01 && r.t < x.tOut) || SC.find(x => r.el.closest && x.s && r.el.closest('.scene'));
    if (r.kind === 'bar') { tl.fromTo(r.el, {width: '0%'}, {width: r.w, duration: .9, ease: 'power2.out', immediateRender: false}, r.t); return; }
    if (r.kind === 'pop') tl.fromTo(r.el, {opacity: 0, scale: .82}, {opacity: 1, scale: 1, ease: 'back.out(1.8)', immediateRender: false}, r.t);
    else if (r.kind === 'stamp') tl.fromTo(r.el, {opacity: 0, scale: 2.2}, {opacity: 1, scale: 1, duration: .32, ease: 'power4.in', immediateRender: false}, r.t);
    else if (r.kind === 'fade') tl.fromTo(r.el, {opacity: 0}, {opacity: 1, duration: .5, immediateRender: false}, r.t);
    else tl.fromTo(r.el, {opacity: 0, y: 28}, {opacity: 1, y: 0, immediateRender: false}, r.t);
  });
  tl.set({}, {}, DUR);

  // ---------- sound-effect cues (voiced time) ----------
  const thump = [], boom = [], tick = [], whoosh = SC.slice(1).map(x => +(x.tIn + .3).toFixed(3));
  REV.filter(r => r.kind !== 'bar' && r.kind !== 'fade').map(r => r).sort((a, b) => a.t - b.t).forEach(r => {
    const arr = r.hl || r.kind === 'stamp' ? boom : thump; const t = +(r.t + (r.kind === 'stamp' ? .3 : .05)).toFixed(3);
    if (!arr.length || t - arr[arr.length - 1] > .3) arr.push(t);
  });
  RINGS.forEach(rg => { for (let k = 0; k < rg.secs; k++) tick.push(+(rg.t0 + k).toFixed(3)); });
  window.SFX_CUES = {boom, whoosh, thump: thump.filter(t => !boom.some(b => Math.abs(b - t) < .3)), tick, gain: {boom: .9, whoosh: .75, thump: .5, tick: .6}};

  // ---------- captions ----------
  const isEmo = w => /\p{Extended_Pictographic}|\p{Regional_Indicator}/u.test(w) && !/[a-z0-9]/i.test(w);
  const CAP = L.map(l => {
    const raw = l.cap || l.text; const chunks = [];
    const parts = raw.length <= 110 ? [raw] : raw.match(/[^.!?]+[.!?]+["']?\s*|[^.!?]+$/g).map(x => x.trim());
    let cur = ''; parts.forEach(p => { if (cur && (cur + ' ' + p).length > 110) { chunks.push(cur); cur = p; } else cur = cur ? cur + ' ' + p : p; }); if (cur) chunks.push(cur);
    return chunks.map(ch => ch.split(/\s+/).map(w => { const k = /^\*.*\*[.,?!:;]*$/.test(w); const s = w.replace(/\*/g, ''); const e = isEmo(s); return {s, k, e, wt: e ? 1 : s.length + 2 + (/[.,?!:]$/.test(s) ? 3 : 0)}; }));
  });
  let capKey = '';
  function drawCap(tn) {
    let i = -1;
    for (let j = 0; j < L.length; j++) { const s = T[j][0], e = T[j][1], nx = j + 1 < L.length ? T[j + 1][0] : 1e9; if (tn >= s - .15 && tn < Math.min(e + 1.1, nx - .15)) { i = j; break; } }
    if (i < 0) { cap.innerHTML = ''; capKey = ''; return; }
    const [s, e] = T[i], ch = CAP[i], tot = ch.reduce((a, c) => a + c.reduce((x, w) => x + w.wt, 0), 0);
    let acc = 0, ci = 0, wi = -1, run = 0; const p = Math.max(0, Math.min(1, (tn - s) / (e - s))) * tot;
    ch.forEach((c, k) => { c.forEach((w, j) => { if (acc <= p) { ci = k; wi = j; } acc += w.wt; }); });
    const key = i + ':' + ci;
    if (key !== capKey) { capKey = key; cap.innerHTML = '<div class="box">' + ch[ci].map(w => `<span class="w${w.k ? ' k' : ''}${w.e ? ' em' : ''}">${w.s}</span>`).join(' ') + '</div>'; }
    cap.querySelectorAll('.w').forEach((el, j) => el.classList.toggle('on', j === wi && tn < e + .05 && !ch[ci][j].e));
    const a = Math.min(1, (tn - s + .15) / .2); cap.style.opacity = Math.max(0, Math.min(a, (Math.min(e + 1.1, (i + 1 < L.length ? T[i + 1][0] : 1e9) - .15) - tn) / .2));
  }
  function drawRings(t) { RINGS.forEach(r => { const k = Math.max(0, Math.min(1, (t - r.t0) / r.secs)); r.el.querySelector('.arc').setAttribute('stroke-dashoffset', String(603.2 * k)); r.el.querySelector('.n').textContent = String(Math.max(1, Math.ceil(r.secs - (t - r.t0)))); }); }
  window.seek = t => { tl.seek(t, false); drawRings(t); drawCap(t); };
  window.ready = document.fonts.ready.then(() => Promise.all([...document.images].map(im => im.complete ? 1 : new Promise(r => { im.onload = im.onerror = r; })))).then(() => { seek(0); return DUR; });
})();
