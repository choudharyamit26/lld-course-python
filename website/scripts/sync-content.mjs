// Builds the Starlight content from the Markdown files that live next to the
// code (README.md in every chapter, CHEATSHEET.md, ...). The repo stays the single
// source of truth; the generated pages are git-ignored.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const OUT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'src', 'content', 'docs');
const BASE = '/lld-course-python';
const GH = 'https://github.com/choudharyamit26/lld-course-python';
const BRANCH = 'main';

const PARTS = {
  part1_game_engine: 'part1-game-engine',
  part2_machine_coding: 'part2-machine-coding',
  part3_live_classes: 'part3-practice',
};

// source (relative to repo root, forward slashes) -> { slug, order }
const pages = new Map();
function add(src, slug, order) { pages.set(src, { slug, order }); }

add('CHEATSHEET.md', 'cheatsheet', 1);
for (const [dir, slugDir] of Object.entries(PARTS)) {
  add(`${dir}/README.md`, `${slugDir}`, 0);
  const full = path.join(ROOT, dir);
  for (const sub of fs.readdirSync(full).sort()) {
    const readme = path.join(full, sub, 'README.md');
    if (fs.existsSync(readme)) {
      const num = parseInt(sub.match(/^(?:ch)?(\d+)/)?.[1] ?? '99', 10);
      add(`${dir}/${sub}/README.md`, `${slugDir}/${sub.replace(/_/g, '-')}`, num);
    }
  }
}

// start clean: remove generated output only
for (const slugDir of [...Object.values(PARTS)]) fs.rmSync(path.join(OUT, slugDir), { recursive: true, force: true });
fs.rmSync(path.join(OUT, 'cheatsheet.md'), { force: true });

const IMG = /\.(png|jpe?g|gif|svg|webp)$/i;

function rewriteLinks(text, srcFile, outDir) {
  const srcDir = path.posix.dirname(srcFile);
  let inFence = false;
  return text.split('\n').map((line) => {
    if (/^\s*(```|~~~)/.test(line)) { inFence = !inFence; return line; }
    if (inFence) return line;
    return line.replace(/(!?)\[([^\]]*)\]\(([^)\s]+)((?:\s+"[^"]*")?)\)/g, (m, bang, label, url, title) => {
      if (/^(https?:|mailto:|#)/.test(url)) return m;
      const [rawPath, frag] = url.split('#');
      const resolved = path.posix.normalize(path.posix.join(srcDir, decodeURI(rawPath)));
      const hash = frag ? `#${frag}` : '';
      if (pages.has(resolved)) return `${bang}[${label}](${BASE}/${pages.get(resolved).slug}/${hash}${title})`;
      const abs = path.join(ROOT, resolved);
      if (!fs.existsSync(abs)) return m;
      if (IMG.test(resolved)) {
        fs.mkdirSync(outDir, { recursive: true });
        fs.copyFileSync(abs, path.join(outDir, path.basename(resolved)));
        return `${bang}[${label}](./${path.basename(resolved)}${title})`;
      }
      const kind = fs.statSync(abs).isDirectory() ? 'tree' : 'blob';
      return `${bang}[${label}](${GH}/${kind}/${BRANCH}/${resolved}${hash}${title})`;
    });
  }).join('\n');
}

for (const [src, { slug, order }] of pages) {
  const raw = fs.readFileSync(path.join(ROOT, src), 'utf8').replace(/\r\n/g, '\n');
  const m = raw.match(/^#\s+(.+)\n/);
  const title = m ? m[1].trim() : slug;
  let body = m ? raw.slice(m[0].length) : raw;
  const isIndex = !/\/ch\d+|\/0\d_/.test(slug) && slug !== 'cheatsheet';
  const outFile = slug === 'cheatsheet' ? path.join(OUT, 'cheatsheet.md') : path.join(OUT, slug, 'index.md');
  body = rewriteLinks(body, src, path.dirname(outFile));
  const dirOnGh = path.posix.dirname(src);
  const footer = slug === 'cheatsheet'
    ? ''
    : `\n\n---\n\n[Browse this section's code on GitHub](${GH}/tree/${BRANCH}/${dirOnGh})\n`;
  const fm = `---\ntitle: ${JSON.stringify(title)}\nsidebar:\n  order: ${order}\n---\n\n`;
  fs.mkdirSync(path.dirname(outFile), { recursive: true });
  fs.writeFileSync(outFile, fm + body.trimStart() + footer);
}
console.log(`sync-content: wrote ${pages.size} pages`);
