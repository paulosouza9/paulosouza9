// Renders the 3D letters (P and O) to looping WebP files plus a still for people who prefer less motion.
//   node studio/letters.mjs            needs playwright-core (PLAYWRIGHT=/path/to/index.mjs) and Python with Pillow
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { execFileSync } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const { chromium } = await import(process.env.PLAYWRIGHT || 'playwright-core');
const here = path.dirname(fileURLToPath(import.meta.url)), out = path.join(here, '../assets/hero');
const FRAMES = Number(process.env.FRAMES) || 72, FPS = 18, SIZE = 440;
const browser = await chromium.launch({ args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
const page = await browser.newPage(); page.on('console', (m) => console.log(m.text()));
await page.goto('file://' + path.join(here, 'letters.html'));
for (const k of ['p', 'o']) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), `letter-${k}-`));
  for (let i = 0; i < FRAMES; i++) fs.writeFileSync(path.join(dir, `${String(i).padStart(3, '0')}.png`), Buffer.from((await page.evaluate(([k, t]) => window.draw(k, t), [k, i / FRAMES])).split(',')[1], 'base64'));
  console.log(execFileSync('python3', [path.join(here, 'webp.py'), dir, path.join(out, `${k}.webp`), path.join(out, `${k}-still.webp`), SIZE, SIZE, FPS].map(String)).toString().trim());
  fs.rmSync(dir, { recursive: true });
}
await browser.close();
