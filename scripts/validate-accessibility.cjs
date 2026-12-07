#!/usr/bin/env node
/**
 * Static accessibility audit: every home component that renders an image must
 * carry alt text, and every section landmark must carry an aria-label.
 */
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const componentsDir = path.join(root, 'src', 'views', 'components', 'home');

let failed = false;
let checked = 0;

for (const name of fs.readdirSync(componentsDir).filter((f) => f.endsWith('.twig'))) {
  const file = path.join(componentsDir, name);
  const twig = fs.readFileSync(file, 'utf8');
  checked += 1;

  if (/<img\b/.test(twig) && !/\balt=/.test(twig)) {
    console.error(`FATAL: ${name} renders an <img> without an alt attribute.`);
    failed = true;
  }

  if (/<section\b/.test(twig) && !/\baria-label=/.test(twig)) {
    console.error(`FATAL: ${name} has a <section> without an aria-label.`);
    failed = true;
  }
}

if (failed) process.exit(1);
console.log(`Accessibility static audit PASSED (${checked} home components).`);
