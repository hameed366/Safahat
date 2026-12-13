// Builds docs/pro/FEATURE_REGISTRY.json from the app source itself (src/safahat.html or a given file):
// modes and their tools, tool names, the tools catalogue, library tools, symbol palettes, constants, stamps, filters,
// guide sections, every sheet (dialog), storage keys and databases. Usage: node tests/feature_registry.mjs [src] [out]
import fs from 'fs'; import vm from 'vm';
const src = fs.readFileSync(process.argv[2] || 'src/safahat.html', 'utf8'), out = process.argv[3] || 'docs/pro/FEATURE_REGISTRY.json';
const lit = name => { const i = src.indexOf(`const ${name}=`); if (i < 0) return null; let j = i + name.length + 7, d = 0, q = null, esc = false;
  for (; j < src.length; j++) { const c = src[j];
    if (q) { if (esc) esc = false; else if (c === '\\') esc = true; else if (c === q) q = null; continue; }
    if (c === '"' || c === "'" || c === '`') { q = c; continue; }
    if (c === '[' || c === '{' || c === '(') d++; else if (c === ']' || c === '}' || c === ')') d--;
    else if ((c === ';' || c === '\n') && d === 0) break; }
  const code = src.slice(i + name.length + 7, j);
  try { return vm.runInNewContext('(' + code + ')', { ic: () => '', ar: x => String(x), esc: x => x, isEN: () => false, Math }); } catch (e) { return { error: String(e).slice(0, 120) }; } };
const MODES = lit('MODES'), TI = lit('TOOL_INFO'), TOOLS = lit('TOOLS'), LTOOLS = lit('LTOOLS'), SYM = lit('SYM_TABS'), CONSTS = lit('CONSTS'), STAMPS = lit('STAMPS'), FILTERS = lit('FILTERS'), GUIDE = lit('GUIDE'), RAD = lit('RAD_TOOLS');
const sheets = [...new Set([...src.matchAll(/\nfunction ([a-zA-Z0-9]+Sheet)\(/g)].map(m => m[1]))].sort();
const keys = [...new Set([...src.matchAll(/'(safahat-[a-z0-9-]+)'/g)].map(m => m[1]))].sort();
const dbs = [...new Set([...src.matchAll(/indexedDB\.open\('([^']+)'(?:,\s*(\d+))?/g)].map(m => m[1] + (m[2] ? '@v' + m[2] : '')))];
const reg = { generated: new Date().toISOString(), source: process.argv[2] || 'src/safahat.html', bytes: src.length,
  modes: (MODES || []).map(m => ({ id: m.id, label: m.label, sub: m.sub, tools: m.tools || [] })),
  tools: Object.entries(TI || {}).map(([id, v]) => ({ id, label: v[1] })),
  toolsCatalogue: (TOOLS || []).map(([g, items]) => ({ group: g, items: items.map(t => ({ id: t[0], label: t[2], what: t[3] })) })),
  libraryTools: (LTOOLS || []).map(t => ({ id: t[0], label: t[3], what: t[4] })),
  radialMenu: (RAD || []).map(t => t[0]),
  symbolPalettes: (SYM || []).map(([n, items]) => ({ tab: n, count: Array.isArray(items) ? items.length : typeof items === 'string' ? items.split(/\s+/).filter(Boolean).length : 'constants' })),
  constants: Array.isArray(CONSTS) ? CONSTS.length : 0, stamps: Array.isArray(STAMPS) ? STAMPS.length : STAMPS, filters: FILTERS && !FILTERS.error ? Object.keys(FILTERS).length || FILTERS.length : FILTERS,
  guideSections: Array.isArray(GUIDE) ? GUIDE.map(g => g.t || g.id) : GUIDE, sheets, storageKeys: keys, databases: dbs };
fs.writeFileSync(out, JSON.stringify(reg, null, 1));
console.log(out, 'modes', reg.modes.length, 'tools', reg.tools.length, 'catalogue', reg.toolsCatalogue.reduce((a, g) => a + g.items.length, 0), 'library', reg.libraryTools.length, 'sheets', sheets.length, 'keys', keys.length, 'dbs', dbs);
