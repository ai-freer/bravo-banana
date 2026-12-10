#!/usr/bin/env node
/**
 * Scan demos/<slug>/manifest.json, validate cartridge metadata & local assets,
 * and generate demos/registry.json for the Bravo Banana portal.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, "..");
const demosDir = path.join(rootDir, "demos");
const registryPath = path.join(demosDir, "registry.json");

const VALID_FAMILIES = new Set(["spatial", "layers", "tactile", "semantic", "vector"]);
const VALID_CHROMES = new Set(["dark", "light"]);
const VALID_PEEL_MODES = new Set(["layers", "channels"]);

function fail(msg) {
  console.error(`[sync-demos] ERROR: ${msg}`);
  process.exitCode = 1;
}

if (!fs.existsSync(demosDir)) {
  fs.mkdirSync(demosDir, { recursive: true });
}

const entries = fs
  .readdirSync(demosDir, { withFileTypes: true })
  .filter((d) => d.isDirectory() && !d.name.startsWith("."))
  .sort((a, b) => a.name.localeCompare(b.name));

const demos = [];

for (const dir of entries) {
  const folderName = dir.name;
  const demoDir = path.join(demosDir, folderName);
  const manifestFile = path.join(demoDir, "manifest.json");
  if (!fs.existsSync(manifestFile)) {
    console.warn(`[sync-demos] Skipping ${folderName}: missing manifest.json`);
    continue;
  }

  let manifest;
  try {
    manifest = JSON.parse(fs.readFileSync(manifestFile, "utf8"));
  } catch (err) {
    fail(`${folderName}/manifest.json is invalid JSON: ${err.message}`);
    continue;
  }

  for (const key of ["id", "order", "title", "subtitle", "family", "entry", "cover", "stage", "peel"]) {
    if (manifest[key] === undefined || manifest[key] === null || manifest[key] === "") {
      fail(`${folderName}/manifest.json missing required field "${key}"`);
    }
  }

  if (!VALID_FAMILIES.has(manifest.family)) {
    fail(`${folderName}/manifest.json invalid family "${manifest.family}"`);
  }
  if (!manifest.stage || !VALID_CHROMES.has(manifest.stage.chrome)) {
    fail(`${folderName}/manifest.json stage.chrome must be "dark" or "light"`);
  }
  if (!manifest.peel || !VALID_PEEL_MODES.has(manifest.peel.mode)) {
    fail(`${folderName}/manifest.json peel.mode must be "layers" or "channels"`);
  }

  const checkRel = (relPath, label) => {
    const abs = path.join(demoDir, relPath);
    if (!fs.existsSync(abs)) {
      fail(`${folderName}: missing ${label} file "${relPath}"`);
    }
  };

  checkRel(manifest.entry, "entry");
  checkRel(manifest.cover, "cover");
  if (manifest.coverFg) checkRel(manifest.coverFg, "coverFg");

  if (Array.isArray(manifest.peel.items)) {
    for (const item of manifest.peel.items) {
      if (!item.src) {
        fail(`${folderName}: peel item "${item.label || "?"}" missing src`);
      } else {
        checkRel(item.src, `peel asset (${item.label || item.src})`);
      }
    }
  }

  demos.push({
    ...manifest,
    basePath: `demos/${folderName}`
  });
}

demos.sort((a, b) => (a.order ?? 999) - (b.order ?? 999) || a.id.localeCompare(b.id));

if (process.exitCode && process.exitCode !== 0) {
  process.exit(process.exitCode);
}

const payload = {
  generatedAt: new Date().toISOString(),
  count: demos.length,
  demos
};

fs.writeFileSync(registryPath, JSON.stringify(payload, null, 2) + "\n", "utf8");
console.log(`[sync-demos] Registered ${demos.length} demo cartridge(s) -> demos/registry.json`);
