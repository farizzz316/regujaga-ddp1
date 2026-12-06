import { build } from "esbuild";
import { mkdirSync, mkdtempSync, readdirSync, renameSync, rmSync, writeFileSync } from "node:fs";
import { basename, dirname, join, resolve } from "node:path";

const outdir = resolve("src/regujaga/web/static/motion");
const sourcemap = process.argv.includes("--sourcemap");

const chunkDir = resolve(outdir, "chunks");
mkdirSync(chunkDir, { recursive: true });
mkdirSync(outdir, { recursive: true });

const result = await build({
  entryPoints: {
    core: "frontend/src/core.js",
    showcase: "frontend/src/showcase.js",
    dashboard: "frontend/src/dashboard-motion.js",
    ops: "frontend/src/ops-motion.js",
  },
  bundle: true,
  write: false,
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

// Write complete files before replacing entrypoints which import shared chunks.
const scratch = mkdtempSync(join(outdir, ".build-"));
try {
  const chunks = result.outputFiles.filter(file => dirname(file.path) === chunkDir);
  const entries = result.outputFiles.filter(file => dirname(file.path) !== chunkDir);
  for (const file of [...chunks, ...entries]) {
    const temp = join(scratch, basename(file.path));
    writeFileSync(temp, file.contents);
    renameSync(temp, file.path);
  }
  const generated = new Set(chunks.map(file => basename(file.path)));
  for (const name of readdirSync(chunkDir)) {
    if (!generated.has(name)) rmSync(join(chunkDir, name));
  }
} finally {
  rmSync(scratch, { recursive: true, force: true });
}

const outputs = Object.entries(result.metafile.outputs)
  .map(([file, meta]) => `  ${file}: ${(meta.bytes / 1024).toFixed(2)} KB`)
  .join("\n");
console.log("ReguJaga motion bundles built:\n" + outputs);
