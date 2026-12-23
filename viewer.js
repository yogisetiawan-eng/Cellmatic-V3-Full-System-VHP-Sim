// The CCS10 chamber in 3D: H2O2 concentration or air speed, as a solid block of
// air with a corner cut away, as three flat cuts, or as only the places that
// miss 300 ppm. Ports, Puroxia units and fans are drawn where they sit.
//
// Kept light on purpose: three.js and the data are only fetched when the viewer
// comes near the screen (or a "see in 3D" button is pressed), the volumes are
// gzipped and unpacked here, and the scene is only redrawn when something moves.
let THREE, OrbitControls;
async function loadThree() {
  if (!THREE) {
    const [t, o] = await Promise.all([import('./lib/three.module.min.js'),
                                      import('./lib/OrbitControls.js')]);
    THREE = t; OrbitControls = o.OrbitControls;
  }
}

// A uint8 volume; files ending .gz are gzipped and unpacked in the browser.
async function fetchBytes(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  let b = new Uint8Array(await r.arrayBuffer());
  if (b[0] === 0x1f && b[1] === 0x8b)           // not already unpacked by the server
    b = new Uint8Array(await new Response(
      new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  return b;
}

const DATA = 'data/';
// The page loads this module with ?v=<hash>; reuse it so the data files are
// never served from a stale cache either.
const VER = (new URL(import.meta.url)).searchParams.get('v');
const bust = u => VER ? `${u}?v=${VER}` : u;
const S = 0.001;                                   // millimetres -> scene metres
const UNIT_COLOUR = [0xe8590c, 0x7048e8, 0x0b7285, 0xc2255c];   // Puroxia 1, 2, 3, 4
const unitColour = i => UNIT_COLOUR[i % UNIT_COLOUR.length];
const ADDED = 0x12a150;                            // a fan the proposal adds
const EXISTING = 0x1f5fa8;                         // a fan the machine already has
const hex = c => '#' + c.toString(16).padStart(6, '0');

// H2O2: six steps, red below the 300 ppm requirement, green above it.
const PPM_BANDS = [
  [0, 100, [127, 29, 29], 'under 100'],
  [100, 200, [198, 40, 40], '100-200'],
  [200, 300, [239, 108, 0], '200-300'],
  [300, 400, [156, 204, 101], '300-400'],
  [400, 500, [67, 160, 71], '400-500'],
  [500, 1e9, [27, 94, 32], 'over 500'],
];
const SPEED_BANDS = [
  [0, 3, [49, 54, 149], 'under 3'],
  [3, 10, [69, 117, 180], '3-10'],
  [10, 30, [116, 173, 209], '10-30'],
  [30, 100, [254, 224, 144], '30-100'],
  [100, 300, [244, 109, 67], '100-300'],
  [300, 1e9, [165, 0, 38], 'over 300'],
];
const SOLID = [205, 208, 212];

// The areas drawn on the chart beside the view, with their colours.
const CHART_REGIONS = {
  in_IMAGER: ['Imager', '#7048e8'], in_RX: ['IS RX', '#1d4ed8'], in_FLO: ['IS FLO', '#0891b2'],
  in_MW1: ['MW1', '#16a34a'], in_MW2: ['MW2', '#65a30d'],
  recess_cab1: ['Side chamber', '#e8590c'], open_all: ['Open chamber', '#334155'],
};

// The six faces of a cell: outward normal, then its four corners as 0/1 offsets.
const FACES = [
  [[1, 0, 0], [[1, 0, 0], [1, 1, 0], [1, 1, 1], [1, 0, 1]]],
  [[-1, 0, 0], [[0, 0, 0], [0, 0, 1], [0, 1, 1], [0, 1, 0]]],
  [[0, 1, 0], [[0, 1, 0], [0, 1, 1], [1, 1, 1], [1, 1, 0]]],
  [[0, -1, 0], [[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]]],
  [[0, 0, 1], [[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]]],
  [[0, 0, -1], [[0, 0, 0], [0, 1, 0], [1, 1, 0], [1, 0, 0]]],
];

function bandColour(bands, v) {
  for (const b of bands) if (v < b[1]) return b[2];
  return bands[bands.length - 1][2];
}

// A continuous H2O2 ramp, so the rise through the cycle is visible instead of
// jumping between six blocks.  Reds and ambers below the 300 ppm requirement,
// greens above it, with a deliberate step at 300 so the threshold still reads.
const PPM_RAMP = [
  [0, [60, 10, 10]], [60, [140, 24, 24]], [150, [200, 48, 36]],
  [230, [238, 118, 24]], [299, [250, 196, 60]],
  [300, [190, 246, 205]], [380, [120, 220, 150]], [480, [64, 180, 100]],
  [620, [28, 140, 70]], [800, [14, 90, 46]],
];
function rampColour(stops, v) {
  if (v <= stops[0][0]) return stops[0][1];
  for (let i = 1; i < stops.length; i++) {
    if (v <= stops[i][0]) {
      const [a, ca] = stops[i - 1], [b, cb] = stops[i];
      const f = b === a ? 1 : (v - a) / (b - a);
      return [0, 1, 2].map(k => Math.round(ca[k] + (cb[k] - ca[k]) * f));
    }
  }
  return stops[stops.length - 1][1];
}
let SMOOTH = true;          // continuous ramp, or the old pass/fail blocks
function ppmColour(v) { return SMOOTH ? rampColour(PPM_RAMP, v) : bandColour(PPM_BANDS, v); }
function fieldColour(field, v) { return field === 'ppm' ? ppmColour(v) : bandColour(SPEED_BANDS, v); }

function makeLabel(text, colour) {
  const pad = 8, f = 44;
  const c = document.createElement('canvas'), g = c.getContext('2d');
  g.font = `600 ${f}px -apple-system,Segoe UI,Roboto,sans-serif`;
  c.width = Math.ceil(g.measureText(text).width) + pad * 2;
  c.height = f + pad * 2;
  const h = c.getContext('2d');
  h.font = `600 ${f}px -apple-system,Segoe UI,Roboto,sans-serif`;
  h.fillStyle = 'rgba(255,255,255,.88)';
  h.strokeStyle = colour; h.lineWidth = 2;
  h.beginPath(); h.roundRect(1, 1, c.width - 2, c.height - 2, 8); h.fill(); h.stroke();
  h.fillStyle = colour; h.textBaseline = 'middle';
  h.fillText(text, pad, c.height / 2 + 2);
  const s = new THREE.Sprite(new THREE.SpriteMaterial(
    {map: new THREE.CanvasTexture(c), depthTest: false, transparent: true}));
  s.scale.set(c.width / 1000 * 1.05, c.height / 1000 * 1.05, 1);
  s.renderOrder = 10;
  return s;
}

// Which way a port faces: the chamber wall it sits on.
function outward(p, lo, hi) {
  const d = [[p[0] - lo[0], [-1, 0, 0]], [hi[0] - p[0], [1, 0, 0]],
             [p[1] - lo[1], [0, -1, 0]], [hi[1] - p[1], [0, 1, 0]],
             [p[2] - lo[2], [0, 0, -1]], [hi[2] - p[2], [0, 0, 1]]];
  d.sort((a, b) => a[0] - b[0]);
  return d[0][1];
}

class Viewer {
  constructor(host) {
    this.host = host;
    this.cache = new Map();
    this.field = 'ppm';
    this.mode = 'cut';
    this.showFans = true;
    this.showLabels = true;
    this.dirty = true;
    this.timeIdx = -1;
    this.particlesOn = false;
    this.build();
  }

  // Bring the viewer up, on case `want` if given (else the last experiment).
  start(want) {
    if (this.booting) {
      if (want) { if (this.ready) this.setCase(want); else this.wanted = want; }
      return;
    }
    this.booting = true;
    this.wanted = want || null;
    this.host.querySelector('.v3-note').textContent = 'Loading the 3D view\u2026';
    this.boot().catch(e => {
      console.error(e);
      this.host.querySelector('.v3-note').textContent = 'The 3D view could not be loaded.';
    });
  }

  async boot() {
    const metaP = fetch(bust(DATA + 'grid.json')).then(r => r.json());
    const airP = fetchBytes(bust(DATA + 'air.bin.gz'));
    const [meta, air] = await Promise.all([metaP, airP, loadThree()]);
    this.meta = meta;
    // A page may ask for a short list of cases (the brief front page does).
    const only = (this.host.dataset.cases || '').split(',').map(s => s.trim()).filter(Boolean);
    if (only.length) {
      const keep = meta.cases.filter(c => only.includes(c.case));
      if (keep.length) meta.cases = only.map(k => keep.find(c => c.case === k)).filter(Boolean);
    }
    const rec = meta.cases.filter(c => /recommended/i.test(c.label || '')).at(-1);
    const first = this.wanted || (rec ? rec.case : meta.cases.at(-1).case);
    this.volume(first, this.field);                 // start the download now
    [this.nx, this.ny, this.nz] = this.meta.N;
    this.air = air;
    this.lo = this.meta.LO; this.P = this.meta.P;
    this.hi = [this.lo[0] + this.nx * this.P, this.lo[1] + this.ny * this.P,
               this.lo[2] + this.nz * this.P];
    this.idx = [Math.round(this.nx * 0.55), Math.round(this.ny * 0.45),
                Math.round(this.nz * 0.45)];
    this.prepare();
    this.scene3d();
    this.controlsUI();
    await this.setCase(first);
    this.animate();
    this.ready = true;
    if (this.wanted && this.wanted !== first) this.setCase(this.wanted);
  }

  // Done once: the air cells, their grid position, and which neighbours are air.
  prepare() {
    const {nx, ny, nz} = this, air = this.air;
    let count = 0;
    for (let n = 0; n < air.length; n++) if (air[n] >= 32) count++;
    const list = new Int32Array(count), ci = new Uint16Array(count),
          cj = new Uint16Array(count), ck = new Uint16Array(count),
          nb = new Uint8Array(count);
    const step = [1, -1, nx, -nx, nx * ny, -nx * ny];
    let a = 0;
    for (let k = 0, n = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++, n++) {
      if (air[n] < 32) continue;
      const inside = [i < nx - 1, i > 0, j < ny - 1, j > 0, k < nz - 1, k > 0];
      let m = 0;
      for (let d = 0; d < 6; d++) if (inside[d] && air[n + step[d]] >= 32) m |= 1 << d;
      list[a] = n; ci[a] = i; cj[a] = j; ck[a] = k; nb[a] = m; a++;
    }
    Object.assign(this, {airList: list, ci, cj, ck, nb, step,
                         kept: new Uint8Array(air.length)});
  }

  // Colour (and pass/fail) of each of the 256 stored levels, for the current field.
  lut() {
    const key = this.field;
    if (this._lutKey === key + (SMOOTH ? 's' : 'b')) return this._lut;
    const rgb = new Uint8Array(256 * 3), low = new Uint8Array(256);
    for (let q = 0; q < 256; q++) {
      const v = this.levelValue(q);
      rgb.set(fieldColour(this.field, v), q * 3);
      low[q] = v < 300 ? 1 : 0;
    }
    this._lutKey = key + (SMOOTH ? 's' : 'b');
    return (this._lut = {rgb, low});
  }

  build() {
    this.host.innerHTML = `
      <div class="v3-bar v3-cases"></div>
      <div class="v3-stage"><canvas></canvas>
        <div class="v3-legend"></div>
        <div class="v3-hint">drag to turn &middot; scroll to zoom &middot; right-drag to pan</div>
        <div class="v3-pf"><b>Red and amber fail</b> &mdash; under the 300&nbsp;ppm requirement. <b>Green passes.</b></div>
      </div>
      <div class="v3-bar v3-tools">
        <span class="v3-group v3-mode">
          <button data-m="cut" class="on">look inside</button><button data-m="slices">slice it</button><button data-m="fail">show me what fails</button>
        </span>
        <span class="v3-group v3-field">
          <button data-f="ppm" class="on">H&#8322;O&#8322;</button><button data-f="spd">air speed</button>
        </span>
        <span class="v3-group v3-parts" hidden>
          <label><input type="checkbox" class="v3-particles"> show the air moving</label>
        </span>
        <span class="v3-group">
          <label><input type="checkbox" class="v3-smooth" checked> smooth colour</label>
        </span>
      </div>
      <div class="v3-bar v3-tools v3-timebar" hidden>
        <span class="v3-group">
          <button class="v3-play">&#9654; play the cycle</button>
          <input type="range" class="v3-time" min="0" max="0" value="0" style="width:220px">
          <output class="v3-tout"></output>
        </span>
      </div>
      <div class="v3-chart" hidden></div>
      <div class="v3-bar v3-tools">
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
    this.show = {x: true, y: true, z: true};
    sl.oninput = e => {
      const t = e.target;
      if (t.dataset.r) this.idx['xyz'.indexOf(t.dataset.r)] = +t.value;
      if (t.dataset.s) this.show[t.dataset.s] = t.checked;
      this.refreshSoon();
    };
    this.host.querySelector('.v3-mode').onclick = e => {
      if (!e.target.dataset.m) return;
      this.mode = e.target.dataset.m;
      this.host.querySelectorAll('.v3-mode button')
        .forEach(b => b.classList.toggle('on', b.dataset.m === this.mode));
      if (this.mode === 'fail') this.setField('ppm');
      this.refresh();
    };
    this.host.querySelector('.v3-field').onclick = e => {
      if (e.target.dataset.f) this.setField(e.target.dataset.f);
    };
    this.host.querySelector('.v3-fans').onchange = e => {
      this.showFans = e.target.checked; this.fanGroup.visible = this.showFans;
      this.redraw();
    };
    this.host.querySelector('.v3-labels').onchange = e => {
      this.showLabels = e.target.checked;
      this.labelGroup.visible = this.showLabels;
      this.fanGroup.traverse(o => { if (o.isSprite) o.visible = this.showLabels; });
      this.redraw();
    };
    this.host.querySelector('.v3-reset').onclick = () => this.resetView();
    this.host.querySelector('.v3-time').oninput = e => this.setTime(+e.target.value);
    this.host.querySelector('.v3-smooth').onchange = e => {
      SMOOTH = e.target.checked; this._lutKey = null; this.legend(); this.refresh();
    };
    this.host.querySelector('.v3-play').onclick = () => this.togglePlay();
    this.host.querySelector('.v3-particles').onchange = e => this.setParticles(e.target.checked);
  }

  async setField(f) {
    this.field = f;
    this.host.querySelectorAll('.v3-field button')
      .forEach(b => b.classList.toggle('on', b.dataset.f === f));
    this.vol = await this.volume(this.case, f,
      f === 'ppm' && this.times ? this.times[this.timeIdx] : null);
    this.legend();
    this.refresh();
  }

  // ------------------------------------------------------------------ scene
  scene3d() {
    this.renderer = new THREE.WebGLRenderer({canvas: this.canvas, antialias: true});
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0xf4f7fa);
    this.scene.add(new THREE.AmbientLight(0xffffff, 1.45));
    const k = new THREE.DirectionalLight(0xffffff, 1.1); k.position.set(-1, -1.4, 1.6);
    this.scene.add(k);
    const f = new THREE.DirectionalLight(0xffffff, 0.5); f.position.set(1.2, 0.8, -0.6);
    this.scene.add(f);

    this.camera = new THREE.PerspectiveCamera(42, 2, 0.05, 60);
    this.camera.up.set(0, 0, 1);
    this.ctrl = new OrbitControls(this.camera, this.canvas);
    this.ctrl.enableDamping = true;
    this.mid = [0, 1, 2].map(i => (this.lo[i] + this.hi[i]) / 2 * S);
    this.resetView();

    const g = new THREE.Group();
    const span = [0, 1, 2].map(i => (this.hi[i] - this.lo[i]) * S);
    const box = new THREE.LineSegments(
      new THREE.EdgesGeometry(new THREE.BoxGeometry(...span)),
      new THREE.LineBasicMaterial({color: 0x9aa7b4}));
    box.position.set(...this.mid);
    g.add(box);
    this.labelGroup = new THREE.Group();
    this.scene.add(this.labelGroup);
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
    this.solid = new THREE.Mesh(new THREE.BufferGeometry(),
      new THREE.MeshLambertMaterial({vertexColors: true, side: THREE.DoubleSide}));
    this.scene.add(this.solid);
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
    this.redraw();
  }

  resize() {
    const w = this.canvas.clientWidth, h = this.canvas.clientHeight;
    if (!w || !h) return;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this.dirty = true;
  }

  redraw() { this.dirty = true; this.wake(); }

  // Draw only while the viewer is on screen, and only when something changed:
  // a turn or zoom (OrbitControls.update() says so), a rebuild, or a resize.
  animate() {
    this.onScreen = true;
    new IntersectionObserver(es => {
      this.onScreen = es[0].isIntersecting;
      this.wake();
    }).observe(this.host);
    this.ctrl.addEventListener('start', () => this.wake());
    this.loop = () => {
      if (!this.onScreen) { this.running = false; return; }
      requestAnimationFrame(this.loop);
      const w = this.canvas.clientWidth, h = this.canvas.clientHeight;
      if (w !== this._w || h !== this._h) { this._w = w; this._h = h; this.resize(); }
      this.stepParticles();
      if (this.ctrl.update() || this.dirty) {
        this.dirty = false;
        this.renderer.render(this.scene, this.camera);
      }
    };
    this.wake();
  }

  wake() {
    if (this.particlesOn) this.dirty = true;
    if (this.loop && this.onScreen && !this.running) {
      this.running = true;
      requestAnimationFrame(this.loop);
    }
  }

  async volume(cs, field, t) {
    const key = (field === 'ppm' && t != null) ? `${cs}_ppm_${t}` : `${cs}_${field}`;
    if (!this.cache.has(key))
      this.cache.set(key, fetchBytes(bust(`${DATA}${key}.bin.gz`)));
    return this.cache.get(key);
  }

  // --------------------------------------------------- the cycle, snapshot by snapshot
  get times() { return (this.meta.cases.find(c => c.case === this.case) || {}).times; }

  timeUI() {
    const bar = this.host.querySelector('.v3-timebar');
    const ts = this.times;
    bar.hidden = !ts;
    this.host.querySelector('.v3-parts').hidden = !this.velUrl;
    this.stopPlay();
    if (!ts) { this.timeIdx = -1; return; }
    const sl = this.host.querySelector('.v3-time');
    sl.max = ts.length - 1;
    this.timeIdx = ts.length - 1;
    sl.value = this.timeIdx;
    this.showTime();
  }

  showTime() {
    const ts = this.times;
    if (!ts) return;
    this.host.querySelector('.v3-tout').textContent =
      `${Math.round(ts[this.timeIdx] / 60)} min into the cycle`;
  }

  async setTime(i) {
    const ts = this.times;
    if (!ts) return;
    this.timeIdx = Math.max(0, Math.min(ts.length - 1, i));
    this.host.querySelector('.v3-time').value = this.timeIdx;
    this.showTime();
    this.chartAt(ts[this.timeIdx]);
    if (this.field === 'ppm') {
      this.vol = await this.volume(this.case, 'ppm', ts[this.timeIdx]);
      this.refresh();
    }
  }

  togglePlay() {
    if (this._play) { this.stopPlay(); return; }
    const ts = this.times;
    if (!ts) return;
    if (this.field !== 'ppm') this.setField('ppm');
    this.host.querySelector('.v3-play').innerHTML = '&#9632; stop';
    let i = 0;
    const step = () => { this.setTime(i); i = (i + 1) % ts.length; };
    step();
    this._play = setInterval(step, 1200);
  }

  stopPlay() {
    if (this._play) clearInterval(this._play);
    this._play = 0;
    const b = this.host.querySelector('.v3-play');
    if (b) b.innerHTML = '&#9654; play the cycle';
  }

  // ------------------------------------------------------ air moving as particles
  async setParticles(on) {
    this.particlesOn = on;
    if (!on) {
      if (this.points) this.points.visible = false;
      this.redraw();
      return;
    }
    if (!this.vel || this.velCase !== this.case) {
      this.vel = await fetchBytes(this.velUrl);
      this.velCase = this.case;
      this.velMax = (this.meta.cases.find(c => c.case === this.case) || {}).velMax || 1500;
    }
    if (!this.points) {
      const M = 5000;
      this.pN = M;
      this.pPos = new Float32Array(M * 3);
      this.pAge = new Float32Array(M);
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.BufferAttribute(this.pPos, 3));
      geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(M * 3), 3));
      this.points = new THREE.Points(geo, new THREE.PointsMaterial(
        {size: 0.016, vertexColors: true, sizeAttenuation: true}));
      this.scene.add(this.points);
      for (let m = 0; m < M; m++) this.seed(m);
    }
    this.points.visible = true;
    this.wake();
  }

  seed(m) {
    const n = this.airList[(Math.random() * this.airList.length) | 0];
    const i = n % this.nx, j = ((n / this.nx) | 0) % this.ny, k = (n / (this.nx * this.ny)) | 0;
    this.pPos[m * 3] = (this.lo[0] + (i + Math.random()) * this.P) * S;
    this.pPos[m * 3 + 1] = (this.lo[1] + (j + Math.random()) * this.P) * S;
    this.pPos[m * 3 + 2] = (this.lo[2] + (k + Math.random()) * this.P) * S;
    this.pAge[m] = Math.random() * 180;
  }

  stepParticles() {
    if (!this.particlesOn || !this.points || !this.vel) return;
    const {nx, ny, nz, P} = this, L = this.lo, V = this.vel, air = this.air;
    const col = this.points.geometry.attributes.color.array;
    const DT = 0.9;                       // seconds of chamber time per frame
    for (let m = 0; m < this.pN; m++) {
      const px = this.pPos[m * 3] / S, py = this.pPos[m * 3 + 1] / S, pz = this.pPos[m * 3 + 2] / S;
      const i = Math.floor((px - L[0]) / P), j = Math.floor((py - L[1]) / P),
            k = Math.floor((pz - L[2]) / P);
      if (i < 0 || j < 0 || k < 0 || i >= nx || j >= ny || k >= nz) { this.seed(m); continue; }
      const n = (k * ny + j) * nx + i;
      if (air[n] < 32) { this.seed(m); continue; }
      const ux = (V[n * 3] - 128) / 127 * this.velMax;
      const uy = (V[n * 3 + 1] - 128) / 127 * this.velMax;
      const uz = (V[n * 3 + 2] - 128) / 127 * this.velMax;
      const sp = Math.hypot(ux, uy, uz);
      this.pPos[m * 3] += ux * DT * S;
      this.pPos[m * 3 + 1] += uy * DT * S;
      this.pPos[m * 3 + 2] += uz * DT * S;
      const c = bandColour(SPEED_BANDS, sp);
      col[m * 3] = c[0] / 255; col[m * 3 + 1] = c[1] / 255; col[m * 3 + 2] = c[2] / 255;
      if ((this.pAge[m] += 1) > 240 || sp < 0.4) this.seed(m);
    }
    this.points.geometry.attributes.position.needsUpdate = true;
    this.points.geometry.attributes.color.needsUpdate = true;
    this.dirty = true;
  }

  async setCase(cs) {
    this.case = cs;
    this.host.querySelectorAll('.v3-cases button')
      .forEach(b => b.classList.toggle('on', b.dataset.c === cs));
    const info = this.meta.cases.find(c => c.case === cs) || {};
    this.velUrl = info.velMax ? bust(`${DATA}${cs}_vel.bin.gz`) : null;
    if (!this.velUrl) {
      this.host.querySelector('.v3-particles').checked = false;
      this.setParticles(false);
    }
    this.timeUI();
    this.chartUI();
    this.vol = await this.volume(cs, this.field,
      this.field === 'ppm' && this.times ? this.times[this.timeIdx] : null);
    this.drawFans();
    this.legend();
    this.refresh();
    const c = this.meta.cases.find(c => c.case === cs);
    this.host.querySelector('.v3-note').textContent = `${c.label} — ${c.note}.`;
  }

  // Raw value of a cell in the unit the legend uses.
  value(n) { return this.levelValue(this.vol[n]); }

  levelValue(level) {
    const q = level / 255;
    if (this.field === 'ppm') return q * this.meta.ppmMax;
    const a = Math.log10(this.meta.spdLo), b = Math.log10(this.meta.spdHi);
    return Math.pow(10, a + q * (b - a));
  }

  refreshSoon() {
    if (this._pending) return;
    this._pending = requestAnimationFrame(() => { this._pending = 0; this.refresh(); });
  }

  refresh() {
    for (const a of 'xyz')
      this.host.querySelector(`output[data-o="${a}"]`).textContent =
        Math.round(this.lo['xyz'.indexOf(a)] + (this.idx['xyz'.indexOf(a)] + 0.5) * this.P) + ' mm';
    const slices = this.mode === 'slices';
    for (const a of 'xyz') this.planes[a].visible = slices && this.show[a];
    this.solid.visible = !slices;
    if (slices) this.buildPlanes(); else this.buildSolid();
    this.redraw();
  }

  // ------------------------------------------------- the solid cut-away block
  buildSolid() {
    const {nx, ny, P, airList, ci, cj, ck, nb, step, kept, vol} = this;
    const L = this.lo, {rgb, low} = this.lut();
    const [cx, cy, cz] = this.idx;
    const failOnly = this.mode === 'fail';
    const A = airList.length;
    // kept: everything except the corner the three sliders cut out
    kept.fill(0);
    for (let a = 0; a < A; a++)
      kept[airList[a]] = failOnly ? low[vol[airList[a]]]
                                  : !(ci[a] <= cx && cj[a] <= cy && ck[a] >= cz) ? 1 : 0;
    // count the faces that show: kept cells whose neighbour is solid or cut away
    let F = 0;
    for (let a = 0; a < A; a++) {
      const n = airList[a];
      if (!kept[n]) continue;
      for (let d = 0; d < 6; d++)
        if (!(nb[a] & (1 << d)) || !kept[n + step[d]]) F++;
    }
    const pos = new Float32Array(F * 12), col = new Uint8Array(F * 12),
          nor = new Int8Array(F * 12), ind = new Uint32Array(F * 6);
    const S2 = P * S, ox = L[0] * S, oy = L[1] * S, oz = L[2] * S;
    let f = 0;
    for (let a = 0; a < A; a++) {
      const n = airList[a];
      if (!kept[n]) continue;
      const x0 = ox + ci[a] * S2, y0 = oy + cj[a] * S2, z0 = oz + ck[a] * S2;
      const c = vol[n] * 3, r = rgb[c], g = rgb[c + 1], bl = rgb[c + 2];
      for (let d = 0; d < 6; d++) {
        if ((nb[a] & (1 << d)) && kept[n + step[d]]) continue;
        const [nrm, q] = FACES[d];
        for (let v = 0; v < 4; v++) {
          const o = (f * 4 + v) * 3;
          pos[o] = x0 + q[v][0] * S2; pos[o + 1] = y0 + q[v][1] * S2; pos[o + 2] = z0 + q[v][2] * S2;
          col[o] = r; col[o + 1] = g; col[o + 2] = bl;
          nor[o] = nrm[0] * 127; nor[o + 1] = nrm[1] * 127; nor[o + 2] = nrm[2] * 127;
        }
        const b4 = f * 4, i6 = f * 6;
        ind[i6] = b4; ind[i6 + 1] = b4 + 1; ind[i6 + 2] = b4 + 2;
        ind[i6 + 3] = b4; ind[i6 + 4] = b4 + 2; ind[i6 + 5] = b4 + 3;
        f++;
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setAttribute('color', new THREE.BufferAttribute(col, 3, true));
    geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3, true));
    geo.setIndex(new THREE.BufferAttribute(ind, 1));
    this.solid.geometry.dispose();
    this.solid.geometry = geo;
  }

  // ------------------------------------------------------------ the flat cuts
  texture(axis) {
    const {nx, ny, nz} = this;
    const i = this.idx['xyz'.indexOf(axis)];
    const [W, H] = axis === 'x' ? [ny, nz] : axis === 'y' ? [nx, nz] : [nx, ny];
    const px = new Uint8Array(W * H * 4);
    const at = (a, b, c) => a + b * nx + c * nx * ny;
    for (let v = 0; v < H; v++) for (let u = 0; u < W; u++) {
      const n = axis === 'x' ? at(i, u, v) : axis === 'y' ? at(u, i, v) : at(u, v, i);
      const o = (v * W + u) * 4;
      const c = this.air[n] < 32 ? SOLID : fieldColour(this.field, this.value(n));
      px[o] = c[0]; px[o + 1] = c[1]; px[o + 2] = c[2]; px[o + 3] = 255;
    }
    const t = new THREE.DataTexture(px, W, H);
    t.magFilter = THREE.NearestFilter;
    t.minFilter = THREE.LinearFilter;
    t.needsUpdate = true;
    return t;
  }

  buildPlanes() {
    const L = this.lo.map(v => v * S), Hh = this.hi.map(v => v * S), P = this.P * S;
    for (const a of 'xyz') {
      const m = this.planes[a];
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

  // ------------------------------------------------- ports, Puroxia and fans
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
      const col = r ? unitColour(r.unit) : 0x9aa7b4;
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
      if (!f.cells) continue;
      const col = f.existing ? EXISTING : ADDED;
      const o = new THREE.Vector3(...f.centre.map(v => v * S));
      const d = new THREE.Vector3(...f.dir).normalize();
      const len = f.size === '150 mm' ? 0.34 : 0.2;
      this.fanGroup.add(new THREE.ArrowHelper(d, o.clone().addScaledVector(d, -len / 2), len,
                                              col, len * 0.34, len * 0.26));
      const r = f.size === '150 mm' ? 0.075 : 0.03;
      const disc = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.012, 20),
                                  new THREE.MeshBasicMaterial({color: col}));
      disc.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d);
      disc.position.copy(o).addScaledVector(d, -len / 2);
      this.fanGroup.add(disc);
      const lab = makeLabel(f.existing ? `${f.label} (already there)` : `${f.label} (add)`,
                            hex(col));
      lab.position.copy(o).add(new THREE.Vector3(0, 0, r + 0.07));
      this.fanGroup.add(lab);
    }
    this.fanGroup.visible = this.showFans;
    this.fanGroup.traverse(o => { if (o.isSprite) o.visible = this.showLabels; });
    this.redraw();
  }

  drawUnit(u, i) {
    const col = unitColour(i);
    const pin = this.meta.ports[u.supply].map(v => v * S);
    const pout = this.meta.ports[u['return']].map(v => v * S);
    const nin = outward(pin, this.lo.map(v => v * S), this.hi.map(v => v * S));
    const nout = outward(pout, this.lo.map(v => v * S), this.hi.map(v => v * S));
    const side = (i % 2 ? 1 : -1) * 0.34;
    const stand = [0, 1, 2].map(k =>
      pin[k] + nin[k] * 0.6 + (k === 2 ? 0 : side * Math.abs(nin[1 - k] || 0)));
    stand[2] = this.lo[2] * S + 0.3;
    const body = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.34, 0.6),
      new THREE.MeshBasicMaterial({color: col, transparent: true, opacity: 0.55}));
    body.position.set(...stand);
    this.fanGroup.add(body);
    this.fanGroup.add(new THREE.LineSegments(
      new THREE.EdgesGeometry(body.geometry), new THREE.LineBasicMaterial({color: col}))
      .translateX(stand[0]).translateY(stand[1]).translateZ(stand[2]));
    const lab = makeLabel(`Puroxia ${i + 1}`, hex(col));
    lab.position.set(stand[0], stand[1], stand[2] + 0.42);
    this.fanGroup.add(lab);
    const top = [stand[0], stand[1], stand[2] + 0.3];
    this.hose(top, pin, nin, col, true);
    this.hose(top, pout, nout, col, false);
  }

  hose(from, port, n, col, into) {
    const off = [0, 1, 2].map(k => port[k] + n[k] * 0.3);
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(...from),
      new THREE.Vector3(...[0, 1, 2].map(k => (from[k] + off[k]) / 2 + n[k] * 0.12)),
      new THREE.Vector3(...off),
      new THREE.Vector3(...port)]);
    this.fanGroup.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 40, 0.019, 10, false),
                                     new THREE.MeshBasicMaterial({color: col})));
    const at = curve.getPoint(0.55);
    const dir = curve.getTangent(0.55).normalize();
    if (!into) dir.negate();
    this.fanGroup.add(new THREE.ArrowHelper(dir, at.clone().addScaledVector(dir, -0.09),
                                            0.18, col, 0.09, 0.07));
  }

  legend() {
    const ppm = this.field === 'ppm';
    const unit = ppm ? 'ppm H₂O₂' : 'mm/s';
    let body;
    if (ppm && SMOOTH) {
      const stops = [];
      for (let i = 0; i <= 40; i++) {
        const v = i / 40 * 800;
        stops.push(`rgb(${rampColour(PPM_RAMP, v).join(',')}) ${i / 40 * 100}%`);
      }
      body = `<div class="v3-ramp"><div class="v3-bar" style="background:linear-gradient(to top,${stops.join(',')})"></div>
              <div class="v3-ticks"><span style="bottom:100%">800</span><span style="bottom:75%">600</span>
              <span class="v3-req" style="bottom:37.5%">300 — the requirement</span>
              <span style="bottom:12.5%">100</span><span style="bottom:0">0</span></div></div>
              <div class="v3-split">everything below the line is short</div>`;
    } else {
      const bands = ppm ? PPM_BANDS : SPEED_BANDS;
      body = [...bands].reverse().map(b =>
        `<div class="v3-key"><i style="background:rgb(${b[2].join(',')})"></i>${b[3]}</div>`).join('')
        + (ppm ? '<div class="v3-split">red = below the 300 ppm requirement</div>' : '');
    }
    this.host.querySelector('.v3-legend').innerHTML =
      `<div class="v3-ltitle">${unit}</div>${body}
       <div class="v3-ltitle">fans</div>
       <div class="v3-key"><i style="background:${hex(ADDED)}"></i>added by the proposal</div>
       <div class="v3-key"><i style="background:${hex(EXISTING)}"></i>already in the machine</div>`;
  }

  // ---- the chart of every area filling up over the cycle -------------------
  get curve() { return (this.meta.cases.find(c => c.case === this.case) || {}).curve; }

  chartUI() {
    const box = this.host.querySelector('.v3-chart');
    const cv = this.curve;
    box.hidden = !cv;
    if (!cv) return;
    const W = 560, H = 190, PADL = 46, PADB = 26, PADT = 10, PADR = 150;
    const T = cv.t[cv.t.length - 1], VMAX = 800;
    const X = t => PADL + t / T * (W - PADL - PADR);
    const Y = v => PADT + (1 - Math.min(v, VMAX) / VMAX) * (H - PADT - PADB);
    const names = Object.keys(cv.reg).filter(k => CHART_REGIONS[k]);
    const paths = names.map(k => {
      const d = cv.reg[k].map((v, i) => `${i ? 'L' : 'M'}${X(cv.t[i]).toFixed(1)},${Y(v).toFixed(1)}`).join('');
      return `<path d="${d}" fill="none" stroke="${CHART_REGIONS[k][1]}" stroke-width="2"
               stroke-linejoin="round" data-reg="${k}"/>`;
    }).join('');
    const keys = names.map((k, i) =>
      `<text x="${W - PADR + 10}" y="${PADT + 14 + i * 15}" font-size="11" fill="${CHART_REGIONS[k][1]}"
         data-key="${k}">${CHART_REGIONS[k][0]}<tspan class="v3-now" dx="6" font-weight="600"></tspan></text>`).join('');
    box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" class="v3-svg">
      <line x1="${PADL}" y1="${Y(300)}" x2="${W - PADR}" y2="${Y(300)}" stroke="#b91c1c"
            stroke-width="1.4" stroke-dasharray="5 4"/>
      <text x="${PADL - 6}" y="${Y(300) + 4}" text-anchor="end" font-size="11" fill="#b91c1c">300</text>
      <text x="${PADL - 6}" y="${Y(800) + 10}" text-anchor="end" font-size="11" fill="#667">800</text>
      <text x="${PADL - 6}" y="${Y(0)}" text-anchor="end" font-size="11" fill="#667">0</text>
      <line x1="${PADL}" y1="${Y(0)}" x2="${W - PADR}" y2="${Y(0)}" stroke="#ccd" stroke-width="1"/>
      ${paths}
      <line class="v3-cursor" x1="${X(T)}" y1="${PADT}" x2="${X(T)}" y2="${Y(0)}" stroke="#111" stroke-width="1.2"/>
      <text x="${(PADL + W - PADR) / 2}" y="${H - 6}" text-anchor="middle" font-size="11" fill="#667">
        minutes into the cycle</text>
      ${keys}</svg>`;
    this._chart = {box, cv, X, Y, T, PADT, names};
    this.chartAt(T);
  }

  chartAt(t) {
    const c = this._chart;
    if (!c) return;
    const line = c.box.querySelector('.v3-cursor');
    if (line) { line.setAttribute('x1', c.X(t)); line.setAttribute('x2', c.X(t)); }
    let i = c.cv.t.findIndex(v => v >= t);
    if (i < 0) i = c.cv.t.length - 1;
    for (const k of c.names) {
      const el = c.box.querySelector(`text[data-key="${k}"] .v3-now`);
      if (el) el.textContent = c.cv.reg[k][i] + ' ppm';
    }
  }
}

// Start each viewer when it comes within a screen or so of view, or at once when
// asked for a case (the "see in 3D" buttons send a 'showcase' event).
for (const host of document.querySelectorAll('.viewer3d')) {
  const v = host.viewer = new Viewer(host);
  host.addEventListener('showcase', e => v.start(e.detail));
  const io = new IntersectionObserver(es => {
    if (es.some(e => e.isIntersecting)) { io.disconnect(); v.start(); }
  }, {rootMargin: '1200px 0px'});
  io.observe(host);
}
