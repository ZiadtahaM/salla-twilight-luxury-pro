#!/usr/bin/env node
/**
 * Validates twilight.json against the Salla Twilight schema:
 * required root keys, and every component path resolving to a real Twig file.
 *
 * Salla component paths use dotted notation ("home.custom-slider"), which maps
 * to src/views/components/home/custom-slider.twig. See
 * https://docs.salla.dev/twilight-engine/twilight-json
 */
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const raw = fs.readFileSync(path.join(root, 'twilight.json'), 'utf8');

let data;
try {
  data = JSON.parse(raw);
} catch (err) {
  console.error('Syntax Error in twilight.json:', err.message);
  process.exit(1);
}

const required = ['version', 'theme_name', 'repo_url', 'support_url', 'components'];
const missing = required.filter((key) => !data[key]);
if (missing.length) {
  console.error(`Missing mandatory root key(s): ${missing.join(', ')}`);
  process.exit(1);
}

if (!Array.isArray(data.components) || data.components.length === 0) {
  console.error('"components" must be a non-empty array.');
  process.exit(1);
}

const componentDir = path.join(root, 'src', 'views', 'components');
let failed = false;

for (const comp of data.components) {
  const id = comp.path || comp.name || '(unnamed)';

  if (!comp.path) {
    console.error(`Component [${id}] has no path.`);
    failed = true;
    continue;
  }

  // "home.custom-slider" -> src/views/components/home/custom-slider.twig
  const file = path.join(componentDir, `${comp.path.split('.').join(path.sep)}.twig`);
  if (!fs.existsSync(file)) {
    console.error(`Component [${id}] points to non-existent Twig file: ${path.relative(root, file)}`);
    failed = true;
  }

  if (!Array.isArray(comp.fields) || comp.fields.length === 0) {
    console.error(`Component [${id}] lacks a fields definition.`);
    failed = true;
  }

  if (!comp.title) {
    console.error(`Component [${id}] has no title.`);
    failed = true;
  }
}

if (failed) process.exit(1);
console.log(`twilight.json schema invariants PASSED (${data.components.length} components).`);
