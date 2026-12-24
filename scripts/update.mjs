// Refreshes the two live parts of the README: the question of the day and the merged pull requests.
// Runs every morning from .github/workflows/refresh.yml. No dependencies.
//
//   GITHUB_TOKEN=$(gh auth token) node scripts/update.mjs
import fs from 'node:fs';

const USER = 'paulosouza9';
const root = new URL('..', import.meta.url);
const read = (f) => fs.readFileSync(new URL(f, root), 'utf8');
const write = (f, s) => fs.writeFileSync(new URL(f, root), s);
const xml = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const md = (s) => xml(s).replace(/[\\`*_[\]|~]/g, '\\$&').replace(/@/g, '@<!-- -->');

function section(readme, name, body) {
  const [open, close] = [`<!-- ${name}:start -->`, `<!-- ${name}:end -->`];
  const a = readme.indexOf(open), b = readme.indexOf(close);
  if (a < 0 || b < a) throw new Error(`README.md has no ${name} section`);
  return `${readme.slice(0, a + open.length)}\n${body}\n${readme.slice(b)}`;
}

// ── Question of the day ─────────────────────────────────────────────────────────────────────────
function question(day) {
  const lessons = JSON.parse(read('data/lessons.json'));
  const { q, a, why } = lessons[day % lessons.length];
  const [right] = a;
  // The right answer comes first in the file; its place on the page moves with the day.
  const turn = (day * 7 + Math.floor(day / lessons.length)) % a.length;
  const answers = [...a.slice(turn), ...a.slice(0, turn)];
  const row = (text) => `<details><summary>${xml(text)}</summary><blockquote>${text === right ? `<b>Right.</b> ${xml(why)}` : 'Not that one. Try another.'}</blockquote></details>`;
  return `\n**${md(q)}**\n\n${answers.map(row).join('\n')}\n`;
}

// ── Merged pull requests in other people's projects ─────────────────────────────────────────────
async function mergedPullRequests() {
  const found = [];
  for (let page = 1; page <= 10; page++) {
    const query = new URLSearchParams({ q: `is:pr is:merged is:public author:${USER} -user:${USER}`, per_page: 100, page });
    const res = await fetch(`https://api.github.com/search/issues?${query}`, {
      headers: { accept: 'application/vnd.github+json', 'user-agent': 'profile-readme', ...(process.env.GITHUB_TOKEN && { authorization: `Bearer ${process.env.GITHUB_TOKEN}` }) },
    });
    if (!res.ok) throw new Error(`GitHub search answered ${res.status}`);
    const { items, incomplete_results: partial } = await res.json();
    if (partial) throw new Error('GitHub search returned partial results');
    found.push(...items);
    if (items.length < 100) break;
  }
  if (!found.length) throw new Error('GitHub search found nothing, so the README stays as it is');
  return found.map((p) => ({ repo: p.repository_url.split('/').slice(-2).join('/'), title: p.title, url: p.html_url, at: p.pull_request.merged_at }))
    .sort((x, y) => y.at.localeCompare(x.at));
}

const byProject = (prs) => Object.entries(Object.groupBy(prs, (p) => p.repo)).map(([repo, list]) => ({ repo, n: list.length }))
  .sort((x, y) => y.n - x.n || x.repo.localeCompare(y.repo));

// One square is one pull request. Past the point where squares get too small, a row becomes a bar.
function chart(projects, { width, pad, label, row, font }) {
  const shown = projects.slice(0, 12), rest = projects.slice(12);
  if (rest.length) shown.push({ repo: `${rest.length} more ${rest.length === 1 ? 'project' : 'projects'}`, n: rest.reduce((s, p) => s + p.n, 0) });
  const stacked = !label, x0 = pad + label, room = width - x0 - pad - 40;
  const pitch = Math.min(17, room / Math.max(...shown.map((p) => p.n))), cell = pitch - Math.min(3, pitch * 0.2);
  const height = pad * 2 + shown.length * row - (stacked ? 10 : row - 14);
  const rows = shown.map(({ repo, n }, r) => {
    const y = pad + r * row, sy = stacked ? y + 12 : y, name = repo.includes('/') ? repo.split('/') : ['', repo];
    const marks = pitch < 5
      ? `<path class="s" d="M${x0} ${sy}h${(n * pitch).toFixed(1)}v14h-${(n * pitch).toFixed(1)}z"/>`
      : Array.from({ length: n }, (_, k) => `<path class="s" style="animation-delay:${(k * 0.05 + r * 0.09).toFixed(2)}s" d="M${(x0 + k * pitch).toFixed(1)} ${sy}h${cell.toFixed(1)}v${cell.toFixed(1)}h-${cell.toFixed(1)}z"/>`).join('');
    const text = `<text x="${pad}" y="${stacked ? y + 4 : y + 12}">${name[0] ? `<tspan class="o">${xml(name[0])}/</tspan>` : ''}${xml(name[1])}</text>`;
    return `<g>${text}${marks}<text class="n" x="${(x0 + n * pitch + 7).toFixed(1)}" y="${(sy + (pitch < 5 ? 14 : cell) / 2 + font * 0.36).toFixed(1)}">${n}</text></g>`;
  });
  const total = projects.reduce((s, p) => s + p.n, 0);
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" role="img"><title>${total} merged pull requests in ${projects.length} projects</title>`
    + `<style>text{font:600 ${font}px -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;fill:#fff}.o{font-weight:400;fill:#cdc9ff}.n{font-variant-numeric:tabular-nums}`
    + `.s{fill:#ffd23f;animation:glint 7s linear infinite}@keyframes glint{0%,9%,100%{fill:#ffd23f}4%{fill:#fff}}@media (prefers-reduced-motion:reduce){.s{animation:none}}</style>`
    + `<path fill="#3a2bff" d="M0 0h${width}v${height}H0z"/>${rows.join('')}</svg>\n`;
}

function merged(prs, projects) {
  const link = (repo) => `https://github.com/${repo}/pulls?q=${encodeURIComponent(`is:pr is:merged author:${USER}`)}`;
  const all = `https://github.com/search?type=pullrequests&q=${encodeURIComponent(`is:pr is:merged author:${USER} -user:${USER}`)}`;
  const alt = `One square per merged pull request: ${projects.map((p) => `${p.repo} ${p.n}`).join(', ')}.`;
  return `
## ${prs.length} pull requests merged into other people's projects

<a href="${xml(all)}"><picture><source media="(max-width: 600px)" srcset="assets/merged-phone.svg"><img src="assets/merged.svg" width="100%" align="top" alt="${xml(alt)}"></picture></a>

One square is one merged pull request, in ${projects.map((p) => `[${md(p.repo.split('/')[1])}](${link(p.repo)})`).join(', ').replace(/, ([^,]*)$/, ' and $1')}.

The latest three:

${prs.slice(0, 3).map((p) => `- [${md(p.title)}](${p.url}) in ${md(p.repo)}`).join('\n')}
`;
}

const day = Math.floor(Date.now() / 86_400_000);
const prs = await mergedPullRequests();
const projects = byProject(prs);
write('assets/merged.svg', chart(projects, { width: 846, pad: 36, label: 290, row: 30, font: 15 }));
write('assets/merged-phone.svg', chart(projects, { width: 380, pad: 24, label: 0, row: 46, font: 14 }));
let readme = read('README.md');
readme = section(readme, 'question', question(day));
readme = section(readme, 'merged', merged(prs, projects));
write('README.md', readme);
console.log(`${prs.length} merged pull requests in ${projects.length} projects; question ${day % JSON.parse(read("data/lessons.json")).length + 1}`);
