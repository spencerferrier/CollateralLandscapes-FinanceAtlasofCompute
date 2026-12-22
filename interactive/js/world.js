// The 3D map: relief, state lines, shaded territories, columns, company rafts and money lines.
import * as T from '../vendor/three.module.min.js';
T.ColorManagement.enabled = false;
export const W = 1000, H = 628, GX = 500, GY = 314, EX = 9;
export const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;
export const hex = h => { const n = parseInt(h.slice(1), 16); return [(n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]; };
const FOG = `uniform vec3 uFog;uniform float uFar;float fogA(float d){return 1.-exp(-pow(d/uFar,2.2));}`;

export class World {
  constructor(canvas, img, usa) {
    this.canvas = canvas;
    this.gl = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    this.gl.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
    this.scene = new T.Scene(); this.cam = new T.PerspectiveCamera(38, 1, 1, 6000);
    this.v = { x: 500, z: 330, d: 1500, az: 0, tilt: .5 }; this.to = { ...this.v };
    const cv = document.createElement('canvas'); cv.width = GX; cv.height = GY; const cx = cv.getContext('2d', { willReadFrequently: true }); cx.drawImage(img.height, 0, 0, GX, GY);
    const px = cx.getImageData(0, 0, GX, GY).data, h = new Float32Array(GX * GY); for (let i = 0; i < h.length; i++) h[i] = (px[i * 4] / 255) ** 2 * 4400 / 4885 * EX; this.h = h;
    const tex = im => { const t = new T.Texture(im); t.flipY = false; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = 8; t.needsUpdate = true; return t; };
    this.over = document.createElement('canvas'); this.over.width = 2048; this.over.height = 1286; this.octx = this.over.getContext('2d'); this.oTex = tex(this.over); this.oTex.premultiplyAlpha = false;
    const m = document.createElement('canvas'); m.width = 2048; m.height = 1286; const mc = m.getContext('2d'); mc.fillStyle = '#000'; mc.fillRect(0, 0, 2048, 1286); mc.scale(2.048, 2.048); mc.fillStyle = mc.strokeStyle = '#fff'; mc.lineWidth = .6; for (const p of usa) { mc.fill(p); mc.stroke(p); }
    this.u = { uS: { value: tex(img.shade) }, uN: { value: tex(img.night) }, uW: { value: tex(img.water) }, uO: { value: this.oTex }, uM: { value: tex(m) }, uOn: { value: 0 }, uNight: { value: 1 }, uFog: { value: new T.Vector3() }, uSea: { value: new T.Vector3() }, uFar: { value: 3000 }, uRes: { value: new T.Vector2(1, 1) }, uPx: { value: 1 }, uTime: { value: 0 }, uGrow: { value: 1 }, uMix: { value: 1 }, uR: { value: 2 }, uHt: { value: 1 }, uMove: { value: 1 } };
    this.scene.background = new T.Color(); this.#ground(); this.resize(); addEventListener('resize', () => this.resize());
  }
  y(x, z) { if (x < 0 || z < 0 || x > W || z > H) return 0; const u = clamp(x / W * GX - .5, 0, GX - 1.001), v = clamp(z / H * GY - .5, 0, GY - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * GX + i, h = this.h; return (h[k] * (1 - a) + h[k + 1] * a) * (1 - b) + (h[k + GX] * (1 - a) + h[k + GX + 1] * a) * b; }
  #ground() {
    const sea = new T.Mesh(new T.PlaneGeometry(9000, 9000), new T.ShaderMaterial({ uniforms: this.u, vertexShader: `varying float vZ;void main(){vec4 v=viewMatrix*vec4(position.x+500.,-.4,position.y+300.,1.);vZ=-v.z;gl_Position=projectionMatrix*v;}`, fragmentShader: `varying float vZ;uniform vec3 uSea;${FOG}void main(){gl_FragColor=vec4(mix(uSea,uFog,fogA(vZ)),1.);}`, side: T.DoubleSide })); sea.frustumCulled = false; sea.renderOrder = -5; this.scene.add(sea);
    const p = new Float32Array(GX * GY * 3), ix = new Uint32Array((GX - 1) * (GY - 1) * 6); let k = 0;
    for (let j = 0; j < GY; j++) for (let i = 0; i < GX; i++) { const q = (j * GX + i) * 3; p[q] = (i + .5) * W / GX; p[q + 1] = this.h[j * GX + i]; p[q + 2] = (j + .5) * H / GY; }
    for (let j = 0; j < GY - 1; j++) for (let i = 0; i < GX - 1; i++) { const a = j * GX + i, b = a + 1, c = a + GX, d = c + 1; ix[k++] = a; ix[k++] = c; ix[k++] = b; ix[k++] = b; ix[k++] = c; ix[k++] = d; }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setIndex(new T.BufferAttribute(ix, 1));
    const m = new T.Mesh(g, new T.ShaderMaterial({ uniforms: this.u, vertexShader: `varying vec2 vP;varying float vZ;void main(){vP=position.xz;vec4 v=viewMatrix*vec4(position,1.);vZ=-v.z;gl_Position=projectionMatrix*v;}`,
      fragmentShader: `varying vec2 vP;varying float vZ;uniform sampler2D uS,uN,uW,uO,uM;uniform float uOn,uNight;uniform vec3 uSea;${FOG}
      void main(){vec2 t=vP/vec2(${W}.,${H}.);float s=texture2D(uS,t).r*2.,w=smoothstep(.35,.65,texture2D(uW,t).r),us=smoothstep(.3,.7,texture2D(uM,t).r);
      vec3 n=mix(vec3(.105,.135,.175),vec3(.205,.248,.295),us)*(.25+.78*s),d=mix(vec3(.80,.835,.85),vec3(.955,.95,.925),us)*(.52+.48*s);
      n+=vec3(1.,.78,.48)*pow(texture2D(uN,t).r,1.7)*.17*(1.-uOn*.7);
      vec3 c=mix(d,n,uNight);vec4 o=texture2D(uO,t);c=mix(c,o.rgb*(.42+.6*s),o.a*uOn);
      c=mix(c,uSea,w);vec2 b=min(vP,vec2(${W}.,${H}.)-vP);c=mix(uSea,c,smoothstep(0.,26.,min(b.x,b.y))*mix(.75,1.,us));
      gl_FragColor=vec4(mix(c,uFog,fogA(vZ)),1.);}` })); m.frustumCulled = false; this.scene.add(m);
  }
  /** Redraws the shaded territories. items: {p:Path2D, c:color or null for hatch, a} */
  shade(items) {
    const c = this.octx; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, 2048, 1286); c.scale(2.048, 2.048); this.u.uOn.value = items.length ? 1 : 0;
    for (const i of items) { c.globalAlpha = i.a ?? .85; if (i.c) c.fillStyle = i.c; else { c.fillStyle = this.hatch ||= this.#hatch(); } c.fill(i.p, 'evenodd'); c.globalAlpha = i.on ? 1 : .5; c.strokeStyle = i.on ? '#fff' : 'rgba(10,16,24,.9)'; c.lineWidth = i.on ? 2 : .7; c.stroke(i.p); }
    this.oTex.needsUpdate = true;
  }
  #hatch() { const h = document.createElement('canvas'); h.width = h.height = 8; const x = h.getContext('2d'); x.fillStyle = 'rgba(128,138,150,.35)'; x.fillRect(0, 0, 8, 8); x.strokeStyle = 'rgba(160,170,182,.9)'; x.lineWidth = 1.3; x.beginPath(); x.moveTo(-2, 10); x.lineTo(10, -2); x.moveTo(-2, 2); x.lineTo(2, -2); x.moveTo(6, 10); x.lineTo(10, 6); x.stroke(); const p = this.octx.createPattern(h, 'repeat'); p.setTransform(new DOMMatrix().scale(.4)); return p; }
  /** Columns: {x,z,b,h0,h1,c0,c1,w,y0,sides} heights in map units, c is [r,g,b,a]. */
  columns(name, items, sides = 6) {
    const old = this[name]; if (old) { this.scene.remove(old); old.geometry.dispose(); }
    const base = new T.CylinderGeometry(1, 1, 1, sides); base.translate(0, .5, 0); const g = new T.InstancedBufferGeometry(); g.index = base.index; g.setAttribute('position', base.attributes.position); g.setAttribute('normal', base.attributes.normal); const n = items.length;
    const P = new Float32Array(n * 4), Q = new Float32Array(n * 4), A = new Float32Array(n * 4), B = new Float32Array(n * 4);
    items.forEach((i, k) => { P.set([i.x, i.y0 ?? this.y(i.x, i.z), i.z, i.w || 1], k * 4); Q.set([i.b0 ?? i.b ?? 0, i.b || 0, i.h0 ?? 0, i.h1], k * 4); A.set(i.c0 || i.c1, k * 4); B.set(i.c1, k * 4); });
    g.setAttribute('iP', new T.InstancedBufferAttribute(P, 4)); g.setAttribute('iQ', new T.InstancedBufferAttribute(Q, 4)); g.setAttribute('iA', new T.InstancedBufferAttribute(A, 4)); g.setAttribute('iB', new T.InstancedBufferAttribute(B, 4)); g.instanceCount = n;
    this.colM ||= new T.ShaderMaterial({ uniforms: this.u, transparent: true, vertexShader: `attribute vec4 iP,iQ,iA,iB;uniform float uMix,uR,uHt;varying vec4 vC;varying float vZ,vY;varying vec3 vN;void main(){float h=mix(iQ.z,iQ.w,uMix)*uHt,b=mix(iQ.x,iQ.y,uMix)*uHt;vC=mix(iA,iB,uMix);vN=normal;vY=position.y;vec3 p=vec3(iP.x+position.x*uR*iP.w,iP.y+b+position.y*h,iP.z+position.z*uR*iP.w);vec4 v=viewMatrix*vec4(p,1.);vZ=-v.z;gl_Position=projectionMatrix*v;}`,
      fragmentShader: `varying vec4 vC;varying float vZ,vY;varying vec3 vN;uniform float uNight;${FOG}void main(){if(vC.a<.02)discard;float l=vN.y>.5?1.12:.62+.3*max(dot(vN,normalize(vec3(-.6,.2,.8))),0.)+.14*vY;vec3 c=vC.rgb*l;c=mix(c,uFog,fogA(vZ));gl_FragColor=vec4(c,vC.a);}` });
    const m = new T.Mesh(g, this.colM); m.frustumCulled = false; m.renderOrder = 3; this[name] = m; this.scene.add(m);
  }
  /** Line segments: flat arrays of 16: a(xyz) len, b(xyz) s0, rgba, width dash phase s1 */
  lines(name, a, order = 4) {
    const old = this[name]; if (old) { this.scene.remove(old); old.geometry.dispose(); this[name] = null; } if (!a.length) return;
    const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([0, -1, 0, 1, -1, 0, 0, 1, 0, 1, 1, 0]), 3)); g.setIndex([0, 1, 2, 2, 1, 3]);
    const ib = new T.InstancedInterleavedBuffer(new Float32Array(a), 16); ['iA', 'iB', 'iC', 'iD'].forEach((n, i) => g.setAttribute(n, new T.InterleavedBufferAttribute(ib, 4, i * 4))); g.instanceCount = a.length / 16;
    this.linM ||= new T.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, side: T.DoubleSide,
      vertexShader: `attribute vec4 iA,iB,iC,iD;uniform vec2 uRes;uniform float uPx;varying vec4 vC;varying float vS,vE,vZ,vL;varying vec2 vD;void main(){vec4 a=viewMatrix*vec4(iA.xyz,1.),b=viewMatrix*vec4(iB.xyz,1.);vC=iC;vL=iA.w;vS=mix(iB.w,iD.w,position.x);vD=iD.yz;if((a.z>-1.&&b.z>-1.)||vC.a<.005){gl_Position=vec4(2.,2.,2.,1.);return;}if(a.z>-1.)a=mix(b,a,(-1.-b.z)/(a.z-b.z));if(b.z>-1.)b=mix(a,b,(-1.-a.z)/(b.z-a.z));
      vec4 A=projectionMatrix*a,B=projectionMatrix*b;vec2 sa=A.xy/A.w*uRes*.5,sb=B.xy/B.w*uRes*.5,d=sb-sa;float L=length(d);d=L<1e-4?vec2(1.,0.):d/L;vec2 n=vec2(-d.y,d.x);vec4 q=mix(A,B,position.x);vZ=q.w;float w=iD.x*uPx,hw=w*.5+.8;vE=position.y*hw/max(w*.5,.5);vec2 o=n*position.y*hw+d*(position.x*2.-1.)*.35;q.xy+=o/(uRes*.5)*q.w;q.z-=.0006*q.w;gl_Position=q;}`,
      fragmentShader: `varying vec4 vC;varying float vS,vE,vZ,vL;varying vec2 vD;uniform float uTime,uGrow,uNight,uMove;${FOG}void main(){if(vS>uGrow*vL)discard;float a=vC.a*(1.-smoothstep(.7,1.35,abs(vE)));if(vD.x>.5){float p=vD.x>1.5?2.2:5.;if(fract(vS/p)>(vD.x>1.5?.45:.68))a*=.12;}
      vec3 c=vC.rgb;if(vD.y>=0.){float sp=max(vL/ceil(vL/110.),1.);float f=fract(vS/sp-uTime*30./sp-vD.y);float h=pow(f,9.)*uMove;c=mix(c,uNight>.5?vec3(1.):c*.45,h*.85);a=min(1.,a*(1.+h*1.4));}
      gl_FragColor=vec4(c,a*(1.-fogA(vZ)));}` });
    const m = new T.Mesh(g, this.linM); m.frustumCulled = false; m.renderOrder = order; this[name] = m; this.scene.add(m);
  }
  /** Points along an arc from a to b, rising with distance. */
  arc(a, b, lift = 1) {
    const L = Math.hypot(b[0] - a[0], b[2] - a[2]), up = Math.min(150, 4 + L * .24) * lift, n = clamp(Math.ceil(L / 14), 8, 44), o = [];
    for (let i = 0; i <= n; i++) { const t = i / n, k = 4 * t * (1 - t); o.push([lerp(a[0], b[0], t), lerp(a[1], b[1], t) + up * k, lerp(a[2], b[2], t)]); } return o;
  }
  static push(out, pts, c, w, dash = 0, phase = -1) { let L = 0; const s = [0]; for (let i = 1; i < pts.length; i++) { L += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]); s.push(L); } for (let i = 1; i < pts.length; i++) out.push(...pts[i - 1], L, ...pts[i], s[i - 1], ...c, w, dash, phase, s[i]); }
  rafts(list) { for (const [x, z, r] of list) { const m = new T.Mesh(new T.CylinderGeometry(r, r, .9, 48), this.raftM ||= new T.ShaderMaterial({ uniforms: this.u, vertexShader: `varying float vZ;varying vec3 vN;void main(){vN=normal;vec4 v=modelViewMatrix*vec4(position,1.);vZ=-v.z;gl_Position=projectionMatrix*v;}`, fragmentShader: `varying float vZ;varying vec3 vN;uniform float uNight;${FOG}void main(){vec3 c=mix(vec3(.93,.935,.93),vec3(.135,.175,.22),uNight)*(vN.y>.5?1.:.6);gl_FragColor=vec4(mix(c,uFog,fogA(vZ)),1.);}` })); m.position.set(x, .3, z); this.scene.add(m); (this.raftList ||= []).push(m); } }
  theme(night) { const s = (u, c) => u.value.set(...hex(c)); this.u.uNight.value = night ? 1 : 0; s(this.u.uFog, night ? '#0b1118' : '#dbe3e8'); s(this.u.uSea, night ? '#0a1016' : '#cfdce4'); this.scene.background.setRGB(...hex(night ? '#0b1118' : '#dbe3e8')); }
  resize() { const w = this.w = this.canvas.clientWidth || innerWidth, h = this.hh = this.canvas.clientHeight || innerHeight; this.gl.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); const r = this.gl.getPixelRatio(); this.u.uRes.value.set(w * r, h * r); this.u.uPx.value = r; this.dirty = true; }
  /** Fits map points into the part of the screen that panels leave open. */
  fit(pts, pad, tilt = .62, az = 0, min = 60) {
    const { l = 0, r = 0, t = 0, b = 0 } = pad, k = 2 * Math.tan(this.cam.fov * Math.PI / 360), ca = Math.cos(az), sa = Math.sin(az); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const [x, z] of pts) { const u = x * ca + z * sa, v = -x * sa + z * ca; x0 = Math.min(x0, u); x1 = Math.max(x1, u); y0 = Math.min(y0, v); y1 = Math.max(y1, v); }
    const w = Math.max(90, this.w - l - r), h = Math.max(90, this.hh - t - b), bw = Math.max(x1 - x0, min) * 1.08, bh = Math.max(y1 - y0, min * .6) * 1.1 * Math.cos(tilt), d = clamp(Math.max(bw / w, bh / h) * this.hh / k * (1 + .1 * Math.sin(tilt)), 30, 3400), q = d * k / this.hh;
    const u = (x0 + x1) / 2 - (l - r) / 2 * q, v = (y0 + y1) / 2 + (b - t) / 2 * q / Math.cos(tilt); Object.assign(this.to, { x: u * ca - v * sa, z: u * sa + v * ca, d, az, tilt });
  }
  step(dt, ease = 2.6) { const k = 1 - Math.exp(-dt * ease), v = this.v, t = this.to, e = Math.abs(v.x - t.x) + Math.abs(v.z - t.z) + Math.abs(v.d - t.d) + 100 * Math.abs(v.tilt - t.tilt) + 100 * Math.abs(v.az - t.az); for (const n of ['x', 'z', 'tilt']) v[n] = lerp(v[n], t[n], k); v.d = Math.exp(lerp(Math.log(v.d), Math.log(t.d), k)); let a = (t.az - v.az) % (2 * Math.PI); if (a > Math.PI) a -= 2 * Math.PI; if (a < -Math.PI) a += 2 * Math.PI; v.az += a * k; return e > .05; }
  render(time) {
    const v = this.v, s = Math.sin(v.tilt), c = Math.cos(v.tilt), x = v.x - Math.sin(v.az) * s * v.d, z = v.z + Math.cos(v.az) * s * v.d, y = Math.max(c * v.d, this.y(x, z) + 3);
    this.cam.position.set(x, y, z); this.cam.up.set(Math.sin(v.az) * c, s, -Math.cos(v.az) * c); this.cam.lookAt(v.x, 0, v.z); this.cam.near = Math.max(1, v.d * .03); this.cam.far = v.d * 6 + 3000; this.cam.updateProjectionMatrix(); this.cam.updateMatrixWorld();
    this.u.uFar.value = 1100 + v.d * 2.4; this.u.uTime.value = time; this.u.uR.value = clamp(v.d * .0026, .16, 3.4); this.u.uHt.value = clamp((v.d / 800) ** .55, .16, 1.15); this.gl.render(this.scene, this.cam);
  }
  project(x, y, z) { const p = this._p ||= new T.Vector3(); p.set(x, y, z).project(this.cam); return p.z > 1 || p.z < -1 ? null : [(p.x + 1) / 2 * this.w, (1 - p.y) / 2 * this.hh]; }
  unproject(sx, sy) { const p = new T.Vector3(sx / this.w * 2 - 1, 1 - sy / this.hh * 2, .5).unproject(this.cam).sub(this.cam.position), t = -this.cam.position.y / p.y; return t > 0 ? [this.cam.position.x + p.x * t, this.cam.position.z + p.z * t] : null; }
}
