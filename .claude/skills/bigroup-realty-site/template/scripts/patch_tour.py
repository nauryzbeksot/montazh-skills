import sys, re
f = sys.argv[1]
s = open(f, encoding='utf-8').read()

def rep(old, new):
    global s
    if old not in s:
        raise SystemExit('MISSING: ' + old[:80])
    s = s.replace(old, new, 1)

# ---- 1. apartment shell: replace single room box with multi-room plan ----
a = s.index('const D = RZ1 - RZ0, CZ = (RZ0 + RZ1) / 2;')
b = s.index('// back wall: walnut slats + shelving + TV')
s = s[:a] + r'''
const AX0 = -11.85, AX1 = 11.85, AZF = TD / 2 - 0.02, AZB = -TD / 2 + 0.1, WZ = 0.53;
{ const f = add(new THREE.PlaneGeometry(AX1 - AX0, AZF - AZB), floorMat, 0, 0.001, (AZF + AZB) / 2); f.rotation.x = -Math.PI / 2; f.castShadow = false;
  const c = add(new THREE.PlaneGeometry(AX1 - AX0, AZF - AZB), ceilMat, 0, RH, (AZF + AZB) / 2); c.rotation.x = Math.PI / 2; c.castShadow = false; }
function cut(segs, gaps) { for (const [a, b] of gaps) segs = segs.flatMap(([s, e]) => (b <= s || a >= e) ? [[s, e]] : [[s, a], [b, e]].filter(([p, q]) => q - p > 0.01)); return segs; }
function wallX(x, z0, z1, gaps = [], mat = wallMat) {
  for (const [s0, e] of cut([[z0, z1]], gaps)) add(new THREE.BoxGeometry(0.14, RH, e - s0), mat, x, RH / 2, (s0 + e) / 2);
  for (const [a, b] of gaps) add(new THREE.BoxGeometry(0.14, RH - 2.45, b - a), mat, x, 2.45 + (RH - 2.45) / 2, (a + b) / 2);
}
function wallZ(z, x0, x1, gaps = [], mat = wallMat) {
  for (const [s0, e] of cut([[x0, x1]], gaps)) add(new THREE.BoxGeometry(e - s0, RH, 0.14), mat, (s0 + e) / 2, RH / 2, z);
  for (const [a, b] of gaps) add(new THREE.BoxGeometry(b - a, RH - 2.45, 0.14), mat, (a + b) / 2, 2.45 + (RH - 2.45) / 2, z);
}
wallX(AX0, AZB, AZF);                         // left outer
wallX(AX1, WZ, AZF);                          // right outer (kitchen)
wallZ(WZ, -6.5, AX1);                         // living + kitchen back wall
wallZ(WZ, AX0, -6.5, [[-9.6, -7.8]]);         // bedroom back wall, door to bathroom
wallX(-6.5, WZ, AZF, [[5.6, 8.6]]);           // living | bedroom
wallX(6.5, WZ, AZF, [[1.3, 8.6]]);            // living | kitchen (wide opening)
wallX(-4, AZB, WZ);                           // bathroom right wall
wallZ(AZB, AX0, -4, [[-10.2, -5.2]]);         // bathroom back wall with window
// panoramic front glazing
for (let x = AX0; x <= AX1 + 0.01; x += 2.37) add(new THREE.BoxGeometry(0.07, RH, 0.08), metal, x, RH / 2, AZF - 0.1);
add(new THREE.BoxGeometry(AX1 - AX0, 0.1, 0.1), metal, 0, RH - 0.05, AZF - 0.1);
''' + s[b:]

# ---- 2. remove old living-room island ----
rep('''// kitchen island at right back
add(new THREE.BoxGeometry(2.6, 0.92, 0.95), stone, 4.6, 0.46, 2.6);
for (const x of [4.0, 5.2]) { add(new THREE.CylinderGeometry(0.2, 0.2, 0.05, 20), walnut, x, 0.72, 3.4); add(new THREE.CylinderGeometry(0.02, 0.02, 0.7, 6), metal, x, 0.35, 3.4); }
''', '')

# ---- 3. downlights / lights -> new rooms + playground ----
a = s.index('// downlights')
b = s.index('// ---------- complex blocks')
s = s[:a] + r'''
// ===== KITCHEN (x 6.5..11.85) =====
const oak = new THREE.MeshStandardMaterial({ color: 0xd8cdbd, roughness: 0.7 });
const black = new THREE.MeshStandardMaterial({ color: 0x15161a, roughness: 0.3, metalness: 0.4 });
add(new THREE.BoxGeometry(4.7, 2.7, 0.62), oak, 9.3, 1.35, WZ + 0.38);                       // tall units
for (let x = 7.3; x < 11.7; x += 0.78) add(new THREE.BoxGeometry(0.012, 2.5, 0.01), black, x, 1.35, WZ + 0.7);
add(new THREE.BoxGeometry(0.62, 0.9, 4.6), oak, AX1 - 0.38, 0.45, 3.9);                       // base run
add(new THREE.BoxGeometry(0.66, 0.05, 4.6), stone, AX1 - 0.38, 0.92, 3.9);
add(new THREE.BoxGeometry(0.5, 0.012, 0.6), black, AX1 - 0.4, 0.95, 3.0);                     // cooktop
add(new THREE.BoxGeometry(0.4, 0.04, 2.6), walnut, AX1 - 0.25, 1.9, 4.6);                     // open shelf
add(RB(1.05, 0.92, 2.8, 0.03), stone, 9.0, 0.46, 4.7);                                         // island
for (const z of [3.8, 4.7, 5.6]) { add(new THREE.CylinderGeometry(0.21, 0.21, 0.06, 24), walnut, 8.1, 0.74, z); add(new THREE.CylinderGeometry(0.02, 0.025, 0.72, 6), metal, 8.1, 0.36, z); }
for (const z of [3.8, 4.7, 5.6]) { const p = add(new THREE.SphereGeometry(0.17, 20, 14), shadeMat, 9.0, RH - 0.75, z); p.castShadow = false; add(new THREE.CylinderGeometry(0.004, 0.004, 0.6, 4), metal, 9.0, RH - 0.38, z); }
plant(AX1 - 0.6, 8.3, 1.0);
// ===== BEDROOM (x -11.85..-6.5) =====
const linen = new THREE.MeshStandardMaterial({ color: 0xf6f3ee, roughness: 1 });
const taupe = new THREE.MeshStandardMaterial({ color: 0xb7a893, roughness: 1 });
add(RB(0.16, 1.35, 2.6, 0.06), taupe, AX0 + 0.16, 0.95, 4.3);                                  // headboard
add(RB(2.2, 0.42, 1.95, 0.08), taupe, AX0 + 1.3, 0.25, 4.3);                                   // bed base
add(RB(2.05, 0.24, 1.85, 0.1), linen, AX0 + 1.35, 0.55, 4.3);                                  // duvet
for (const z of [3.85, 4.75]) add(RB(0.35, 0.18, 0.7, 0.08), linen, AX0 + 0.5, 0.75, z);
add(RB(0.55, 0.05, 1.9, 0.02), taupe, AX0 + 2.05, 0.69, 4.3);                                  // throw
for (const z of [2.6, 6.0]) { add(RB(0.5, 0.5, 0.5, 0.03), walnut, AX0 + 0.35, 0.25, z);
  add(new THREE.CylinderGeometry(0.12, 0.16, 0.25, 20, 1, true), shadeMat, AX0 + 0.35, 0.82, z); add(new THREE.CylinderGeometry(0.015, 0.015, 0.3, 6), metal, AX0 + 0.35, 0.6, z); }
{ const r = add(new THREE.PlaneGeometry(3.0, 3.2), new THREE.MeshStandardMaterial({ color: 0xd9d1c4, roughness: 1 }), AX0 + 1.6, 0.012, 4.3); r.rotation.x = -Math.PI / 2; r.castShadow = false; }
add(RB(0.45, 0.42, 1.4, 0.05), taupe, AX0 + 2.75, 0.21, 4.3);                                   // bench
add(new THREE.BoxGeometry(1.85, 2.6, 0.6), oak, -10.75, 1.3, WZ + 0.37);                         // wardrobe
add(new THREE.BoxGeometry(0.012, 2.4, 0.01), black, -10.75, 1.3, WZ + 0.68);
// ===== BATHROOM (x -11.85..-4, z -8.9..0.53) =====
function marble() {
  const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d');
  g.fillStyle = '#efebe4'; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 26; i++) { g.strokeStyle = `rgba(120,112,100,${0.08 + rnd() * 0.2})`; g.lineWidth = 0.6 + rnd() * 2.2; g.beginPath();
    let x = rnd() * 1024, y = 0; g.moveTo(x, y); while (y < 1024) { x += (rnd() - 0.5) * 60; y += 20 + rnd() * 40; g.lineTo(x, y); } g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
const marbleMat = new THREE.MeshStandardMaterial({ map: marble(), roughness: 0.25 });
{ const fl = add(new THREE.PlaneGeometry(7.85, 9.35), new THREE.MeshStandardMaterial({ map: marble(), roughness: 0.3, color: 0xd9d3ca }), -7.925, 0.004, (AZB + WZ) / 2); fl.rotation.x = -Math.PI / 2; fl.castShadow = false;
  const L = add(new THREE.PlaneGeometry(9.35, RH), marbleMat, AX0 + 0.08, RH / 2, (AZB + WZ) / 2, Math.PI / 2); L.castShadow = false;
  const R = add(new THREE.PlaneGeometry(9.35, RH), marbleMat, -4.08, RH / 2, (AZB + WZ) / 2, -Math.PI / 2); R.castShadow = false; }
const white = new THREE.MeshStandardMaterial({ color: 0xfbfaf7, roughness: 0.15 });
const chrome = new THREE.MeshStandardMaterial({ color: 0xcfd3d6, roughness: 0.1, metalness: 1 });
add(RB(1.75, 0.6, 0.85, 0.3), white, -9.4, 0.3, -7.3);                                          // freestanding tub
add(new THREE.CylinderGeometry(0.02, 0.02, 1.0, 8), chrome, -8.35, 0.5, -7.3);
add(RB(0.55, 0.45, 2.4, 0.04), walnut, -4.4, 0.75, -2.6);                                       // floating vanity
add(RB(0.6, 0.04, 2.5, 0.01), stone, -4.4, 0.99, -2.6);
for (const z of [-3.2, -2.0]) add(new THREE.CylinderGeometry(0.2, 0.17, 0.12, 28), white, -4.45, 1.07, z);
add(new THREE.BoxGeometry(0.03, 1.0, 2.2), new THREE.MeshStandardMaterial({ color: 0xc9ced2, roughness: 0.05, metalness: 0.85 }), -4.12, 1.75, -2.6);
add(new THREE.BoxGeometry(0.02, RH, 2.2), glass, -9.7, RH / 2, -0.7);                           // shower glass
add(new THREE.CylinderGeometry(0.22, 0.22, 0.02, 24), chrome, -10.8, RH - 0.25, -0.7);
plant(-5.0, -8.2, 0.9);
// bathroom window (slides open at the end of the apartment)
const bathWin = new THREE.Group();
{ const pane = new THREE.Mesh(new THREE.PlaneGeometry(5.0, 2.45), glass); pane.position.y = 1.225; bathWin.add(pane);
  for (const [w, h, x, y] of [[5, 0.07, 0, 0.035], [5, 0.07, 0, 2.415], [0.07, 2.45, -2.465, 1.225], [0.07, 2.45, 2.465, 1.225], [0.05, 2.45, 0, 1.225]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.05), metal); m.position.set(x, y, 0); bathWin.add(m); }
  bathWin.position.set(-7.7, Y0, AZB + 0.02); scene.add(bathWin); }
// downlights + interior lights
const downMat = new THREE.MeshBasicMaterial({ color: 0xfff1d6 });
for (let x = -10.5; x <= 10.5; x += 3) for (const z of [2.2, 6.8, -3, -7]) { if (z < 0 && x > -4.5) continue; const d = add(new THREE.CircleGeometry(0.06, 16), downMat, x, RH - 0.005, z); d.rotation.x = Math.PI / 2; d.castShadow = false; }
const roomLights = [];
for (const [x, z, k] of [[0, 4.6, 1], [-3.6, 2.6, 0.5], [3.6, 3.2, 0.5], [9, 4.6, 0.8], [-9, 4.4, 0.8], [-8, -2.5, 1.1], [-8, -6.5, 0.9]]) {
  const l = new THREE.PointLight(0xffc98f, 0, 11, 1.6); l.position.set(x, Y0 + RH - 0.5, z); l.userData.k = k; scene.add(l); roomLights.push(l); }

// ===== PLAYGROUND in the courtyard =====
const PG = new THREE.Vector3(-37, 0, -43);
const play = new THREE.Group(); play.position.copy(PG); scene.add(play);
const P_ = (geo, mat, x, y, z, rx = 0, ry = 0, rz = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz); m.castShadow = m.receiveShadow = true; play.add(m); return m; };
const rubber = new THREE.MeshStandardMaterial({ color: 0xc98d62, roughness: 1 }), rubber2 = new THREE.MeshStandardMaterial({ color: 0x86b096, roughness: 1 });
const timber = new THREE.MeshStandardMaterial({ color: 0xbd8f5e, roughness: 0.8 }), roofC = new THREE.MeshStandardMaterial({ color: 0x5c8fa6, roughness: 0.6 });
const sand = new THREE.MeshStandardMaterial({ color: 0xe6d3a8, roughness: 1 });
{ const r = P_(new THREE.CircleGeometry(11, 48), rubber, 0, 0.09, 0, -Math.PI / 2); r.castShadow = false;
  const r2 = P_(new THREE.RingGeometry(6, 8, 48), rubber2, 0, 0.1, 0, -Math.PI / 2); r2.castShadow = false; }
for (const [tx, tz, h] of [[-3, -1.5, 1.8], [2.2, -2.5, 2.4]]) {          // two towers + roofs
  for (const [dx, dz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) P_(new THREE.BoxGeometry(0.16, h + 2.4, 0.16), timber, tx + dx, (h + 2.4) / 2, tz + dz);
  P_(new THREE.BoxGeometry(2.2, 0.15, 2.2), timber, tx, h, tz);
  for (const [dx, dz, w, d] of [[0, -1, 2.2, 0.08], [0, 1, 2.2, 0.08], [-1, 0, 0.08, 2.2]]) P_(new THREE.BoxGeometry(w, 0.9, d), timber, tx + dx, h + 0.45, tz + dz);
  P_(new THREE.ConeGeometry(1.75, 1.9, 4), roofC, tx, h + 2.4 + 0.95, tz, 0, Math.PI / 4);
}
P_(new THREE.BoxGeometry(3.2, 0.12, 1.1), timber, -0.4, 2.1, -2.0, 0, 0.2, 0.12);                   // bridge
P_(new THREE.BoxGeometry(0.9, 0.06, 4.2), new THREE.MeshStandardMaterial({ color: 0xdfe4e6, roughness: 0.2, metalness: 0.8 }), 2.2, 1.25, 0.9, 0.55, 0, 0); // slide
P_(new THREE.BoxGeometry(0.9, 0.06, 0.7), timber, -3, 0.9, 0.2, -0.9, 0, 0);                      // ramp
for (const s of [-1, 1]) { P_(new THREE.CylinderGeometry(0.08, 0.08, 3.1, 8), timber, 6 + s * 1.9, 1.45, 3.4, 0.28, 0, 0); P_(new THREE.CylinderGeometry(0.08, 0.08, 3.1, 8), timber, 6 + s * 1.9, 1.45, 4.9, -0.28, 0, 0); }
P_(new THREE.CylinderGeometry(0.07, 0.07, 4.0, 8), timber, 6, 2.9, 4.15, 0, 0, Math.PI / 2);         // swing bar
for (const x of [5.2, 6.8]) { for (const dz of [-0.22, 0.22]) P_(new THREE.CylinderGeometry(0.012, 0.012, 2.2, 4), metal, x, 1.8, 4.15 + dz);
  P_(new THREE.BoxGeometry(0.5, 0.05, 0.5), black, x, 0.7, 4.15); }
P_(new THREE.BoxGeometry(4, 0.3, 0.2), timber, -5.5, 0.15, 5.0); P_(new THREE.BoxGeometry(4, 0.3, 0.2), timber, -5.5, 0.15, 8.0);   // sandbox
P_(new THREE.BoxGeometry(0.2, 0.3, 3), timber, -7.5, 0.15, 6.5); P_(new THREE.BoxGeometry(0.2, 0.3, 3), timber, -3.5, 0.15, 6.5);
{ const sd = P_(new THREE.PlaneGeometry(3.8, 2.8), sand, -5.5, 0.12, 6.5, -Math.PI / 2); sd.castShadow = false; }
for (const a of [0.4, 1.4, 2.6, 3.7, 5.0]) { const x = Math.cos(a) * 9.8, z = Math.sin(a) * 9.8;
  P_(new THREE.BoxGeometry(1.8, 0.08, 0.5), walnut, x, 0.45, z, 0, -a + Math.PI / 2); P_(new THREE.BoxGeometry(1.8, 0.4, 0.08), walnut, x + Math.cos(a) * 0.25, 0.65, z + Math.sin(a) * 0.25, 0, -a + Math.PI / 2); }
''' + s[b:]

# ---- 4. courtyard trees avoid playground ----
rep('for (let n = 0; n < 60; n++) put(-62 + rnd() * 48, -64 + rnd() * 50, 0.8 + rnd() * 0.5);',
    'for (let n = 0; n < 140 && i < 400; n++) { const x = -64 + rnd() * 52, z = -66 + rnd() * 54; if (Math.hypot(x - PG.x, z - PG.z) < 13) continue; put(x, z, 0.8 + rnd() * 0.5); }')

# ---- 5. camera path ----
a = s.index('const KEYS = [')
b = s.index('];', a) + 2
s = s[:a] + r'''const E = Y0 + 1.6;
const KEYS = [
  { t: 0,    p: V(230, 120, 280),  l: V(-30, 28, -20) },
  { t: 3.5,  p: V(140, 88, 185),   l: V(-14, 36, -6) },
  { t: 7,    p: V(68, 64, 104),    l: V(0, 52, 4) },
  { t: 10,   p: V(30, 57.5, 44),   l: V(0, 54.6, 9) },
  { t: 12.5, p: V(6, E + 0.1, 21),   l: V(0, E - 0.1, 9) },
  { t: 14.5, p: V(0, E, 13.4),       l: V(0, E - 0.15, 4) },
  { t: 17,   p: V(0, E, 7.8),        l: V(-0.5, E - 0.3, 1) },
  { t: 19.5, p: V(-1.2, E, 6.4),     l: V(4, E - 0.5, 3.2) },
  { t: 22,   p: V(4.6, E, 6.6),      l: V(10, E - 0.4, 3) },
  { t: 24.5, p: V(7.6, E, 7.7),      l: V(10.5, E - 0.7, 1.5) },
  { t: 27,   p: V(5.2, E, 7.8),      l: V(-4, E - 0.3, 7.2) },
  { t: 29.5, p: V(-4.6, E, 7.4),     l: V(-10, E - 0.4, 6.6) },
  { t: 32,   p: V(-7.4, E, 7.6),     l: V(-11, E - 0.7, 3.8) },
  { t: 34.5, p: V(-8.7, E, 2.6),     l: V(-8.7, E - 0.2, -3) },
  { t: 37,   p: V(-8.2, E, -1.8),    l: V(-5, E - 0.4, -5) },
  { t: 39.5, p: V(-7.7, E, -4.9),    l: V(-7.7, E - 0.3, -20) },
  { t: 42,   p: V(-7.7, E - 0.3, -12.5), l: V(-16, E - 16, -35) },
  { t: 45,   p: V(-20, 20, -25),     l: V(-36, 2, -42) },
  { t: 48,   p: V(-26, 4.5, -32),    l: V(-37, 1.5, -43) },
  { t: 51,   p: V(-46, 4.2, -33),    l: V(-36, 1.5, -44) },
  { t: 54.5, p: V(-62, 45, -8),      l: V(-30, 15, -40) },
  { t: 58,   p: V(40, 115, 90),      l: V(-15, 25, -25) },
  { t: 62,   p: V(210, 150, 265),    l: V(-25, 25, -25) },
];''' + s[b:]
rep('const DUR = 26;', 'const DUR = 62;')

# ---- 6. setTime ----
rep('const n = ss(20.5, 24.5, t);                         // night factor', 'const n = ss(52, 58.5, t);                           // night factor')
rep("roomLights.forEach((l, i) => l.intensity = lerp(i === 0 ? 2.5 : 1.2, i === 0 ? 14 : 7, n));", "roomLights.forEach(l => l.intensity = 4.5 * l.userData.k);\n  bathWin.position.x = -7.7 + 5.2 * ss(38.6, 41, t);")
rep('camera.fov = lerp(40, 58, ss(12.5, 16, t)); camera.updateProjectionMatrix();',
    'camera.fov = lerp(40, 58, ss(12.5, 16, t)) - 16 * ss(40, 44, t); camera.updateProjectionMatrix();\n  if (window.__cap) window.__cap(t);')

# ---- 7. UI: scroll-driven ----
rep('''<div id="ui"><button id="play">▶</button><input id="scrub" type="range" min="0" max="26" step="0.01" value="0"><span id="tl">0.00 с</span></div>''',
    '''<div id="spacer"></div>
<div id="brand">ATLANT UNIQUE<small>Астана · 3D-тур · демо</small></div>
<div id="cap"></div>
<div id="hint">Листайте вниз</div>
<div id="bar"><i></i></div>''')
rep('''  #ui { position: fixed; left: 16px; right: 16px; bottom: 14px; display: flex; gap: 12px; align-items: center;
        color: #e9e1d3; font-size: 13px; background: rgba(10,12,18,.55); padding: 8px 12px; border-radius: 10px; }
  #ui input { flex: 1; }
  #ui button { background: #b08d57; color: #111; border: 0; border-radius: 6px; padding: 5px 12px; cursor: pointer; }
  body.render #ui { display: none; }''',
    '''  html, body { overflow-y: auto; overflow-x: hidden; scrollbar-width: none; }
  body::-webkit-scrollbar { display: none; }
  canvas { position: fixed; inset: 0; }
  #spacer { height: 9000px; }
  #brand, #cap, #hint, #bar { position: fixed; color: #fff; pointer-events: none; text-shadow: 0 1px 12px rgba(0,0,0,.45); }
  #brand { left: 40px; top: 34px; font: 600 15px/1 Georgia, serif; letter-spacing: .32em; }
  #brand small { display: block; margin-top: 9px; font: 500 11px/1 system-ui, sans-serif; letter-spacing: .22em; opacity: .75; text-transform: uppercase; }
  #cap { left: 40px; bottom: 44px; font: 400 44px/1 Georgia, serif; letter-spacing: .04em; opacity: 0; }
  #cap small { display: block; margin-top: 12px; font: 500 12px/1 system-ui, sans-serif; letter-spacing: .26em; text-transform: uppercase; color: #e3cfa6; }
  #hint { left: 50%; bottom: 34px; transform: translateX(-50%); font: 500 11px/1 system-ui, sans-serif; letter-spacing: .3em; text-transform: uppercase; opacity: .8; }
  #bar { right: 26px; top: 50%; width: 2px; height: 180px; margin-top: -90px; background: rgba(255,255,255,.25); }
  #bar i { position: absolute; left: 0; top: 0; width: 2px; height: 0; background: #e3cfa6; }
  body.render #brand, body.render #cap, body.render #hint, body.render #bar, body.still #hint { display: none; }''')

a = s.index('} else {\n  const scrub')
b = s.index('</script>', a)
s = s[:a] + r'''} else {
  const CAPS = [[5.8, 11.6, '17 этаж', 'выберите этаж'], [15.6, 21.2, 'Гостиная', 'панорамные окна'], [22.2, 26.6, 'Кухня', 'остров из камня'],
                [29.6, 34.2, 'Спальня', 'вид на город'], [35.4, 40.4, 'Ванная', 'отдельно стоящая ванна'], [45.5, 52.5, 'Детская площадка', 'закрытый двор'], [57.5, 63, 'Atlant Unique', 'BI Group · Астана']];
  const capEl = document.getElementById('cap'), hint = document.getElementById('hint'), bar = document.querySelector('#bar i');
  let curCap = -1;
  window.__cap = t => {
    const i = CAPS.findIndex(c => t >= c[0] && t <= c[1]);
    if (i !== curCap && i >= 0) capEl.innerHTML = CAPS[i][2] + '<small>' + CAPS[i][3] + '</small>';
    curCap = i >= 0 ? i : curCap;
    capEl.style.opacity = i >= 0 ? Math.min(ss(CAPS[i][0], CAPS[i][0] + 0.8, t), 1 - ss(CAPS[i][1] - 0.8, CAPS[i][1], t)) : 0;
    hint.style.opacity = 0.8 * (1 - ss(0.2, 1.5, t)); bar.style.height = (t / DUR * 100) + '%';
  };
  const STILL = P.has('t');
  if (STILL) document.body.classList.add('still');
  const spacer = document.getElementById('spacer');
  const size = () => { renderer.setSize(innerWidth, innerHeight); composer.setSize(innerWidth, innerHeight); camera.aspect = innerWidth / innerHeight; spacer.style.height = (DUR * 140 + innerHeight) + 'px'; };
  addEventListener('resize', size); size();
  let last = performance.now();
  (function loop(now) {
    const dt = Math.min(0.1, (now - last) / 1000); last = now;
    if (!STILL) { const max = document.documentElement.scrollHeight - innerHeight; const target = max > 0 ? scrollY / max * DUR : 0; T += (target - T) * (1 - Math.exp(-dt * 3.2)); }
    setTime(T); composer.render();
    requestAnimationFrame(loop);
  })(last);
}
''' + s[b:]
open(f, 'w', encoding='utf-8').write(s)
print('patched')
