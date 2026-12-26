import { run } from "./dynamics.mjs";
import fs from "node:fs";
let results = [],
  o = {};
for (let D of [3.6, 1.2, 0.6, 0.36, 0.24, 0.18]) {
  for (let [d, c, h] of [
    [1450, 6, 600],
    [1450, 6, 1200],
    [725, 6, 600],
    [2900, 6, 600],
    [1450, 4, 600],
    [1450, 7, 600],
  ]) {
    let S = run(D, d, c, h),
      peak = S.reduce((a, b) => (a.d > b.d ? a : b));
    results.push([D, d, c, h, peak.d, peak.t, S.at(-1).d]);
    if (d == 1450 && c == 6 && h == 600) {
      console.log(D, peak.d, peak.t, S.at(-1).d);
      o[D] = S;
    }
  }
}
fs.writeFileSync("series.json", JSON.stringify(o));
fs.writeFileSync(
  "sweep.csv",
  "flip_s,damping_g_mm2_per_s,COM_mm,Hz,max_tilt_deg,peak_s,tilt_at_end_of_1.4s_rest_deg\n" +
    results.map((a) => a.join(",")).join("\n"),
);

// Keep the two human-readable time series synchronized with the Blender inputs.
for (const duration of ["0.24", "3.6"]) {
  const header = "time_s,yaw_rad,flip_rad,rock_rad,x1_rad,y2_rad,x3_rad,free_deg,locked_deg";
  const rows = o[duration].map(({ t, yaw, B, C, x, y, z, d, lock }) =>
    [t, yaw, B, C, x, y, z, d, lock].join(","),
  );
  fs.writeFileSync(`baseline_${duration}s.csv`, [header, ...rows].join("\n") + "\n");
}
