// node tools/snapshot.mjs [raw.json]  -> src/roles.json (from the live source, or from a saved raw list)
import fs from 'node:fs';
import { clean } from '../src/roles-lib.mjs';
import { liveRoles } from '../src/worker.js';
const raw = process.argv[2];
const out = raw ? { updated: fs.statSync(raw).mtime.toISOString(), roles: clean(JSON.parse(fs.readFileSync(raw, 'utf8'))) } : await liveRoles();
fs.writeFileSync(new URL('../src/roles.json', import.meta.url), JSON.stringify(out));
const n = {}; out.roles.forEach(r => n[r.f] = (n[r.f] || 0) + 1);
console.log(out.roles.length, n);
