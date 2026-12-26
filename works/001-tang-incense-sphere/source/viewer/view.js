import * as T from "three";
import meta from "./meta.json";
import { run } from "../dynamics.mjs";
const $ = (id) => document.getElementById(id),
  each = (query, fn) => document.querySelectorAll(query).forEach(fn),
  deg = (x) => x.toFixed(2) + "°";
let mode = 0,
  damp = 1450,
  D = 0.24,
  series,
  peak,
  t = 0,
  playing = false,
  pending = 0,
  core = false,
  yaw = 0.14,
  pitch = 0.21,
  scale = 1,
  rest = true,
  dirty = true;
const stage = $("stage"),
  scene = new T.Scene(),
  camera = new T.OrthographicCamera(-1, 1, 1, -1, 0.1, 650),
  root = new T.Group();
camera.position.z = 228;
scene.add(root);
const vertexShader = `
varying vec3 p,n,w;
void main(){
 p=position; n=normalMatrix*normal;
 vec4 a=modelViewMatrix*vec4(position,1.0);w=a.xyz;
 gl_Position=projectionMatrix*a;
}`;
const fragmentShader = `
uniform vec3 color;uniform float patina;varying vec3 p,n,w;
float hash(vec3 p){ p=fract(p*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
float noise(vec3 p){
 vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
 mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1)),f.x),f.y),f.z);}
float area(vec3 R,vec3 L,float tight){return pow(max(0.,dot(R,normalize(L))),tight);}
void main(){
 vec3 N=normalize(n);if(!gl_FrontFacing)N=-N;
 float gn=hash(floor(p*35.));float d=noise(p*1.36)*.52+noise(p*3.18)*.26+noise(p*10.)*.22;
 N=normalize(N+vec3(d-.5,gn*.17-.085,.0)*.136);
 vec3 V=normalize(vec3(-w.xy*.44,-w.z)),R=reflect(-V,N);
 vec3 warm=vec3(1.,.77,.53),cool=vec3(.53,.75,1.);
 vec3 l=vec3(.055,.074,.091)+.17*vec3(max(0.,N.y+.1));
 l+=warm*(area(R,vec3(-.76,.76,.13),8.)*3.1+area(R,vec3(.44,.26,-.9),13.)*2.54);
 l+=cool*(area(R,vec3(.87,.49,.21),16.)*3.98+area(R,vec3(-.92,-.1,-.32),26.)*3.);
 l+=vec3(1.,.96,.89)*(.51*area(R,vec3(-.54,.75,.94),5.)+1.45*area(R,vec3(.18,.86,-.12),18.));
 l+=vec3(1.,.64,.31)*(.21+1.48*exp(-pow(abs(R.y+.62)*12.,2.)))*area(R,vec3(-.28,-.52,.83),3.);
 l+=vec3(.44,.72,.8)*exp(-pow(abs(R.x-.68)*11.,2.))*smoothstep(-.1,.2,R.z)*1.8;
 l+=vec3(1.,.83,.57)*exp(-pow(abs(R.y-.225)*13.,2.))*smoothstep(.2,.55,R.z)*.84;
 float f=pow(1.-max(0.,dot(V,N)),4.);
 vec3 al=mix(color,vec3(.87,.8,.67),f*.61)*(1.+(d-.5)*patina+(gn-.5)*.098);
 vec3 a=al*l*1.32;
 a=a*(2.51*a+.03)/(a*(2.43*a+.59)+.14);
 gl_FragColor=vec4(pow(clamp(a,0.,1.),vec3(.4545)),1.);
}`;
const materials = {};
function build(buffer) {
  const nodes = Array.from({ length: 7 }, () => new T.Group());
  [-1, 0, 0, 0, 3, 4, 1].forEach((p, i) => {
    if (p >= 0) nodes[p].add(nodes[i]);
  });
  for (const [id, name, band, off, count, size] of meta) {
    const q = new Int16Array(buffer, off, count * 6),
      v = new Float32Array(count * 3),
      n = new Float32Array(count * 3);
    for (let j = 0; j < count; j++)
      for (let k = 0; k < 3; k++) {
        v[j * 3 + k] = q[j * 6 + k] / 300;
        n[j * 3 + k] = q[j * 6 + k + 3] / 2047;
      }
    const g = new T.BufferGeometry();
    g.setAttribute("position", new T.BufferAttribute(v, 3));
    g.setAttribute("normal", new T.BufferAttribute(n, 3));
    g.setIndex(new T.BufferAttribute(new Uint32Array(buffer, off + 12 * count, size), 1));
    let gold = name.startsWith("金"),
      c = gold
        ? name.endsWith("边线")
          ? 0xffc05f
          : 0xfba635
        : name.startsWith("錾")
          ? 0x4e3321
          : name.endsWith("烟痕")
            ? 0xb49a76
            : name.endsWith("抛边")
              ? 0xe7e3d9
              : 0xc6b79c;
    if (!materials[name])
      materials[name] = new T.ShaderMaterial({
        uniforms: { color: { value: new T.Color(c) }, patina: { value: gold ? 0.9 : 1.6 } },
        side: T.DoubleSide,
        vertexShader,
        fragmentShader,
      });
    const mesh = new T.Mesh(g, materials[name]);
    mesh.userData = { id, band };
    nodes[id].add(mesh);
  }
  return nodes;
}
let r,
  models = [],
  auto = 0;
function updateModel() {
  if (!r || !models.length) return;
  let w = stage.clientWidth,
    h = stage.clientHeight,
    ar = w / h;
  let height =
    [
      Math.max(61, 58 / ar),
      Math.max(core ? 61 : 98, (core ? 61 : 84) / ar),
      Math.max(82, 114 / ar),
    ][mode] / scale;
  camera.left = (-ar * height) / 2;
  camera.right = -camera.left;
  camera.top = height / 2;
  camera.bottom = -height / 2;
  camera.updateProjectionMatrix();
  let u = series[Math.max(0, Math.min(Math.round(t * 600), series.length - 1))];
  for (let [k, nodes] of models.entries()) {
    const [obj, top, low, a, b, c, chain] = nodes;
    obj.visible = mode === 2 || !k;
    if (!obj.visible) continue;
    let sep = mode === 1 && !core ? Number($("apart").value) / 100 : 0;
    obj.position.set(
      mode === 2 ? (k ? 0.23 : -0.23) * ar * height * scale : 0,
      mode === 2 ? height * 0.049 : mode === 0 ? -1.2 : 0,
      0,
    );
    let q = new T.Quaternion().setFromEuler(
      new T.Euler(-Math.PI / 2 + pitch, 0, yaw + auto, "XYZ"),
    );
    if (mode === 2)
      q.multiply(new T.Quaternion().setFromEuler(new T.Euler(u.C, u.B, u.yaw, "ZYX")));
    obj.quaternion.copy(q);
    top.position.set(-12 * sep, 0, 24 * sep);
    low.position.set(12 * sep, 0, -24 * sep);
    top.rotation.y = -sep * 0.27;
    low.rotation.y = sep * 0.27;
    a.rotation.x = mode === 2 ? (k ? 0 : u.x) : sep * 0.63;
    b.rotation.y = mode === 2 ? (k ? 0 : u.y) : -sep * 0.56;
    c.rotation.x = mode === 2 ? (k ? 0 : u.z) : -sep * 0.55;
    for (let n of [top, low, chain])
      for (let m of n.children)
        if (m.isMesh) m.visible = mode === 0 || (mode === 1 && !core) || m.userData.band;
  }
  r.render(scene, camera);
  if (mode === 2) {
    $("free").textContent = deg(u.d);
    $("lock").textContent = deg(u.lock);
    $("scrub").value = Math.round(t * 600);
    $("timing").textContent = t.toFixed(3) + " s" + (t >= D ? " · 余摆" : " · 翻转中");
    plot();
  }
}
function plot() {
  const canvas = $("plot"),
    w = (canvas.width = canvas.clientWidth * 2),
    h = (canvas.height = canvas.clientHeight * 2),
    ct = canvas.getContext("2d");
  const x = (u) => (u / (D + 1.4)) * w,
    y = (u) => h - 9 - ((h - 18) * u) / peak.d;
  ct.fillStyle = "#e6c0750b";
  ct.fillRect(0, 0, x(D), h);
  ct.lineWidth = 1;
  ct.strokeStyle = "#c1bfa844";
  ct.setLineDash([6, 8]);
  ct.beginPath();
  ct.moveTo(x(D), 0);
  ct.lineTo(x(D), h);
  ct.moveTo(0, 10);
  ct.lineTo(w, 10);
  ct.stroke();
  ct.beginPath();
  ct.setLineDash([]);
  ct.strokeStyle = "#e5c88b";
  ct.lineWidth = 2.7;
  series.forEach((s, i) => (i ? ct.lineTo(x(s.t), y(s.d)) : ct.moveTo(0, y(s.d))));
  ct.stroke();
  ct.strokeStyle = "#adf3ea";
  ct.lineWidth = 2;
  ct.beginPath();
  ct.moveTo(x(t), 0);
  ct.lineTo(x(t), h);
  ct.stroke();
  ct.fillStyle = "#fff0ce";
  ct.beginPath();
  ct.arc(x(t), y(series[Math.round(t * 600)].d), 6, 0, Math.PI * 2);
  ct.fill();
}
function setplay(on) {
  playing = on;
  $("play").textContent = on ? "暂停" : t >= D + 1.4 ? "再翻一次" : t ? "继续播放" : "播放实验";
  dirty = true;
}
function recalc() {
  D = Number($("dur").value) / 100;
  series = run(D, damp);
  peak = series.reduce((p, u) => (u.d > p.d ? u : p));
  $("peak").textContent = deg(peak.d);
  $("dval").textContent = D.toFixed(2) + " 秒";
  $("scrub").max = series.length - 1;
  $("end").textContent = (D + 1.4).toFixed(2) + " s";
  each("[data-d]", (b) => b.classList.toggle("sel", Number(b.dataset.d) === +$("dur").value));
  each("[data-v]", (b) => b.classList.toggle("sel", Number(b.dataset.v) === damp));
  t = 0;
  setplay(mode === 2);
}
function reset() {
  auto = 0;
  yaw = [0.19, 0.24, 0.04][mode];
  pitch = [0.24, 0.43, 0.32][mode];
  scale = 1;
  rest = mode === 0;
  dirty = true;
}
function select(m) {
  mode = m;
  core = false;
  $("snap").textContent = "只看内芯";
  each("article", (a, i) => (a.hidden = i !== m));
  each("nav button", (b, i) => b.classList.toggle("sel", i === m));
  $("labels").hidden = m !== 2;
  reset();
  t = 0;
  setplay(m === 2);
  $("note").textContent =
    m === 2 ? "复合翻转 180°　 ·　 两组共用同一条轨迹" : "↔　拖动旋转　·　滚轮缩放";
  if (innerWidth <= 860) window.scrollTo({ top: 0 });
}
let prev = 0;
function anim(now) {
  let dt = Math.min(0.11, (now - prev) / 1000);
  prev = now;
  if (playing) {
    let step = t < D ? D / 3.6 : 0.6;
    t = Math.min(t + dt * step, D + 1.4);
    if (t >= D + 1.4) setplay(false);
    dirty = true;
  }
  if (rest && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    auto += 0.073 * dt;
    dirty = true;
  }
  if (dirty) {
    updateModel();
    dirty = false;
  }
  requestAnimationFrame(anim);
}
async function init() {
  let str = atob($("payload").textContent.trim()),
    bytes = new Uint8Array(str.length);
  for (let i = 0; i < str.length; i++) bytes[i] = str.charCodeAt(i);
  let payload = await new Response(
    new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip")),
  ).arrayBuffer();
  models = [build(payload), build(payload)];
  models.forEach((m) => root.add(m[0]));
  r = new T.WebGLRenderer({
    alpha: true,
    antialias: true,
    powerPreference: "high-performance",
  });
  const el = r.domElement;
  stage.insertBefore(el, stage.firstChild);
  $("loading").hidden = true;
  const resize = () => {
    r.setPixelRatio(Math.min(devicePixelRatio, 1.75));
    r.setSize(stage.clientWidth, stage.clientHeight, false);
    dirty = true;
  };
  new ResizeObserver(resize).observe(stage);
  resize();
  let ptr = null;
  el.onpointerdown = (e) => {
    rest = false;
    ptr = [e.clientX, e.clientY];
    el.setPointerCapture(e.pointerId);
  };
  el.onpointermove = (e) => {
    if (!ptr) return;
    yaw += (e.clientX - ptr[0]) * 0.01;
    pitch = Math.min(1.52, Math.max(-1.52, pitch + (e.clientY - ptr[1]) * 0.008));
    ptr = [e.clientX, e.clientY];
    dirty = true;
  };
  el.onpointerup = el.onpointercancel = el.onlostpointercapture = () => (ptr = null);
  el.addEventListener(
    "wheel",
    (e) => {
      e.preventDefault();
      scale = Math.min(
        mode === 2 ? 1.13 : 2,
        Math.max(0.68, scale * Math.exp(-e.deltaY * 0.001)),
      );
      dirty = true;
    },
    { passive: false },
  );
  each("[data-m]", (b) => (b.onclick = () => select(+b.dataset.m)));
  each(
    "[data-d]",
    (b) =>
      (b.onclick = () => {
        $("dur").value = b.dataset.d;
        recalc();
      }),
  );
  each(
    "[data-v]",
    (b) =>
      (b.onclick = () => {
        damp = +b.dataset.v;
        recalc();
      }),
  );
  $("apart").oninput = () => {
    $("seplabel").textContent = $("apart").value + "%";
    core = false;
    $("snap").textContent = "只看内芯";
    dirty = true;
  };
  $("snap").onclick = () => {
    core = !core;
    $("snap").textContent = core ? "显示外壳" : "只看内芯";
    dirty = true;
  };
  $("dur").oninput = () => {
    $("dval").textContent = (Number($("dur").value) / 100).toFixed(2) + " 秒";
    clearTimeout(pending);
    pending = setTimeout(recalc, 110);
  };
  $("scrub").oninput = () => {
    t = Number($("scrub").value) / 600;
    setplay(false);
  };
  $("reset").onclick = reset;
  $("play").onclick = () => {
    if (t >= D + 1.4) t = 0;
    setplay(!playing);
  };
  $("seek").onclick = () => {
    t = peak.t;
    setplay(false);
  };
  $("csv").onclick = () => {
    const csv =
      "time_s,free_deg,locked_deg,flip_s,damping_gmm2_s,yaw_rad,flip_rad,rock_rad,x1_rad,y2_rad,x3_rad\n" +
      series
        .map((x) => [x.t, x.d, x.lock, D, damp, x.yaw, x.B, x.C, x.x, x.y, x.z].join(","))
        .join("\n");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
    a.download = "Tang-" + D + "s-" + damp + ".csv";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  };
  recalc();
  reset();
  requestAnimationFrame(anim);
}
$("about").onclick = () => $("info").showModal();
$("close").onclick = () => $("info").close();
init().catch((e) => {
  $("loading").textContent = "请在启用 WebGL 2 的新版 Chrome 或 Safari 中打开。";
  console.error(e);
});
