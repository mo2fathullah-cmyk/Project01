// Realistic 3D helpers for the sheet-metal series (three.js r149).
// Everything is a pure function of time: scenes rebuild their moving parts inside update(t).
(function () {
  const T = THREE;
  const S3 = {};

  function studioEnv(renderer) {
    const room = new T.Scene();
    const box = new T.Mesh(new T.BoxGeometry(20, 12, 20), new T.MeshBasicMaterial({color: 0x101218, side: T.BackSide}));
    room.add(box);
    const panel = (w, h, x, y, z, ry, rx, k, col = 0xffffff) => {
      const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({color: col, side: T.DoubleSide}));
      m.material.color.multiplyScalar(k); m.position.set(x, y, z); m.rotation.set(rx || 0, ry || 0, 0); room.add(m);
    };
    panel(7, 3, 0, 5.9, 0, 0, Math.PI / 2, 9);            // big softbox above
    panel(3, 7, -9.9, 2, 2, Math.PI / 2, 0, 5, 0xfff1e0); // warm left
    panel(2.5, 7, 9.9, 1, -2, -Math.PI / 2, 0, 3.5, 0xdde8ff);// cool right
    panel(9, 1.2, 0, 1.5, 9.9, Math.PI, 0, 2.5);
    panel(20, 0.4, 0, -3, -9.9, 0, 0, 1.2);              // front strip
    const pm = new T.PMREMGenerator(renderer);
    const tex = pm.fromScene(room, 0.03).texture;
    pm.dispose();
    return tex;
  }

  S3.init = function (el, o = {}) {
    const W = el.clientWidth, H = el.clientHeight;
    const r = new T.WebGLRenderer({antialias: true, alpha: true, preserveDrawingBuffer: true});
    r.setPixelRatio(window.devicePixelRatio); r.setSize(W, H);
    r.outputEncoding = T.sRGBEncoding; r.toneMapping = T.ACESFilmicToneMapping; r.toneMappingExposure = o.exposure || 1.05;
    r.physicallyCorrectLights = true;
    r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap;
    el.appendChild(r.domElement);
    const scene = new T.Scene();
    scene.environment = studioEnv(r);
    const key = new T.DirectionalLight(0xffffff, 2.2); key.position.set(6, 12, 8); key.castShadow = true;
    key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0012; key.shadow.normalBias = 0.05; key.shadow.radius = 3;
    const sc = key.shadow.camera; sc.left = -12; sc.right = 12; sc.top = 12; sc.bottom = -12; sc.near = 1; sc.far = 40;
    scene.add(key);
    const rim = new T.DirectionalLight(0xbfd6ff, 0.9); rim.position.set(-8, 6, -8); scene.add(rim);
    const ground = new T.Mesh(new T.PlaneGeometry(80, 80), new T.ShadowMaterial({opacity: 0.32}));
    ground.rotation.x = -Math.PI / 2; ground.position.y = o.groundY ?? -3; ground.receiveShadow = true; scene.add(ground);
    const cam = new T.PerspectiveCamera(o.fov || 32, W / H, 0.05, 300);
    const ctx = {T, renderer: r, scene, cam, el, W, H, ground, key};
    ctx.setCam = (c) => {
      const d = Math.PI / 180, tg = c.target || [0, 0, 0];
      cam.position.set(tg[0] + c.r * Math.cos(c.phi * d) * Math.sin(c.theta * d), tg[1] + c.r * Math.sin(c.phi * d),
        tg[2] + c.r * Math.cos(c.phi * d) * Math.cos(c.theta * d));
      cam.lookAt(tg[0], tg[1], tg[2]);
      if (c.fov) { cam.fov = c.fov; cam.updateProjectionMatrix(); }
    };
    ctx.project = (v) => {
      const p = new T.Vector3(...v); p.project(cam);
      return {x: (p.x * 0.5 + 0.5) * W, y: (-p.y * 0.5 + 0.5) * H, behind: p.z > 1};
    };
    ctx.render = () => r.render(scene, cam);
    return ctx;
  };

  // ---------- materials ----------
  S3.M = {};
  S3.mats = function () {
    const std = (c, m, r, extra = {}) => new T.MeshStandardMaterial(Object.assign({color: c, metalness: m, roughness: r, envMapIntensity: 1.1}, extra));
    Object.assign(S3.M, {
      copper: std(0xD9774A, 1, 0.26),
      copperDark: std(0xB8653D, 1, 0.42),
      steel: std(0xC3CBD3, 1, 0.34),
      tool: std(0xE3E8EE, 1, 0.18),
      block: std(0x707A86, 1, 0.48),
      shoe: std(0x4B5563, 0.85, 0.5),
      paint: std(0x2F6FB0, 0.2, 0.45),
      yellow: std(0xF3C318, 0.15, 0.5),
      rubber: std(0x1E2127, 0.0, 0.8),
      crack: new T.MeshBasicMaterial({color: 0xFF3B3B}),
      glowGreen: new T.MeshBasicMaterial({color: 0x34E6A0, transparent: true, opacity: 0.35, depthWrite: false}),
      glowSun: new T.MeshBasicMaterial({color: 0xFFD23F, transparent: true, opacity: 0.38, depthWrite: false}),
      glowRed: new T.MeshBasicMaterial({color: 0xFF4D4D, transparent: true, opacity: 0.38, depthWrite: false}),
    });
    return S3.M;
  };

  const shad = (m, cast = true, recv = true) => { m.castShadow = cast; m.receiveShadow = recv; return m; };
  S3.shad = shad;
  S3.box = (w, h, d, mat, x = 0, y = 0, z = 0) => { const m = shad(new T.Mesh(new T.BoxGeometry(w, h, d), mat)); m.position.set(x, y, z); return m; };
  S3.cyl = (r, h, mat, x = 0, y = 0, z = 0, seg = 40) => { const m = shad(new T.Mesh(new T.CylinderGeometry(r, r, h, seg), mat)); m.position.set(x, y, z); return m; };

  // Flat plate in the XZ plane: x along [0,L], z across [-w/2,w/2], thickness t upward from y=0.
  // holes: [{x, z, r, sx}] (sx stretches the hole along x into an oval); outline: optional array of [x,z] points.
  S3.plateGeo = function (L, w, t, holes = [], outline = null, bevel = 0.012) {
    const s = new T.Shape();
    const pts = outline || [[0, -w / 2], [L, -w / 2], [L, w / 2], [0, w / 2]];
    pts.forEach(([x, z], i) => (i ? s.lineTo(x, -z) : s.moveTo(x, -z)));
    s.closePath();
    holes.forEach(h => { const p = new T.Path(); p.absellipse(h.x, -(h.z || 0), h.r * (h.sx || 1), h.r * (h.sz || 1), 0, Math.PI * 2, true); s.holes.push(p); });
    const g = new T.ExtrudeGeometry(s, {depth: Math.max(0.001, t - 2 * bevel), curveSegments: 40, bevelEnabled: bevel > 0,
      bevelThickness: bevel, bevelSize: bevel, bevelSegments: 2});
    g.rotateX(-Math.PI / 2); g.translate(0, bevel, 0);
    return g;
  };

  // Bend arc in the XY plane at x=0, sweeping 'a' radians, inside radius R, thickness t, width w along z. dir -1 = down, +1 = up
  S3.arcGeo = function (R, t, a, w, dir) {
    const s = new T.Shape(), n = Math.max(6, Math.ceil(a / 0.08));
    const P = (rho, f) => dir < 0 ? [rho * Math.sin(f), -R + rho * Math.cos(f)] : [rho * Math.sin(f), R + t - rho * Math.cos(f)];
    const ro = dir < 0 ? R + t : R, ri = dir < 0 ? R : R + t;     // ro = top surface radius
    for (let i = 0; i <= n; i++) { const [x, y] = P(ro, a * i / n); i ? s.lineTo(x, y) : s.moveTo(x, y); }
    for (let i = n; i >= 0; i--) { const [x, y] = P(ri, a * i / n); s.lineTo(x, y); }
    s.closePath();
    const g = new T.ExtrudeGeometry(s, {depth: w, bevelEnabled: false, curveSegments: 2});
    g.translate(0, 0, -w / 2);
    return g;
  };

  // A bent part: segs[i] = {L, holes, outline}; bends[i] between seg i and i+1 = {R, a (rad), dir}
  S3.bent = function (spec, mat) {
    const {w, t} = spec;
    const root = new T.Group();
    let parent = root;
    spec.segs.forEach((sg, i) => {
      parent.add(shad(new T.Mesh(S3.plateGeo(sg.L, w, t, sg.holes || [], sg.outline || null, spec.bevel ?? 0.01), mat)));
      const b = spec.bends && spec.bends[i];
      if (!b) return;
      const R = Math.max(0.004, b.R), a = Math.max(0.0001, b.a);
      const at = new T.Group(); at.position.x = sg.L; parent.add(at);
      at.add(shad(new T.Mesh(S3.arcGeo(R, t, a, w, b.dir), mat)));
      const piv = new T.Group(), inner = new T.Group();
      if (b.dir < 0) { piv.position.y = -R; piv.rotation.z = -a; inner.position.y = R; }
      else { piv.position.y = R + t; piv.rotation.z = a; inner.position.y = -(R + t); }
      at.add(piv); piv.add(inner); parent = inner;
    });
    return root;
  };

  // Jagged crack strip lying on a surface (points in local XZ), drawn slightly above y
  S3.crack = function (pts, y, width = 0.035) {
    const g = new T.Group();
    for (let i = 1; i < pts.length; i++) {
      const [x0, z0] = pts[i - 1], [x1, z1] = pts[i], L = Math.hypot(x1 - x0, z1 - z0);
      const m = new T.Mesh(new T.BoxGeometry(L, 0.01, width), S3.M.crack);
      m.position.set((x0 + x1) / 2, y, (z0 + z1) / 2); m.rotation.y = -Math.atan2(z1 - z0, x1 - x0); g.add(m);
    }
    return g;
  };

  S3.clear = function (grp) {
    for (let i = grp.children.length - 1; i >= 0; i--) {
      const c = grp.children[i]; grp.remove(c);
      c.traverse(o => { if (o.geometry && !o.userData.keep) o.geometry.dispose(); });
    }
  };

  S3.ease = x => (x <= 0 ? 0 : x >= 1 ? 1 : x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  S3.seg = (t, a, b) => S3.ease((t - a) / (b - a));
  S3.lin = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));

  window.S3 = S3;
})();
