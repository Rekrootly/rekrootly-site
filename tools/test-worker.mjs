// Runs the Worker with a stubbed network: live list, cache, source down, wrong method, static pass-through.
import assert from 'node:assert';
import worker from '../src/worker.js';
const id = i => `00000000-0000-4000-8000-${String(i).padStart(12, '0')}`;
const all = Array.from({ length: 250 }, (_, i) => ({ job_id: id(i), job_name: i ? 'Role ' + i : 'US Taxpayer data', domain_slug: 'law', date_posted: '2026-12-01 00:00:00', skills: ['a'], referral_reward_amount: 987, ideal_hourly_rate: { max: 654 } }));
const store = new Map(); let up = true, calls = 0;
globalThis.caches = { default: { match: async k => store.get(k.url)?.clone(), put: async (k, r) => { store.set(k.url, r); } } };
globalThis.fetch = async u => { calls++; if (!up) return new Response('no', { status: 503 }); const p = +new URL(u).searchParams.get('page'); return Response.json({ total: 250, data: all.slice((p - 1) * 100, p * 100) }); };
const env = { ASSETS: { fetch: async r => new Response(new URL(r.url).pathname === '/roles.json' ? '{"roles":["snap"]}' : 'page') } };
const waits = [], ctx = { waitUntil: p => waits.push(p) }, get = (p, m = 'GET') => worker.fetch(new Request('https://x.test' + p, { method: m }), env, ctx);
let r = await get('/api/roles'), t = await r.text();
assert.equal(JSON.parse(t).roles.length, 249); assert(!/987|654|reward|rate|Taxpayer/.test(t)); assert.equal(calls, 3);
await Promise.all(waits); await get('/api/roles'); assert.equal(calls, 3, 'second call is served from cache');
up = false; store.delete('https://x.test/api/roles'); r = await get('/api/roles'); assert.equal((await r.json()).roles.length, 249, 'last good copy'); assert.match(r.headers.get('Cache-Control'), /max-age=120$/);
store.clear(); r = await get('/api/roles'); assert.equal(await r.text(), '{"roles":["snap"]}'); assert.equal(store.size, 0);
assert.equal((await get('/api/roles', 'POST')).status, 405); assert.equal(await (await get('/about')).text(), 'page');
console.log('worker ok');
