const fs = require("fs"),
  load = (f) => fs.readFileSync(f, "utf8");
require("esbuild").buildSync({
  entryPoints: ["view.js"],
  bundle: true,
  minify: true,
  charset: "utf8",
  outfile: "bundle.js",
  target: "es2021",
});
let page = load("index.html")
  .replace("__PAYLOAD__", fs.readFileSync("shape.gz").toString("base64"))
  .replace("__CODE__", () =>
    ("/*! " + load("node_modules/three/LICENSE") + " */\n" + load("bundle.js")).replace(
      /<\/script/gi,
      "<\\/script",
    ),
  );
fs.writeFileSync("../Tang.html", page);
