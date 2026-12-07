#!/usr/bin/env node
/**
 * Checks master.twig for the layout structure Salla Twilight requires:
 * the head/body lifecycle hooks, the content/styles/scripts blocks, and the
 * header and footer component includes.
 *
 * Mirrors the reference layout in SallaApp/theme-raed
 * (src/views/layouts/master.twig) and
 * https://docs.salla.dev/twilight-engine/master-layouts
 */
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const masterPath = path.join(root, 'src', 'views', 'layouts', 'master.twig');
const master = fs.readFileSync(masterPath, 'utf8');

const required = [
  ["{% hook 'head:start' %}", 'head start hook'],
  ['{% hook head %}', 'head hook (SEO meta)'],
  ["{% hook 'head:end' %}", 'head end hook'],
  ["{% hook 'body:start' %}", 'body start hook'],
  ["{% hook 'body:end' %}", 'body end hook'],
  ['{% block styles %}', 'styles block'],
  ['{% block content %}', 'content block'],
  ['{% block scripts %}', 'scripts block'],
  ["{% component 'header.header' %}", 'header component'],
  ["{% component 'footer.footer' %}", 'footer component'],
];

const missing = required.filter(([needle]) => !master.includes(needle)).map(([, label]) => label);

if (missing.length) {
  console.error(`FATAL: master.twig is missing: ${missing.join(', ')}`);
  process.exit(1);
}

// Direction binding: the document must carry dir= and derive it from the theme/user language.
if (!/dir="\{\{/.test(master)) {
  console.error('FATAL: master.twig <html> has no dynamic dir attribute (RTL/LTR).');
  process.exit(1);
}

console.log('Salla master layout hooks verification PASSED.');
