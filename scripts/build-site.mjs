import { cpSync, readFileSync, rmSync } from "node:fs";
import { join, relative, sep } from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("..", import.meta.url));
const output = join(root, "dist");
const registry = JSON.parse(readFileSync(join(root, "demos/registry.json"), "utf8"));

function copySitePath(path) {
  const source = join(root, path);
  cpSync(source, join(output, path), {
    recursive: true,
    filter: (file) => !relative(source, file).split(sep).some((part) => part.startsWith(".")),
  });
}

rmSync(output, { recursive: true, force: true });
for (const path of ["index.html", "favicon.ico", "favicon.svg", "social-preview-v2.jpg", "shell", "demos/registry.json"]) {
  copySitePath(path);
}

for (const demo of registry.demos) {
  copySitePath(join(demo.basePath, "manifest.json"));
  copySitePath(join(demo.basePath, demo.entry));
  copySitePath(join(demo.basePath, demo.cover));
  if (demo.coverFg) copySitePath(join(demo.basePath, demo.coverFg));
  copySitePath(join(demo.basePath, "assets"));
}

console.log(`Packaged ${registry.demos.length} demos in dist/`);
