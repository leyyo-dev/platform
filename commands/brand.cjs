'use strict';
// Generates the leyyo brand files in branding: the SVGs (text outlined from Jost, so no file
// needs the font) and the favicon PNG/ICO files. The measures and colors are described in
// branding/README.md; change them here and run again.
//
//   npm i --no-save opentype.js@1 sharp
//   node commands/brand.cjs [out-dir]
//
// The two Jost fonts (SIL Open Font License) are downloaded from Google Fonts on the first run
// and kept in the temp folder; nothing of them is committed.
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');

function tool(name) {
  try {
    return require(name);
  } catch {
    console.error(`${name} is missing; install it without saving: npm i --no-save opentype.js@1 sharp`);
    process.exit(1);
  }
}
const opentype = tool('opentype.js');
const sharp = tool('sharp');

const OUT = path.resolve(process.argv[2] || path.join(__dirname, '../branding'));
const FONT_DIR = path.join(os.tmpdir(), 'leyyo-brand-fonts');

/** Downloads a static Jost instance (TTF) from Google Fonts once and returns its path. */
function jost(axis, file) {
  const target = path.join(FONT_DIR, file);
  if (!fs.existsSync(target)) {
    fs.mkdirSync(FONT_DIR, { recursive: true });
    const css = execFileSync('curl', ['-sfA', 'Wget/1.21', `https://fonts.googleapis.com/css2?family=Jost:ital,wght@${axis}`]).toString();
    const url = /url\((https:[^)]+\.ttf)\)/.exec(css);
    if (!url) {
      console.error(`no TTF of Jost ${axis} in the Google Fonts answer`);
      process.exit(1);
    }
    execFileSync('curl', ['-sfo', target, url[1]]);
  }
  return target;
}

const ITALIC = opentype.loadSync(jost('1,500', 'Jost-Italic-500.ttf'));
const REGULAR = opentype.loadSync(jost('0,400', 'Jost-Regular-400.ttf'));

const S = 100; // icon size in SVG units
const SLASH_WIDTH = 0.7; // the two slashes span 70% of the icon width
const SLASH_TRACK = -0.06; // tracking between the two slashes, in em
const WORD_TRACK = -0.025; // tracking of the wordmark, in em
const GAP = 0.28 * S; // icon to wordmark
const MOTTO_SIZE = 0.17 * S;
const MOTTO_TOP = 1.16 * S; // cap top of the first motto line
const MOTTO = ['Thin core, growing edges'];
const MOTTO_ONE = 'Thin core, growing edges';

const THEMES = {
  light: { box: '#4F46E5', s1: '#FFFFFF', s2: '#5EEAD4', text: '#0F172A', y1: '#4F46E5', y2: '#14B8A6', motto: '#64748B', mark1: '#4F46E5', mark2: '#14B8A6' },
  dark: { box: '#4F46E5', s1: '#FFFFFF', s2: '#5EEAD4', text: '#F1F5F9', y1: '#818CF8', y2: '#5EEAD4', motto: '#94A3B8', mark1: '#818CF8', mark2: '#5EEAD4' },
  blue: { bg: '#4F46E5', box: '#FFFFFF', s1: '#4F46E5', s2: '#14B8A6', text: '#FFFFFF', y1: '#5EEAD4', y2: '#5EEAD4', motto: '#FFFFFF', mottoOpacity: 0.8 },
  teal: { bg: '#14B8A6', box: '#4F46E5', s1: '#FFFFFF', s2: '#5EEAD4', text: '#FFFFFF', y1: '#4F46E5', y2: '#4F46E5', motto: '#FFFFFF', mottoOpacity: 0.9 },
};

const n = (v) => +v.toFixed(2);

/** Glyph paths of `text` at `size`, with kerning and extra tracking, origin at the baseline. */
function shape(font, text, size, track) {
  const glyphs = font.stringToGlyphs(text);
  const scale = size / font.unitsPerEm;
  let x = 0;
  const parts = glyphs.map((g, i) => {
    const p = g.getPath(x, 0, size);
    const part = { p, ch: text[i] };
    const kern = i < glyphs.length - 1 ? font.getKerningValue(g, glyphs[i + 1]) : 0;
    x += (g.advanceWidth + kern) * scale + (i < glyphs.length - 1 ? track * size : 0);
    return part;
  });
  return parts;
}

function bbox(parts) {
  const b = { x1: Infinity, y1: Infinity, x2: -Infinity, y2: -Infinity };
  for (const { p } of parts) {
    const k = p.getBoundingBox();
    b.x1 = Math.min(b.x1, k.x1); b.y1 = Math.min(b.y1, k.y1);
    b.x2 = Math.max(b.x2, k.x2); b.y2 = Math.max(b.y2, k.y2);
  }
  return b;
}

function d(p, dx, dy) {
  return p.commands.map((c) => {
    const pt = (x, y) => `${n(x + dx)} ${n(y + dy)}`;
    switch (c.type) {
      case 'M': return `M${pt(c.x, c.y)}`;
      case 'L': return `L${pt(c.x, c.y)}`;
      case 'Q': return `Q${pt(c.x1, c.y1)} ${pt(c.x, c.y)}`;
      case 'C': return `C${pt(c.x1, c.y1)} ${pt(c.x2, c.y2)} ${pt(c.x, c.y)}`;
      default: return 'Z';
    }
  }).join('');
}

// The two slashes: scaled so their ink spans SLASH_WIDTH of the icon.
const probe = bbox(shape(ITALIC, '//', 100, SLASH_TRACK));
const slashSize = (100 * SLASH_WIDTH * S) / (probe.x2 - probe.x1);
const slashes = shape(ITALIC, '//', slashSize, SLASH_TRACK);
const sb = bbox(slashes);
const inkH = sb.y2 - sb.y1;
const inkTop = (S - inkH) / 2;

// The wordmark: scaled so its ink (top of l to bottom of y) equals the slash height.
const wprobe = bbox(shape(ITALIC, 'leyyo', 100, WORD_TRACK));
const wordSize = (100 * inkH) / (wprobe.y2 - wprobe.y1);
const word = shape(ITALIC, 'leyyo', wordSize, WORD_TRACK);
const wb = bbox(word);
const wordW = wb.x2 - wb.x1;

function iconPaths(t, x, y, size = S) {
  const k = size / S;
  const dx = x + (S - (sb.x2 - sb.x1)) / 2 - sb.x1;
  const dy = inkTop - sb.y1;
  const g = `<g transform="translate(${n(x)} ${n(y)}) scale(${n(k)})">`;
  return `${g}<rect width="${S}" height="${S}" rx="${0.26 * S}" fill="${t.box}"/>`
    + `<path fill="${t.s1}" d="${d(slashes[0].p, dx - x, dy)}"/>`
    + `<path fill="${t.s2}" d="${d(slashes[1].p, dx - x, dy)}"/></g>`;
}

function markPaths(t, x, y) {
  const dx = x - sb.x1;
  const dy = y - sb.y1;
  return `<path fill="${t.mark1}" d="${d(slashes[0].p, dx, dy)}"/><path fill="${t.mark2}" d="${d(slashes[1].p, dx, dy)}"/>`;
}

function wordPaths(t, x, top) {
  const dx = x - wb.x1;
  const dy = top - wb.y1;
  const color = [t.text, t.text, t.y1, t.y2, t.text];
  return word.map(({ p }, i) => `<path fill="${color[i]}" d="${d(p, dx, dy)}"/>`).join('');
}

function mottoLines(lines, size) {
  const shaped = lines.map((l) => shape(REGULAR, l, size, 0));
  const cap = REGULAR.charToGlyph('T').getBoundingBox().y2 * (size / REGULAR.unitsPerEm);
  const widths = shaped.map((s) => { const b = bbox(s); return b.x2; });
  return { shaped, cap, widths, lh: size * 1.4 };
}

function mottoPaths(t, m, x, top, align = 'left', width = 0) {
  return m.shaped.map((parts, i) => {
    const off = align === 'center' ? (width - m.widths[i]) / 2 : 0;
    const op = t.mottoOpacity ? ` fill-opacity="${t.mottoOpacity}"` : '';
    return parts.map(({ p }) => `<path fill="${t.motto}"${op} d="${d(p, x + off, top + m.cap + i * m.lh)}"/>`).join('');
  }).join('');
}

function svg(w, h, body, title, bg) {
  const back = bg ? `<rect width="${n(w)}" height="${n(h)}" fill="${bg}"/>` : '';
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${n(w)} ${n(h)}" role="img" aria-label="${title}"><title>${title}</title>${back}${body}</svg>\n`;
}

const files = {};
const lockW = S + GAP + wordW;
const wordTop = inkTop;

for (const [name, t] of Object.entries(THEMES)) {
  const pad = t.bg ? 0.5 * S : 0;
  const motto = mottoLines(MOTTO, MOTTO_SIZE);
  const mottoW = Math.max(...motto.widths);
  const mottoH = MOTTO_TOP + motto.cap + (MOTTO.length - 1) * motto.lh + MOTTO_SIZE * 0.3;

  // Lockup: icon and wordmark.
  files[`leyyo-logo-${name}.svg`] = svg(lockW + 2 * pad, S + 2 * pad,
    iconPaths(t, pad, pad) + wordPaths(t, pad + S + GAP, pad + wordTop), 'leyyo', t.bg);

  // Lockup with the motto below the wordmark.
  const mw = Math.max(lockW, S + GAP + mottoW);
  files[`leyyo-logo-motto-${name}.svg`] = svg(mw + 2 * pad, mottoH + 2 * pad,
    iconPaths(t, pad, pad) + wordPaths(t, pad + S + GAP, pad + wordTop)
    + mottoPaths(t, motto, pad + S + GAP, pad + MOTTO_TOP), 'leyyo: Thin core, growing edges', t.bg);

  if (t.bg) continue;

  // Stacked: icon on top, wordmark, motto on one line, centered.
  const one = mottoLines([MOTTO_ONE], MOTTO_SIZE);
  const sw = Math.max(S, wordW, one.widths[0]);
  const wy = 1.24 * S;
  const my = wy + inkH + 0.24 * S;
  files[`leyyo-logo-stacked-${name}.svg`] = svg(sw, my + one.cap + MOTTO_SIZE * 0.3,
    iconPaths(t, (sw - S) / 2, 0) + wordPaths(t, (sw - wordW) / 2, wy)
    + mottoPaths(t, one, 0, my, 'center', sw), 'leyyo: Thin core, growing edges');

  files[`leyyo-wordmark-${name}.svg`] = svg(wordW, inkH, wordPaths(t, 0, 0), 'leyyo');
  files[`leyyo-mark-${name}.svg`] = svg(sb.x2 - sb.x1, inkH, markPaths(t, 0, 0), 'leyyo');
}
files['leyyo-icon.svg'] = svg(S, S, iconPaths(THEMES.light, 0, 0), 'leyyo');
files['leyyo-icon-white.svg'] = svg(S, S, iconPaths({ box: '#FFFFFF', s1: '#4F46E5', s2: '#14B8A6' }, 0, 0), 'leyyo');

fs.mkdirSync(OUT, { recursive: true });
for (const [f, c] of Object.entries(files)) fs.writeFileSync(path.join(OUT, f), c);

// Favicons: PNGs and an ICO holding the 16, 32 and 48 px PNGs.
async function favicons(svgName, suffix) {
  const icon = Buffer.from(files[svgName]);
  const sizes = { [`favicon${suffix}-16.png`]: 16, [`favicon${suffix}-32.png`]: 32, [`favicon${suffix}-48.png`]: 48, [`apple-touch-icon${suffix}.png`]: 180, [`icon${suffix}-512.png`]: 512 };
  const png = {};
  for (const [f, s] of Object.entries(sizes)) {
    png[s] = await sharp(icon, { density: 72 * (s / S) * 4 }).resize(s, s).png().toBuffer();
    if (s !== 48) fs.writeFileSync(path.join(OUT, f), png[s]);
  }
  const ico = [16, 32, 48];
  const head = Buffer.alloc(6 + 16 * ico.length);
  head.writeUInt16LE(0, 0); head.writeUInt16LE(1, 2); head.writeUInt16LE(ico.length, 4);
  let off = head.length;
  ico.forEach((s, i) => {
    const e = 6 + 16 * i;
    head.writeUInt8(s, e); head.writeUInt8(s, e + 1); head.writeUInt8(0, e + 2); head.writeUInt8(0, e + 3);
    head.writeUInt16LE(1, e + 4); head.writeUInt16LE(32, e + 6);
    head.writeUInt32LE(png[s].length, e + 8); head.writeUInt32LE(off, e + 12);
    off += png[s].length;
  });
  fs.writeFileSync(path.join(OUT, `favicon${suffix}.ico`), Buffer.concat([head, ...ico.map((s) => png[s])]));
}

(async () => {
  await favicons('leyyo-icon.svg', '');
  await favicons('leyyo-icon-white.svg', '-white');
  console.log(Object.keys(files).length + ' svg, 8 png, 2 ico');
  console.log(JSON.stringify({ slashSize: n(slashSize), wordSize: n(wordSize), inkH: n(inkH), slashW: n(sb.x2 - sb.x1), wordW: n(wordW) }));
})();
