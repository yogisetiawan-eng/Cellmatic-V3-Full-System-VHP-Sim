// Sliceable 3D view of the CCS10 chamber: H2O2 concentration or air speed on
// three movable cut planes, with the ports and the added fans drawn in place.
import * as THREE from './lib/three.module.min.js';
import {OrbitControls} from './lib/OrbitControls.js';

const DATA = 'data/';
const S = 0.001;                      // millimetres -> scene units (metres)

// ---------------------------------------------------------------- colour maps
function magma(t) {                   // ppm: black -> purple -> orange -> cream
  const c = [[0,0,4],[40,11,84],[101,21,110],[159,42,99],[212,72,66],
             [245,125,21],[252,193,57],[252,253,191]];
  const x = Math.max(0, Math.min(0.999, t)) * (c.length - 1), i = Math.floor(x), f = x - i;
  return [0,1,2].map(k => c[i][k] + (c[i+1][k] - c[i][k]) * f);
}
function viridis(t) {                 // air speed
  const c = [[68,1,84],[59,82,139],[33,145,140],[94,201,98],[253,231,37]];
  const x = Math.max(0, Math.min(0.999, t)) * (c.length - 1), i = Math.floor(x), f = x - i;
  return [0,1,2].map(k => c[i][k] + (c[i+1][k] - c[i][k]) * f);
}
const SOLID = [205, 208, 212];        // anything that is not air
const UNIT_COLOUR = [0xe8590c, 0x7048e8, 0x0b7285];   // Puroxia 1, 2, 3
const hex = c => '#' + c.toString(16).padStart(6, '0');

// Which way a port faces: the chamber wall it sits on.
function outward(p, lo, hi) {
  const d = [[p[0] - lo[0], [-1, 0, 0]], [hi[0] - p[0], [1, 0, 0]],
             [p[1] - lo[1], [0, -1, 0]], [hi[1] - p[1], [0, 1, 0]],
             [p[2] - lo[2], [0, 0, -1]], [hi[2] - p[2], [0, 0, 1]]];
  d.sort((a, b) => a[0] - b[0]);
  return d[0][1];
}

function makeLabel(text, colour) {
  const pad = 8, f = 44;
  const c = document.createElement('canvas'), g = c.getContext('2d');
  g.font = `600 ${f}px -apple-system,Segoe UI,Roboto,sans-serif`;
  c.width = Math.ceil(g.measureText(text).width) + pad * 2;
  c.height = f + pad * 2;
  const h = c.getContext('2d');
  h.font = `600 ${f}px -apple-system,Segoe UI,Roboto,sans-serif`;
  h.fillStyle = 'rgba(255,255,255,.86)';
  h.strokeStyle = colour; h.lineWidth = 2;
  h.beginPath(); h.roundRect(1, 1, c.width - 2, c.height - 2, 8); h.fill(); h.stroke();
  h.fillStyle = colour; h.textBaseline = 'middle';
  h.fillText(text, pad, c.height / 2 + 2);
  const t = new THREE.CanvasTexture(c);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({map: t, depthTest: false, transparent: true}));
  s.scale.set(c.width / 1000 * 1.05, c.height / 1000 * 1.05, 1);
  s.renderOrder = 10;
  return s;
}

class Viewer {
  constructor(host) {
    this.host = host;
    this.cache = new Map();
    this.field = 'ppm';
    this.show = {x: true, y: true, z: true};
    this.showFans = true;
    this.showLabels = true;
    this.build();
  }

  async start() {
    this.meta = await (await fetch(DATA + 'grid.json')).json();
    const [nx, ny, nz] = this.meta.N;
    this.air = new Uint8Array(await (await fetch(DATA + 'air.bin')).arrayBuffer());
    this.lo = this.meta.LO; this.P = this.meta.P;
    this.hi = [this.lo[0] + nx * this.P, this.lo[1] + ny * this.P, this.lo[2] + nz * this.P];
    this.idx = [Math.round(nx * 0.35), Math.round(ny * 0.5), Math.round(nz * 0.55)];
    this.scene3d();
    this.controlsUI();
    await this.setCase(this.meta.cases.at(-1).case);
    this.animate();
  }

  // ------------------------------------------------------------- DOM scaffold
  build() {
    this.host.innerHTML = `
      <div class="v3-bar v3-cases"></div>
      <div class="v3-stage"><canvas></canvas>
        <div class="v3-legend"></div>
        <div class="v3-hint">drag to turn &middot; scroll to zoom &middot; right-drag to pan</div>
      </div>
      <div class="v3-bar v3-tools">
        <span class="v3-group v3-field">
          <button data-f="ppm" class="on">H&#8322;O&#8322; ppm</button><button data-f="spd">air speed</button>
        </span>
        <span class="v3-group v3-sliders"></span>
        <span class="v3-group">
          <label><input type="checkbox" class="v3-fans" checked> fans, ports &amp; Puroxia</label>
          <label><input type="checkbox" class="v3-labels" checked> labels</label>
          <button class="v3-reset">reset view</button>
        </span>
      </div>
      <p class="v3-note"></p>`;
    this.canvas = this.host.querySelector('canvas');
  }

  controlsUI() {
    const cas = this.host.querySelector('.v3-cases');
    cas.innerHTML = this.meta.cases.map(c =>
      `<button data-c="${c.case}" title="${c.note.replace(/"/g, '&quot;')}">${c.label.replace('Experiment ', 'Exp ')}</button>`).join('');
    cas.onclick = e => { if (e.target.dataset.c) this.setCase(e.target.dataset.c); };

    const sl = this.host.querySelector('.v3-sliders');
    sl.innerHTML = ['x', 'y', 'z'].map((a, i) =>
      `<label class="v3-sl"><input type="checkbox" data-s="${a}" checked>
         <span>${a}</span>
         <input type="range" data-r="${a}" min="0" max="${this.meta.N[i] - 1}" value="${this.idx[i]}">
         <output data-o="${a}"></output></label>`).join('');
    sl.oninput = e => {
      const t = e.target;
      if (t.dataset.r) { this.idx['xyz'.indexOf(t.dataset.r)] = +t.value; this.refresh(); }
      if (t.dataset.s) { this.show[t.dataset.s] = t.checked; this.refresh(); }
    };
    this.host.querySelector('.v3-field').onclick = e => {
      if (!e.target.dataset.f) return;
      this.field = e.target.dataset.f;
      this.host.querySelectorAll('.v3-field button')
        .forEach(b => b.classList.toggle('on', b.dataset.f === this.field));
      this.setCase(this.case);
    };
    this.host.querySelector('.v3-fans').onchange = e => {
      this.showFans = e.target.checked; this.fanGroup.visible = this.showFans;
    };
    this.host.querySelector('.v3-labels').onchange = e => {
      this.showLabels = e.target.checked;
      this.labelGroup.visible = this.showLabels;
      this.fanGroup.traverse(o => { if (o.isSprite) o.visible = this.showLabels; });
    };
    this.host.querySelector('.v3-reset').onclick = () => this.resetView();
  }

  // ------------------------------------------------------------- three.js set-up
  scene3d() {
    const r = this.renderer = new THREE.WebGLRenderer({canvas: this.canvas, antialias: true});
    r.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0xf4f7fa);
    this.camera = new THREE.PerspectiveCamera(42, 2, 0.05, 60);
    this.camera.up.set(0, 0, 1);
    this.ctrl = new OrbitControls(this.camera, this.canvas);
    this.ctrl.enableDamping = true;
    this.mid = [0, 1, 2].map(i => (this.lo[i] + this.hi[i]) / 2 * S);
    this.ctrl.target.set(...this.mid);
    this.resetView();

    // chamber outline and cabinet partitions
    const g = new THREE.Group();
    const span = [0, 1, 2].map(i => (this.hi[i] - this.lo[i]) * S);
    const box = new THREE.LineSegments(
      new THREE.EdgesGeometry(new THREE.BoxGeometry(...span)),
      new THREE.LineBasicMaterial({color: 0x9aa7b4}));
    box.position.set(...this.mid);
    g.add(box);
    for (const y of [520, 1600, 2660]) {
      const pts = [[this.lo[0], y, this.lo[2]], [this.hi[0], y, this.lo[2]],
                   [this.hi[0], y, this.hi[2]], [this.lo[0], y, this.hi[2]],
                   [this.lo[0], y, this.lo[2]]].map(p => new THREE.Vector3(...p.map(v => v * S)));
      g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts),
                           new THREE.LineDashedMaterial({color: 0xc3ccd6})));
    }
    this.labelGroup = new THREE.Group();
    this.scene.add(this.labelGroup);
    // named enclosures
    for (const [name, b] of Object.entries(this.meta.boxes)) {
      const sz = [b[3] - b[0], b[4] - b[1], b[5] - b[2]].map(v => v * S);
      const e = new THREE.LineSegments(
        new THREE.EdgesGeometry(new THREE.BoxGeometry(...sz)),
        new THREE.LineBasicMaterial({color: 0x2f6fb5}));
      e.position.set((b[0] + b[3]) / 2 * S, (b[1] + b[4]) / 2 * S, (b[2] + b[5]) / 2 * S);
      g.add(e);
      const lab = makeLabel(name, '#1d4f87');
      lab.position.set((b[0] + b[3]) / 2 * S, (b[1] + b[4]) / 2 * S, b[5] * S + 0.07);
      this.labelGroup.add(lab);
    }
    this.scene.add(g);

    this.fanGroup = new THREE.Group();
    this.scene.add(this.fanGroup);
    this.planes = {};
    for (const a of 'xyz') {
      const m = new THREE.Mesh(new THREE.BufferGeometry(),
        new THREE.MeshBasicMaterial({side: THREE.DoubleSide}));
      this.planes[a] = m;
      this.scene.add(m);
    }
    addEventListener('resize', () => this.resize());
  }

  resetView() {
    const d = (this.hi[1] - this.lo[1]) * S + 0.6;
    this.camera.position.set(this.mid[0] - d * 0.58, this.mid[1] - d * 0.70, this.mid[2] + d * 0.46);
    this.ctrl.target.set(...this.mid);
    this.ctrl.update();
  }

  resize() {
    const w = this.canvas.clientWidth, h = this.canvas.clientHeight;
    if (!w || !h) return;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }

  animate() {
    const loop = () => {
      requestAnimationFrame(loop);
      this.resize();
      this.ctrl.update();
      this.renderer.render(this.scene, this.camera);
    };
    loop();
  }

  // ------------------------------------------------------------- data + planes
  async volume(cs, field) {
    const key = cs + '_' + field;
    if (!this.cache.has(key))
      this.cache.set(key, new Uint8Array(
        await (await fetch(`${DATA}${cs}_${field}.bin`)).arrayBuffer()));
    return this.cache.get(key);
  }

  async setCase(cs) {
    this.case = cs;
    this.host.querySelectorAll('.v3-cases button')
      .forEach(b => b.classList.toggle('on', b.dataset.c === cs));
    this.vol = await this.volume(cs, this.field);
    this.drawFans();
    this.legend();
    this.refresh();
    const c = this.meta.cases.find(c => c.case === cs);
    this.host.querySelector('.v3-note').textContent = `${c.label} — ${c.note}.`;
  }

  texture(axis) {
    const [nx, ny, nz] = this.meta.N;
    const i = this.idx['xyz'.indexOf(axis)];
    const [W, H] = axis === 'x' ? [ny, nz] : axis === 'y' ? [nx, nz] : [nx, ny];
    const px = new Uint8Array(W * H * 4);
    const at = (a, b, c) => a + b * nx + c * nx * ny;     // i fastest
    const ppm = this.field === 'ppm';
    for (let v = 0; v < H; v++) for (let u = 0; u < W; u++) {
      const n = axis === 'x' ? at(i, u, v) : axis === 'y' ? at(u, i, v) : at(u, v, i);
      const o = (v * W + u) * 4;
      let col;
      if (this.air[n] < 32) col = SOLID;                  // mostly solid cell
      else {
        const t = this.vol[n] / 255;
        col = ppm ? magma(t) : viridis(t);
        if (ppm) {                                        // mark the 300 ppm line
          const p = t * this.meta.ppmMax;
          if (Math.abs(p - 300) < 9) col = [120, 230, 255];
        }
      }
      px[o] = col[0]; px[o + 1] = col[1]; px[o + 2] = col[2]; px[o + 3] = 255;
    }
    const t = new THREE.DataTexture(px, W, H);
    t.magFilter = THREE.LinearFilter;
    t.minFilter = THREE.LinearFilter;
    t.needsUpdate = true;
    return t;
  }

  refresh() {
    const L = this.lo.map(v => v * S), Hh = this.hi.map(v => v * S), P = this.P * S;
    for (const a of 'xyz') {
      const m = this.planes[a];
      m.visible = this.show[a];
      this.host.querySelector(`output[data-o="${a}"]`).textContent =
        Math.round(this.lo['xyz'.indexOf(a)] + (this.idx['xyz'.indexOf(a)] + 0.5) * this.P) + ' mm';
      if (!m.visible) continue;
      const at = L['xyz'.indexOf(a)] + (this.idx['xyz'.indexOf(a)] + 0.5) * P;
      let c;
      if (a === 'x') c = [[at, L[1], L[2]], [at, Hh[1], L[2]], [at, Hh[1], Hh[2]], [at, L[1], Hh[2]]];
      else if (a === 'y') c = [[L[0], at, L[2]], [Hh[0], at, L[2]], [Hh[0], at, Hh[2]], [L[0], at, Hh[2]]];
      else c = [[L[0], L[1], at], [Hh[0], L[1], at], [Hh[0], Hh[1], at], [L[0], Hh[1], at]];
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(c.flat(), 3));
      g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2));
      g.setIndex([0, 1, 2, 0, 2, 3]);
      m.geometry.dispose();
      m.geometry = g;
      if (m.material.map) m.material.map.dispose();
      m.material.map = this.texture(a);
      m.material.needsUpdate = true;
    }
  }

  // ------------------------------------------------------------- fans, ports, units
  drawFans() {
    this.fanGroup.clear();
    const c = this.meta.cases.find(c => c.case === this.case);
    const used = new Map();
    c.units.forEach((u, i) => {
      used.set(u.supply, {role: 'supply', unit: i});
      used.set(u['return'], {role: 'return', unit: i});
    });
    for (const [name, p] of Object.entries(this.meta.ports)) {
      const r = used.get(name);
      const col = r ? UNIT_COLOUR[r.unit] : 0x9aa7b4;
      const s = new THREE.Mesh(new THREE.SphereGeometry(r ? 0.038 : 0.022, 16, 12),
                               new THREE.MeshBasicMaterial({color: col}));
      s.position.set(p[0] * S, p[1] * S, p[2] * S);
      this.fanGroup.add(s);
      if (r) {
        const lab = makeLabel(`${r.role === 'supply' ? 'IN' : 'OUT'} ${name}`, hex(col));
        lab.position.set(p[0] * S, p[1] * S, p[2] * S + 0.085);
        this.fanGroup.add(lab);
      }
    }
    (c.units || []).forEach((u, i) => this.drawUnit(u, i));
    for (const f of c.fans || []) {
      if (!f.cells) continue;                       // a zone that caught no air cell
      const o = new THREE.Vector3(...f.centre.map(v => v * S));
      const d = new THREE.Vector3(...f.dir).normalize();
      const len = f.size === '150 mm' ? 0.34 : 0.2;
      const arrow = new THREE.ArrowHelper(d, o.clone().addScaledVector(d, -len / 2), len,
                                          0x12a150, len * 0.34, len * 0.26);
      this.fanGroup.add(arrow);
      const r = f.size === '150 mm' ? 0.075 : 0.03;
      const disc = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.012, 20),
                                  new THREE.MeshBasicMaterial({color: 0x12a150}));
      disc.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d);
      disc.position.copy(o).addScaledVector(d, -len / 2);
      this.fanGroup.add(disc);
      const lab = makeLabel(f.label, '#0a6b35');
      lab.position.copy(o).add(new THREE.Vector3(0, 0, r + 0.07));
      this.fanGroup.add(lab);
    }
    this.fanGroup.visible = this.showFans;
    this.fanGroup.traverse(o => { if (o.isSprite) o.visible = this.showLabels; });
  }

  // One Puroxia: its cabinet, the supply hose into its IN port and the return
  // hose out of its OUT port. The cabinet's own place on the floor is indicative;
  // only the two ports it is connected to are part of the simulation.
  drawUnit(u, i) {
    const col = UNIT_COLOUR[i];
    const pin = this.meta.ports[u.supply].map(v => v * S);
    const pout = this.meta.ports[u['return']].map(v => v * S);
    const nin = outward(pin, this.lo.map(v => v * S), this.hi.map(v => v * S));
    const nout = outward(pout, this.lo.map(v => v * S), this.hi.map(v => v * S));

    // the unit stands on the floor just outside the wall its supply port is on
    const side = (i % 2 ? 1 : -1) * 0.34;
    const stand = [0, 1, 2].map(k => pin[k] + nin[k] * 0.6 + (k === 2 ? 0 : side * Math.abs(nin[1 - k] || 0)));
    stand[2] = this.lo[2] * S + 0.3;
    const body = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.34, 0.6),
                                new THREE.MeshBasicMaterial({color: col, transparent: true,
                                                             opacity: 0.55}));
    body.position.set(...stand);
    this.fanGroup.add(body);
    this.fanGroup.add(new THREE.LineSegments(
      new THREE.EdgesGeometry(body.geometry), new THREE.LineBasicMaterial({color: col}))
      .translateX(stand[0]).translateY(stand[1]).translateZ(stand[2]));
    const lab = makeLabel(`Puroxia ${i + 1}`, hex(col));
    lab.position.set(stand[0], stand[1], stand[2] + 0.42);
    this.fanGroup.add(lab);

    const top = [stand[0], stand[1], stand[2] + 0.3];
    this.hose(top, pin, nin, col, true);     // supply: unit -> chamber
    this.hose(top, pout, nout, col, false);  // return: chamber -> unit
  }

  // A hose from the unit to a port, bending to meet the wall square on, with an
  // arrow at its middle for the direction the vapour travels.
  hose(from, port, n, col, into) {
    const off = [0, 1, 2].map(k => port[k] + n[k] * 0.3);
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(...from),
      new THREE.Vector3(...[0, 1, 2].map(k => (from[k] + off[k]) / 2 + n[k] * 0.12)),
      new THREE.Vector3(...off),
      new THREE.Vector3(...port)]);
    this.fanGroup.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 40, 0.019, 10, false),
                                     new THREE.MeshBasicMaterial({color: col})));
    const t = 0.55;
    const at = curve.getPoint(t);
    const dir = curve.getTangent(t).normalize();
    if (!into) dir.negate();
    this.fanGroup.add(new THREE.ArrowHelper(dir, at.clone().addScaledVector(dir, -0.09),
                                            0.18, col, 0.09, 0.07));
  }

  legend() {
    const ppm = this.field === 'ppm';
    const stops = [];
    for (let i = 0; i <= 10; i++) {
      const c = ppm ? magma(i / 10) : viridis(i / 10);
      stops.push(`rgb(${c.map(Math.round).join(',')}) ${i * 10}%`);
    }
    const lo = ppm ? '0' : '1 mm/s', hi = ppm ? this.meta.ppmMax + ' ppm' : '1 m/s';
    this.host.querySelector('.v3-legend').innerHTML =
      `<div class="v3-ramp" style="background:linear-gradient(to top,${stops.join(',')})"></div>
       <div class="v3-ticks"><span>${hi}</span><span>${lo}</span></div>
       ${ppm ? '<div class="v3-key"><i style="background:#78e6ff"></i>300 ppm</div>' : ''}
       <div class="v3-key"><i style="background:rgb(205,208,212)"></i>solid</div>`;
  }
}

for (const host of document.querySelectorAll('.viewer3d')) new Viewer(host).start();
