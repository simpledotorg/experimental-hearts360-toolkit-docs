// Checks every internal link and anchor in the built site (dist/).
//
// The pages link to each other with relative links, so that the same build
// works at any base path. starlight-links-validator only checks absolute
// links, so this script checks the rest: it resolves each href against the
// page it is on, then checks that the target file exists and, for a link
// with #anchor, that the target page has an element with that id.
//
// Run after a build:  npm run build && npm run check-links
// With a base path:   BASE=/toolkit npm run build && BASE=/toolkit npm run check-links
import { readdirSync, readFileSync, statSync, existsSync } from 'node:fs';
import { join, relative, sep } from 'node:path';

const dist = new URL('../dist/', import.meta.url).pathname;
const base = ('/' + (process.env.BASE ?? '/').replace(/^\/+|\/+$/g, '') + '/').replace('//', '/');

function walk(dir) {
	return readdirSync(dir).flatMap((name) => {
		const path = join(dir, name);
		return statSync(path).isDirectory() ? walk(path) : [path];
	});
}

const pages = walk(dist).filter((f) => f.endsWith('.html'));
const idCache = new Map();

function idsOf(file) {
	if (!idCache.has(file)) {
		const html = readFileSync(file, 'utf8');
		idCache.set(file, new Set([...html.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1])));
	}
	return idCache.get(file);
}

/** URL path of a built page, for example /fix/file-errors/ (with the base). */
function urlOf(file) {
	const rel = relative(dist, file).split(sep).join('/');
	const path = rel.endsWith('index.html') ? rel.slice(0, -'index.html'.length) : rel;
	return base + path;
}

/** The file in dist/ that serves a URL path, or null. */
function fileFor(pathname) {
	if (!pathname.startsWith(base)) return null;
	const rel = decodeURIComponent(pathname.slice(base.length));
	const candidates = rel === '' || rel.endsWith('/') ? [join(dist, rel, 'index.html')] : [join(dist, rel), join(dist, rel, 'index.html')];
	return candidates.find((c) => existsSync(c) && statSync(c).isFile()) ?? null;
}

const problems = [];
let checked = 0;

for (const file of pages) {
	const html = readFileSync(file, 'utf8');
	const pageUrl = new URL(urlOf(file), 'https://example.invalid');
	const links = [
		...[...html.matchAll(/<a\s[^>]*?href="([^"]*)"/g)].map((m) => m[1]),
		...[...html.matchAll(/<(?:video|source)\s[^>]*?src="([^"]*)"/g)].map((m) => m[1]),
	];
	for (const raw of links) {
		const href = raw.replace(/&amp;/g, '&');
		if (/^(https?:|mailto:|tel:|javascript:|data:)/i.test(href) || href === '') continue;
		const url = new URL(href, pageUrl);
		if (url.origin !== pageUrl.origin) continue;
		checked++;
		const target = fileFor(url.pathname);
		const where = urlOf(file);
		if (!target) {
			problems.push(`${where}: ${raw} -> ${url.pathname} does not exist`);
			continue;
		}
		const hash = decodeURIComponent(url.hash.slice(1));
		if (hash && target.endsWith('.html') && !idsOf(target).has(hash)) {
			problems.push(`${where}: ${raw} -> no element with id "${hash}" on ${url.pathname}`);
		}
	}
}

console.log(`Checked ${checked} internal links on ${pages.length} pages (base ${base}).`);
if (problems.length) {
	console.log(`${problems.length} broken:`);
	for (const p of problems) console.log('  ' + p);
	process.exit(1);
}
console.log('All internal links and anchors resolve.');
