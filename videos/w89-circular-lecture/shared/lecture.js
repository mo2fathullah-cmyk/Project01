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
  // energetic background: rotating sunburst, spinning rings, floating shapes (all on the seekable timeline)
  F.insertAdjacentHTML('afterbegin', '<div id="deco"><div class="rays"></div><div class="ringA"></div><div class="ringB"></div>' +
    '<i class="fl f1"></i><i class="fl f2"></i><i class="fl f3"></i><i class="fl f4"></i><i class="fl f5"></i><b class="zz z1"></b><b class="zz z2"></b></div>');
  const wipe = H('div'); wipe.id = 'wipe'; wipe.innerHTML = '<i></i><i></i>'; F.appendChild(wipe);
  F.insertAdjacentHTML('beforeend', '<svg id="grain" width="1920" height="1080"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>');

  // ---------- scenes ----------
  const tl = gsap.timeline({paused: true, defaults: {ease: 'power3.out', duration: .55}});
  const REV = [];        // {t, el, kind, hl}
  const RINGS = [];      // countdown rings
  const SC = [];         // scene in/out times
  const rev = (el, t, kind = 'rise', hl = false) => REV.push({el, t, kind, hl});
  const SFXX = {boom: [], whoosh: []};   // extra sound cues from special motions
  const when = (o, def) => o && o.at ? at(o.at, o.fr || 0, o.dt || 0) : def;

  function pics(s, root, t0) {
    (s.pics || []).forEach(p => {
      const d = H('div', 'pic' + (p.cover ? ' cover' : ''), `<div class="cam"><img src="${IMG(p.img)}"></div>` + (p.tag ? `<div class="tagline">${p.tag}</div>` : ''), box(p.box, p.bg ? 'background:' + p.bg : ''));
      root.appendChild(d); const tp = when(p, t0 + .1), cam = d.querySelector('.cam');
      if (p.mo === 'spinzoom') {
        tl.fromTo(d, {opacity: 0, scale: .15, rotation: -240}, {opacity: 1, scale: 1, rotation: 0, duration: 1.2, ease: 'back.out(1.25)', immediateRender: false}, tp);
        tl.fromTo(cam, {scale: 1.0, rotation: 0}, {scale: 1.12, rotation: 2.5, duration: 24, ease: 'none', immediateRender: false}, tp + 1.2);
        SFXX.boom.push(+(tp + .9).toFixed(3));
      } else if (p.mo === 'flip') {
        tl.fromTo(d, {opacity: 0, rotationY: -100, transformPerspective: 1400}, {opacity: 1, rotationY: 0, duration: 1, ease: 'back.out(1.2)', immediateRender: false}, tp);
      } else if (p.mo === 'tour') {
        // camera tour: zoom + slight rotation to focus points (x, y as fractions of the picture)
        const W = p.box[2], Hh = p.box[3], k0 = p.tour[0];
        const mk = k => { const r = (k.r || 0) * Math.PI / 180, fx = k.x * W, fy = k.y * Hh;
          return {x: W / 2 - k.s * (Math.cos(r) * fx - Math.sin(r) * fy), y: Hh / 2 - k.s * (Math.sin(r) * fx + Math.cos(r) * fy), scale: k.s, rotation: k.r || 0}; };
        tl.fromTo(d, {opacity: 0, scale: .3, rotation: -25, y: 120}, {opacity: 1, scale: 1, rotation: 0, y: 0, duration: 1.1, ease: 'back.out(1.3)', immediateRender: false}, tp);
        gsap.set(cam, Object.assign({transformOrigin: '0 0'}, mk(k0)));
        p.tour.slice(1).forEach(k => { const tk = when(k); tl.to(cam, Object.assign({duration: k.d || 1.3, ease: 'power3.inOut'}, mk(k)), tk); SFXX.whoosh.push(+(tk + .1).toFixed(3)); });
      } else rev(d, tp, 'pop');
    });
    (s.stamps || []).forEach(p => {
      const d = H('div', 'stamp', p.t, `left:${p.x}px;top:${p.y}px;color:${p.color || 'var(--acc)'};border-color:${p.color || 'var(--acc)'};transform:rotate(${p.rot || -5}deg)`);
      root.appendChild(d); rev(d, when(p, t0 + .3), 'stamp', true);
    });
    (s.notes || []).forEach(p => { const d = H('div', 'note' + (p.big ? ' big' : ''), p.t, box(p.box)); root.appendChild(d); rev(d, when(p, t0 + .3), p.big ? 'rise' : 'fade'); });
  }
  const BUILD = {
    title(s, r, t0) {
      const ry = H('div', 'burst', null, 'left:160px;top:-260px;width:1600px;height:1600px'); r.appendChild(ry);
      tl.fromTo(ry, {rotation: 0, scale: .4, opacity: 0}, {rotation: 160, scale: 1, opacity: 1, duration: 14, ease: 'power1.out', immediateRender: false}, t0);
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
      const g = H('div', 'grid' + (s.big ? ' big' : '') + (s.mid ? ' mid' : '') + (s.type === 'quiz' ? ' qz' : ''), null, box(s.gridBox || s.box || [120, 250, 1680]) + `grid-template-columns:repeat(${s.cols || 3},1fr)`); r.appendChild(g);
      if (s.banner) { const bn = H('div', 'banner', s.banner.t, box(s.banner.box)); r.appendChild(bn); rev(bn, when(s.banner, t0 + .3), 'stamp', true); }
      s.items.forEach((p, i) => {
        const ic = p.img ? `<div class="ic"><img src="${IMG(p.img)}"></div>` : p.ic ? `<div class="ic">${p.ic}</div>` : '';
        const d = H('div', 'gc card', ic + `<div class="h">${p.h}</div>` + (p.d ? `<div class="d">${md(p.d)}</div>` : '') + (p.ans ? `<div class="ans">${p.ans}</div>` : ''));
        if (p.style) d.style.cssText += p.style;
        g.appendChild(d); rev(d, when(p, t0 + .3 + i * .15), 'spin', p.hl); d._rot = s.tilt ? [-2.2, 1.6, -1.2, 2, -1.6][i % 5] : 0;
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
      if (s.burst) { const ry = H('div', 'burst', null, 'left:260px;top:-360px;width:1400px;height:1400px'); r.appendChild(ry);
        tl.fromTo(ry, {rotation: -40, opacity: 0}, {rotation: 60, opacity: 1, duration: 12, ease: 'power1.out', immediateRender: false}, t0); }
      const k = H('div', 'kcard card', `<div class="kl">${s.label || 'KEY POINT'}</div><div class="kt">${s.t}</div>`, s.box ? box(s.box) : ''); r.appendChild(k); rev(k, t0 + .25, 'zoom', true);
      (s.foot || []).forEach((p, i) => { const d = H('div', 'kfoot', p.t, `top:${700 + i * 70}px`); r.appendChild(d); rev(d, when(p, t0 + .8), 'rise'); });
    },
    bignum(s, r, t0) {
      const n = s.num, C = 2 * Math.PI * 200, tn = when(n, t0 + .5);
      const w = H('div', 'bign', `<svg width="520" height="520" viewBox="0 0 520 520"><circle cx="260" cy="260" r="200" fill="#fff" stroke="rgba(14,27,77,.13)" stroke-width="56"/>` +
        `<circle class="arc" cx="260" cy="260" r="200" fill="none" stroke="var(--acc)" stroke-width="56" stroke-linecap="butt" transform="rotate(-90 260 260)" stroke-dasharray="${C}" stroke-dashoffset="${C}"/></svg>` +
        `<div class="v"${n.vsize ? ` style="font-size:${n.vsize}px"` : ''}>0${n.suf}</div><div class="lb">${n.label}</div>` + (n.src ? `<div class="src">${n.src}</div>` : ''), 'left:170px;top:215px'); r.appendChild(w);
      tl.fromTo(w, {opacity: 0, scale: .3, rotation: -180}, {opacity: 1, scale: 1, rotation: 0, duration: 1, ease: 'back.out(1.3)', immediateRender: false}, t0 + .2);
      const o = {v: 0}, ve = w.querySelector('.v');
      tl.fromTo(o, {v: 0}, {v: n.v, duration: 1.8, ease: 'power2.out', immediateRender: false, onUpdate: () => { ve.textContent = o.v.toFixed(n.dec || 0) + n.suf; }}, tn);
      tl.fromTo(w.querySelector('.arc'), {attr: {'stroke-dashoffset': C}}, {attr: {'stroke-dashoffset': n.full ? 0 : C * (1 - n.v / 100)}, duration: 1.8, ease: 'power2.out', immediateRender: false}, tn);
      tl.fromTo(ve, {scale: 1}, {scale: 1.18, duration: .25, yoyo: true, repeat: 1, ease: 'power2.out', immediateRender: false}, tn + 1.8);
      SFXX.boom.push(+(tn + 1.8).toFixed(3));
      const sd = H('div', 'pts', null, box(s.sideBox || [830, 340, 950])); r.appendChild(sd);
      (s.side || []).forEach((p, i) => { const d = H('div', 'pt big card' + (p.hl ? ' hl' : ''), `<div>${p.t}</div>`); sd.appendChild(d); rev(d, when(p, tn + 1 + i), 'slide', p.hl); });
    },
    loop(s, r, t0) {
      const N = s.nodes.length, R = 230, cx = 540, cy = 555, step = 360 / N;
      const wl = H('div', 'wheel', `<svg width="620" height="620" viewBox="0 0 620 620"><circle class="track" cx="310" cy="310" r="${R}" fill="none" stroke="var(--acc2)" stroke-opacity=".28" stroke-width="44"/>` +
        `<circle class="flowc" cx="310" cy="310" r="${R}" fill="none" stroke="var(--acc2)" stroke-width="10" stroke-dasharray="34 26" stroke-linecap="round"/></svg>`, `left:${cx - 310}px;top:${cy - 310}px`);
      r.appendChild(wl);
      const ctr = H('div', 'wctr', s.center, `left:${cx - 115}px;top:${cy - 115}px`); r.appendChild(ctr);
      tl.fromTo(wl, {opacity: 0, scale: .2, rotation: -200}, {opacity: 1, scale: 1, rotation: 0, duration: 1.2, ease: 'back.out(1.2)', immediateRender: false}, t0 + .1);
      tl.fromTo(ctr, {opacity: 0, scale: .4}, {opacity: 1, scale: 1, duration: .6, ease: 'back.out(2)', immediateRender: false}, t0 + .9);
      tl.fromTo(wl.querySelector('.flowc'), {attr: {'stroke-dashoffset': 0}}, {attr: {'stroke-dashoffset': -1800}, duration: 40, ease: 'none', immediateRender: false}, t0);
      const nodes = s.nodes.map((p, i) => {
        const a = (-90 + i * step) * Math.PI / 180;
        const d = H('div', 'wn', `<div class="in"><div class="disc">${p.ic}</div></div>`, `left:${310 + R * Math.cos(a) - 70}px;top:${310 + R * Math.sin(a) - 70}px`);
        wl.appendChild(d);
        tl.fromTo(d, {opacity: 0, scale: .3}, {opacity: 1, scale: 1, duration: .5, ease: 'back.out(2)', immediateRender: false}, t0 + .9 + i * .12);
        return d;
      });
      // right panel: one big card per step, flips in when the voice names it; the wheel turns so that step comes to the top
      s.nodes.forEach((p, i) => {
        const ti = when(p), card = H('div', 'wcard card', `<div class="sn">STEP ${i + 1} OF ${N}</div><div class="ic">${p.ic}</div><div class="h">${p.h}</div><div class="d">${p.d}</div>`, 'left:1010px;top:270px;width:800px');
        r.appendChild(card);
        tl.fromTo(card, {opacity: 0, rotationX: -90, transformPerspective: 1200}, {opacity: 1, rotationX: 0, duration: .6, ease: 'back.out(1.4)', immediateRender: false}, ti);
        if (i + 1 < N) tl.to(card, {opacity: 0, rotationX: 90, duration: .35, ease: 'power2.in'}, when(s.nodes[i + 1]) - .3);
        tl.to(wl, {rotation: -i * step, duration: 1, ease: 'back.inOut(1.3)'}, ti - .15);
        nodes.forEach(nd => tl.to(nd.querySelector('.in'), {rotation: i * step, duration: 1, ease: 'back.inOut(1.3)'}, ti - .15));
        tl.to(nodes[i], {scale: 1.28, duration: .5, ease: 'back.out(2)'}, ti + .4);
        tl.fromTo(nodes[i].querySelector('.disc'), {backgroundColor: '#0E1B4D'}, {backgroundColor: '#FF4F12', duration: .3, immediateRender: false}, ti + .4);
        if (i > 0) { tl.to(nodes[i - 1], {scale: 1, duration: .4}, ti + .3); tl.to(nodes[i - 1].querySelector('.disc'), {backgroundColor: '#0E1B4D', duration: .3}, ti + .3); }
        SFXX.whoosh.push(+(ti).toFixed(3));
      });
      // after the last step: the whole loop spins once more and every node lights up
      const tl1 = when(s.nodes[N - 1]) + 2.2;
      if (s.ins) { const d = H('div', 'note big io', s.ins.t, 'left:1010px;top:600px;width:800px'); r.appendChild(d); rev(d, when(s.ins), 'slide'); }
      if (s.outs) { const d = H('div', 'note big io', s.outs.t, 'left:1010px;top:672px;width:800px'); r.appendChild(d); rev(d, when(s.outs), 'slide'); }
      if (s.ins) { const ts = when(s.ins); tl.to(wl, {rotation: -(N - 1) * step - 360, duration: 2.4, ease: 'power2.inOut'}, ts);
        nodes.forEach(nd => { tl.to(nd.querySelector('.in'), {rotation: (N - 1) * step + 360, duration: 2.4, ease: 'power2.inOut'}, ts); 
          tl.to(nd.querySelector('.disc'), {backgroundColor: '#FF4F12', duration: .3}, ts + .3); });
        tl.to(nodes[N - 1], {scale: 1, duration: .4}, ts); }
    },
    timeline(s, r, t0) {
      const b = s.tlBox || [120, 520, 1680], E = s.events, gap = b[2] / E.length;
      const ln = H('div', 'tline', '<i></i>', box([b[0], b[1], b[2]])); r.appendChild(ln);
      tl.fromTo(ln.querySelector('i'), {scaleX: 0}, {scaleX: 1, duration: 1.6, ease: 'power2.inOut', immediateRender: false}, t0 + .3);
      E.forEach((e, i) => {
        const x = b[0] + gap * (i + .5), ti = when(e, t0 + .8 + i * .3), up = i % 2 === 0;
        const dot = H('div', 'tdot', e.yr, `left:${x - 66}px;top:${b[1] - 40}px`); r.appendChild(dot);
        const lab = H('div', 'tlab card', `<div class="ic">${e.ic || ''}</div><div class="h">${e.h}</div>` + (e.d ? `<div class="d">${md(e.d)}</div>` : ''),
          `left:${x - gap / 2 + 8}px;width:${gap - 16}px;` + (up ? `bottom:${1080 - b[1] + 66}px` : `top:${b[1] + 66}px`));
        r.appendChild(lab);
        tl.fromTo(dot, {opacity: 0, scale: 0, rotation: -180}, {opacity: 1, scale: 1, rotation: 0, duration: .6, ease: 'back.out(2)', immediateRender: false}, ti);
        tl.fromTo(lab, {opacity: 0, y: up ? 60 : -60, rotation: up ? -4 : 4}, {opacity: 1, y: 0, rotation: 0, duration: .6, ease: 'back.out(1.6)', immediateRender: false}, ti + .15);
        if (e.hl) tl.to(lab, {backgroundColor: '#FFE34D', duration: .3}, ti + .8);
        SFXX.boom.push(+(ti + .2).toFixed(3));
      });
    },
    flow(s, r, t0) {
      const f = H('div', 'flow', null, box(s.flowBox || s.box || [100, 300, 1720])); r.appendChild(f);
      if (s.banner && !(Array.isArray(s.type) && s.type.includes('grid'))) { const bn = H('div', 'banner', s.banner.t, box(s.banner.box)); r.appendChild(bn); rev(bn, when(s.banner, t0 + .3), 'stamp', true); }
      s.steps.forEach((p, i) => { const d = H('div', 'fs card' + (p.bad ? ' bad' : ''), `<div class="ic">${p.ic || ''}</div>` + (s.nums ? `<div class="n">STEP ${i + 1}</div>` : '') + `<div class="h">${p.h}</div>`); f.appendChild(d); rev(d, when(p, t0 + .3 + i * .2), p.bad ? 'stamp' : 'slide', p.bad); });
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
    tl.fromTo(root, {opacity: 0, x: 140, rotation: 1.2, scale: .95}, {opacity: 1, x: 0, rotation: 0, scale: 1, duration: .6, ease: 'power3.out', immediateRender: false}, tIn);
    if (si + 1 < S.scenes.length) tl.to(root, {opacity: 0, x: -140, rotation: -1, scale: .96, duration: .42, ease: 'power2.in'}, tOut);
    if (si > 0) tl.fromTo(wipe, {x: -2600}, {x: 2600, duration: .75, ease: 'power2.inOut', immediateRender: false}, tIn - .35);
  });
  // reveals: never before their scene is in
  REV.forEach(r => {
    const sc = SC.find(x => r.t >= x.tIn - .01 && r.t < x.tOut) || SC.find(x => r.el.closest && x.s && r.el.closest('.scene'));
    if (r.kind === 'bar') { tl.fromTo(r.el, {width: '0%'}, {width: r.w, duration: .9, ease: 'power2.out', immediateRender: false}, r.t); return; }
    if (r.kind === 'pop') tl.fromTo(r.el, {opacity: 0, scale: .82}, {opacity: 1, scale: 1, ease: 'back.out(1.8)', immediateRender: false}, r.t);
    else if (r.kind === 'stamp') tl.fromTo(r.el, {opacity: 0, scale: 2.2}, {opacity: 1, scale: 1, duration: .32, ease: 'power4.in', immediateRender: false}, r.t);
    else if (r.kind === 'spin') tl.fromTo(r.el, {opacity: 0, scale: .4, rotation: -25}, {opacity: 1, scale: 1, rotation: r.el._rot || 0, duration: .7, ease: 'back.out(1.6)', immediateRender: false}, r.t);
    else if (r.kind === 'slide') tl.fromTo(r.el, {opacity: 0, x: 160, rotation: 4}, {opacity: 1, x: 0, rotation: 0, duration: .6, ease: 'back.out(1.5)', immediateRender: false}, r.t);
    else if (r.kind === 'zoom') tl.fromTo(r.el, {opacity: 0, scale: .2, rotation: -12}, {opacity: 1, scale: 1, rotation: 0, duration: .9, ease: 'back.out(1.4)', immediateRender: false}, r.t);
    else if (r.kind === 'fade') tl.fromTo(r.el, {opacity: 0}, {opacity: 1, duration: .5, immediateRender: false}, r.t);
    else tl.fromTo(r.el, {opacity: 0, y: 28}, {opacity: 1, y: 0, immediateRender: false}, r.t);
  });
  const dq = s => F.querySelector('#deco ' + s);
  tl.fromTo(dq('.rays'), {rotation: 0}, {rotation: DUR * 4, duration: DUR, ease: 'none'}, 0);
  tl.fromTo(dq('.ringA'), {rotation: 0}, {rotation: DUR * 9, duration: DUR, ease: 'none'}, 0);
  tl.fromTo(dq('.ringB'), {rotation: 0}, {rotation: -DUR * 7, duration: DUR, ease: 'none'}, 0);
  F.querySelectorAll('#deco .fl, #deco .zz').forEach((e, i) => {
    const per = 2.6 + (i % 3) * .9;
    tl.fromTo(e, {y: 0, rotation: 0}, {y: (i % 2 ? -36 : 30), rotation: (i % 2 ? 25 : -20), duration: per, repeat: Math.ceil(DUR / per), yoyo: true, ease: 'sine.inOut'}, i * .4);
  });
  tl.set({}, {}, DUR);

  // ---------- sound-effect cues (voiced time) ----------
  const thump = [], boom = [], tick = [], whoosh = SC.slice(1).map(x => +(x.tIn + .3).toFixed(3));
  REV.filter(r => r.kind !== 'bar' && r.kind !== 'fade').map(r => r).sort((a, b) => a.t - b.t).forEach(r => {
    const arr = r.hl || r.kind === 'stamp' ? boom : thump; const t = +(r.t + (r.kind === 'stamp' ? .3 : .05)).toFixed(3);
    if (!arr.length || t - arr[arr.length - 1] > .3) arr.push(t);
  });
  RINGS.forEach(rg => { for (let k = 0; k < rg.secs; k++) tick.push(+(rg.t0 + k).toFixed(3)); });
  SFXX.boom.forEach(t => { if (!boom.some(b => Math.abs(b - t) < .3)) boom.push(t); }); boom.sort((a, b) => a - b);
  SFXX.whoosh.forEach(t => { if (!whoosh.some(b => Math.abs(b - t) < .4)) whoosh.push(t); }); whoosh.sort((a, b) => a - b);
  // energetic music windows (voiced time): [{from, to}] line ids; the documentary bed plays everywhere else
  window.MUSIC_ENERGY = (S.energy || []).map(w => [Math.max(0, T[IDX[w.from]][0] - (w.lead != null ? w.lead : .8)), w.to === 'END' ? DUR : T[IDX[w.to]][1] + (w.tail != null ? w.tail : 1.2)]);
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
