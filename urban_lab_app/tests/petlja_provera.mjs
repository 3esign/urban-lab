#!/usr/bin/env node
/**
 * Urban Lab — deterministička, samo-čitajuća provera kruga petlje (0 izmena na disku).
 * Pokretanje: node urban_lab_app/tests/petlja_provera.mjs
 * Izlaz 0 = PROVERA PROLAZI; izlaz 1 = PROVERA PALA.
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const greske = [];
const ok = [];

function check(label, cond, detail = '') {
  if (cond) ok.push(label);
  else greske.push(label + (detail ? ': ' + detail : ''));
}

function readJson(rel) {
  const full = path.join(ROOT, rel);
  try {
    return JSON.parse(fs.readFileSync(full, 'utf8').replace(/^\uFEFF/, ''));
  } catch (e) {
    greske.push('Neispravan JSON ' + rel + ': ' + e.message);
    return null;
  }
}

function checkJsonl(rel) {
  const full = path.join(ROOT, rel);
  if (!fs.existsSync(full)) { greske.push('Nedostaje ' + rel); return 0; }
  const lines = fs.readFileSync(full, 'utf8').split(/\r?\n/);
  let n = 0, bad = 0;
  for (const l of lines) {
    const t = l.trim();
    if (!t) continue;
    n++;
    try { JSON.parse(t); } catch { bad++; }
  }
  check(rel + ' JSONL integritet (' + n + ' redova)', bad === 0, bad + ' neispravnih JSON redova');
  return n;
}

// 1. JSON konfiguracije
const kit = readJson('svemir_kit.json');
const pkg = readJson('package.json');
if (kit) check('svemir_kit.json', Boolean(kit.name && kit.petlja && kit.petlja.verifyCmd));
if (pkg) check('package.json', Boolean(pkg.name));

// 2. Sintaksa JS/MJS u urban_lab_app
const jsFiles = [
  path.join(ROOT, 'urban_lab_app', 'server.mjs'),
  ...['tools', 'tests'].flatMap(sub => {
    const d = path.join(ROOT, 'urban_lab_app', sub);
    if (!fs.existsSync(d)) return [];
    return fs.readdirSync(d).filter(f => /\.(?:mjs|js|cjs)$/.test(f)).map(f => path.join(d, f));
  })
].filter(f => fs.existsSync(f));

let jsFail = [];
for (const f of jsFiles) {
  const r = spawnSync(process.execPath, ['--check', f], { cwd: ROOT, encoding: 'utf8', timeout: 15000, windowsHide: true });
  if (r.status !== 0) jsFail.push(path.relative(ROOT, f) + ' (' + (r.stderr || '').trim().slice(0, 120) + ')');
}
check('node --check nad urban_lab_app (' + jsFiles.length + ' fajlova)', jsFail.length === 0, jsFail.join('; '));

// 3. JSONL integritet (manifest + poreklo)
checkJsonl('urban_lab_db/manifest.jsonl');
checkJsonl('urban_lab_db/provenance_raw_bez_manifesta.jsonl');

// 4. Prave OSM osnove zgrada i učitavanje u server.mjs
const boundariesDir = path.join(ROOT, 'urban_lab_db', 'curated', 'boundaries');
const npTr = path.join(boundariesDir, 'osm_building_footprints_np_tr.geojson');
const szgBg = path.join(boundariesDir, 'osm_building_footprints_szg_bg.geojson');
check('OSM osnove NP+TR postoje', fs.existsSync(npTr) && fs.statSync(npTr).size > 1000);
check('OSM osnove SZG+BG postoje', fs.existsSync(szgBg) && fs.statSync(szgBg).size > 1000);
const serverSrc = fs.existsSync(path.join(ROOT, 'urban_lab_app', 'server.mjs'))
  ? fs.readFileSync(path.join(ROOT, 'urban_lab_app', 'server.mjs'), 'utf8')
  : '';
check('server.mjs učitava BOUNDARIES_DIR + footprints glob',
  serverSrc.includes('BOUNDARIES_DIR') && /osm_building_footprints_.*\\\.geojson/.test(serverSrc));

// 5. Git higijena i zaštita ugovora petlje / tajni
const st = spawnSync('git', ['status', '--porcelain=v1'], {
  cwd: ROOT, encoding: 'utf8', timeout: 20000, windowsHide: true,
  env: { ...process.env, GIT_OPTIONAL_LOCKS: '0' }
});
if (st.status === 0) {
  const dirty = String(st.stdout || '').split(/\r?\n/).filter(Boolean).map(l => ({
    xy: l.slice(0, 2),
    file: l.slice(3).trim().replace(/^"|"$/g, '').replace(/\\/g, '/')
  }));
  const tajne = dirty.filter(d => /(?:^|\/)(?:\.env[^/]*|secrets\.[^/]*)$/i.test(d.file));
  check('nema .env/secrets u radnom stablu', tajne.length === 0, tajne.map(x => x.file).join(', '));
  const obrisanRaw = dirty.filter(d => d.xy.includes('D') && d.file.startsWith('urban_lab_db/raw/'));
  check('nije obrisan sirov podatak u urban_lab_db/raw/', obrisanRaw.length === 0, obrisanRaw.map(x => x.file).join(', '));
  const izmenjeniPy = dirty.map(d => d.file).filter(f => f.endsWith('.py') && fs.existsSync(path.join(ROOT, f)));
  if (izmenjeniPy.length) {
    const py = spawnSync('python', ['-m', 'py_compile', ...izmenjeniPy], { cwd: ROOT, encoding: 'utf8', timeout: 30000, windowsHide: true });
    if (!py.error) check('python py_compile nad izmenjenim .py (' + izmenjeniPy.length + ')', py.status === 0, (py.stderr || '').slice(0, 200));
  }
}

if (greske.length) {
  console.error('PROVERA PALA (' + greske.length + ' grešaka, ' + ok.length + ' ok):');
  for (const g of greske) console.error('  - ' + g);
  process.exit(1);
}
console.log('PROVERA PROLAZI: urban-lab (' + ok.length + '/' + ok.length + ' provera čisto, 0 izmena na disku).');
