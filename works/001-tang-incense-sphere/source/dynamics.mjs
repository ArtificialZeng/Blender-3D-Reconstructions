// 3 moving bodies about a common fixed point. Units: gram, millimetre, second, radian.
// The prescribed shell rotation is Rz(yaw) Ry(flip) Rx(rock). Pins are local X,Y,X.
// Project each body's angular momentum balance on every upstream pin.
const add = (a, b) => a.map((n, j) => n + b[j]),
  sub = (a, b) => a.map((n, j) => n - b[j]),
  mul = (a, k) => a.map((n) => n * k),
  dot = (a, b) => a.reduce((v, n, j) => v + n * b[j], 0),
  cross = ([x, y, z], [X, Y, Z]) => [y * Z - z * Y, z * X - x * Z, x * Y - y * X],
  zero = () => [0, 0, 0],
  X = [1, 0, 0],
  Y = [0, 1, 0],
  Z = [0, 0, 1],
  { sin, cos, PI } = Math;
function solve(A, b) {
  const [i, j, k] = A,
    inv = 1 / dot(i, cross(j, k));
  return [dot(b, cross(j, k)), dot(b, cross(k, i)), dot(b, cross(i, j))].map((v) => v * inv);
}
export function shell(t, D) {
  let x = Math.min(1, Math.max(0, t / D)),
    u = x * x * x * (10 + x * (-15 + 6 * x)),
    v = (30 * x * x * (1 - x) ** 2) / D,
    a = (60 * x * (1 - x) * (1 - 2 * x)) / (D * D);
  const wave = (r, k) => [
    r * sin(k * u),
    r * k * v * cos(k * u),
    r * k * (a * cos(k * u) - k * v * v * sin(k * u)),
  ];
  return [wave(0.28, PI), [PI * u, PI * v, PI * a], wave(0.53, 2 * PI)];
}
function f(t, q, D, damp, cm) {
  let e = [X, Y, Z],
    w = zero(),
    acc = zero(),
    axes = [],
    A = [zero(), zero(), zero()],
    b = mul(q.slice(3), -damp);
  function turn(i, [a, v, g]) {
    let axis = e[i],
      j = (i + 1) % 3,
      k = (i + 2) % 3,
      h = e[j],
      r = e[k];
    acc = add(acc, add(mul(axis, g), mul(cross(w, axis), v)));
    w = add(w, mul(axis, v));
    e[j] = add(mul(h, cos(a)), mul(r, sin(a)));
    e[k] = sub(mul(r, cos(a)), mul(h, sin(a)));
    return axis;
  }
  shell(t, D).forEach((item, k) => turn(2 - k, item));
  for (let i = 0; i < 3; i++) {
    axes.push(turn(i % 2, [q[i], q[i + 3], 0]));
    let [I, J] = [
        [435, 870],
        [237, 474],
        [790, 770],
      ][i],
      z = e[2];
    const inertia = (a) => add(mul(a, I), mul(z, (J - I) * dot(z, a)));
    let res = add(inertia(acc), cross(w, inertia(w)));
    if (i === 2) res = sub(res, mul(cross(z, Z), 6 * 9810 * cm));
    for (let j = 0; j <= i; j++) {
      b[j] -= dot(axes[j], res);
      for (let k = 0; k <= i; k++) A[j][k] += dot(axes[j], inertia(axes[k]));
    }
  }
  return q.slice(3).concat(solve(A, b));
}
export function output(t, q, D) {
  const [yaw, B, C] = shell(t, D).map((a) => a[0]),
    [x, y, z] = q;
  const tilt = (v) => (Math.acos(Math.min(1, Math.max(-1, v))) * 180) / PI;
  const d = tilt(
    -sin(B) * sin(y) * cos(z) + cos(B) * (cos(C + x) * cos(y) * cos(z) - sin(C + x) * sin(z)),
  );
  return { t, yaw, B, C, x, y, z, d, lock: tilt(cos(B) * cos(C)) };
}
export function run(D = 3.6, damp = 1450, cm = 6, hz = 600, rest = 1.4) {
  let q = zero().concat(zero()),
    out = [],
    h = 1 / hz;
  for (let i = 0; i <= Math.round((D + rest) * hz); i++) {
    const t = i * h;
    out.push(output(t, q, D));
    let k1 = f(t, q, D, damp, cm),
      k2 = f(t + h / 2, add(q, mul(k1, h / 2)), D, damp, cm),
      k3 = f(t + h / 2, add(q, mul(k2, h / 2)), D, damp, cm),
      k4 = f(t + h, add(q, mul(k3, h)), D, damp, cm);
    q = add(q, mul(add(add(k1, k4), mul(add(k2, k3), 2)), h / 6));
  }
  return out;
}
