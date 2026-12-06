import { build } from "esbuild";
import { mkdirSync, rmSync } from "node:fs";
import { resolve } from "node:path";

const outdir = resolve("src/regujaga/web/static/motion");
const sourcemap = process.argv.includes("--sourcemap");

rmSync(resolve(outdir, "chunks"), { recursive: true, force: true });
mkdirSync(outdir, { recursive: true });

const result = await build({
  entryPoints: {
    core: "frontend/src/core.js",
    showcase: "frontend/src/showcase.js",
    dashboard: "frontend/src/dashboard-motion.js",
    ops: "frontend/src/ops-motion.js",
  },
  bundle: true,
  splitting: true,
  format: "esm",
  target: ["es2022"],
  outdir,
  minify: true,
  legalComments: "linked",
  sourcemap,
  metafile: true,
  chunkNames: "chunks/[name]-[hash]",
  logLevel: "info",
});

const outputs = Object.entries(result.metafile.outputs)
  .map(([file, meta]) => `  ${file}: ${(meta.bytes / 1024).toFixed(2)} KB`)
  .join("\n");
console.log("ReguJaga motion bundles built:\n" + outputs);
