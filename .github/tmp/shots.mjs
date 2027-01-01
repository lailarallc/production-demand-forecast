// Temporary branch check: screenshots at 375 and 1440, no sideways scroll, and each page's flow.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/')('playwright-core');
const cfg = JSON.parse(fs.readFileSync('.github/tmp/shots.json', 'utf8'));
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };
let base = cfg.base;
if (!base) {
	const root = path.resolve(cfg.dir);
	http.createServer((q, r) => {
		const u = decodeURIComponent(new URL(q.url, 'http://x').pathname);
		const f = [u, u + '.html', u + '/index.html'].map((x) => path.join(root, x)).find((x) => fs.existsSync(x) && fs.statSync(x).isFile());
		if (!f) { r.writeHead(404); return r.end('missing'); }
		r.writeHead(200, { 'content-type': types[path.extname(f)] ?? 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
	}).listen(4199);
	base = 'http://localhost:4199';
}
fs.mkdirSync('shots', { recursive: true });
const b = await chromium.launch(); let bad = 0;
const say = (ok, m) => { console.log((ok ? 'PASS ' : 'FAIL ') + m); if (!ok) bad++; };
for (const p of cfg.pages) for (const w of [375, 1440]) {
	const c = await b.newContext({ viewport: { width: w, height: w === 375 ? 812 : 900 } });
	const g = await c.newPage(); const errs = []; g.on('pageerror', (e) => errs.push(e.message));
	await g.goto(base + p.url, { waitUntil: 'load' }); await g.waitForTimeout(p.wait ?? 1500);
	const sw = await g.evaluate(() => document.documentElement.scrollWidth);
	say(sw <= w, `${p.name} at ${w}: content ${sw}px wide`); say(!errs.length, `${p.name} at ${w}: no script errors ${errs.join(' | ')}`);
	await g.screenshot({ path: `shots/${p.name}-${w}.png` });
	if (p.full) await g.screenshot({ path: `shots/${p.name}-${w}-full.png`, fullPage: true });
	if (p.pdf && w === 1440) {
		const buf = await g.pdf({ path: `shots/${p.name}.pdf`, preferCSSPageSize: true });
		const n = (buf.toString('latin1').match(/\/Type\s*\/Page\b/g) ?? []).length; say(n === 1, `${p.name}: prints on ${n} page(s)`);
	}
	await c.close();
}
for (const f of cfg.flows ?? []) {
	const c = await b.newContext({ viewport: { width: 1440, height: 900 }, permissions: ['clipboard-read', 'clipboard-write'] });
	const g = await c.newPage(); await g.goto(base + f.url, { waitUntil: 'load' }); await g.waitForTimeout(1500);
	for (const s of f.steps) { if (s.select) await g.selectOption(s.select, s.value); else if (s.fill) await g.fill(s.fill, s.value); else await g.locator(s.click).first().click(); await g.waitForTimeout(400); }
	const before = await g.locator(f.read).allInnerTexts();
	await g.click('button:has-text("Copy link to this view")'); await g.waitForTimeout(400);
	const link = await g.evaluate(() => navigator.clipboard.readText());
	say((await g.locator('[role=status]').allInnerTexts()).some((t) => t.includes('Link copied')), `${f.name}: says the link was copied`);
	const h = await c.newPage(); await h.goto(link, { waitUntil: 'load' }); await h.waitForTimeout(1500);
	const after = await h.locator(f.read).allInnerTexts();
	say(before.length > 0 && JSON.stringify(before) === JSON.stringify(after), `${f.name}: ${link} opens the same view: ${JSON.stringify(after).slice(0, 160)}`);
	await h.goto('about:blank'); await h.goto(base + f.url + f.unknown, { waitUntil: 'load' }); await h.waitForTimeout(1500);
	const body = await h.innerText('body'); say(/does not recognize|does not have/.test(body), `${f.name}: an unknown setting gets a note`);
	const nc = await b.newContext(); const d = await nc.newPage(); await d.addInitScript(() => { Object.defineProperty(navigator, 'clipboard', { value: { writeText: () => Promise.reject(new Error('no')) } }); });
	await d.goto(base + f.url, { waitUntil: 'load' }); await d.waitForTimeout(1200); await d.click('button:has-text("Copy link to this view")'); await d.waitForTimeout(300);
	say((await d.locator('[role=status]').allInnerTexts()).some((t) => t.includes('Copy failed')), `${f.name}: says when the copy failed`);
	await nc.close(); await c.close();
}
await b.close(); process.exit(bad ? 1 : 0);
