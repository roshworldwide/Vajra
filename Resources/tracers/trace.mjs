// Records a JavaScript or TypeScript program through Node's own debugger. A worker thread watches the main thread.
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { fileURLToPath, pathToFileURL } from 'node:url';
import * as fs from 'node:fs';
const self = fileURLToPath(import.meta.url);
if (isMainThread) {
  const file = fs.realpathSync(process.argv[2]), cap = Number(process.env.CM_CAP ?? 3000);
  const out = fs.openSync(process.env.CM_OUT, 'a'), raw = fs.writeSync;
  // Program output goes to a file, so every step knows how much had been printed.
  process.stdout.write = (d, e, cb) => { raw(out, typeof d === 'string' ? d : Buffer.from(d)); (typeof e === 'function' ? e : cb)?.(); return true; };
  const w = new Worker(self, { workerData: { url: pathToFileURL(file).href, file, cap, out: process.env.CM_OUT }, stdout: false });
  w.on('error', (e) => { fs.writeSync(2, String(e) + '\n'); process.exit(1); });
  await new Promise((r) => w.once('message', r)); w.unref();
  process.argv = [process.argv[0], file];
  let bad = false;
  try { await import(pathToFileURL(file).href); } catch (e) { bad = true; console.error(e); }
  if (bad) process.exitCode = 1;
} else {
  const { Session } = await import('node:inspector'); const { url, file, cap, out } = workerData;
  setInterval(() => {}, 1000);   // an inspector session alone does not keep a thread alive
  const s = new Session(); s.connectToMainThread();
  const post = (m, p) => new Promise((ok, no) => s.post(m, p, (e, r) => (e ? no(e) : ok(r))));
  let n = 0, frames = 0, stack = [], done = false; const hide = new Set(['exports', 'require', 'module', '__filename', '__dirname', 'arguments', 'this']), ids = new Map(), mine = new Set();
  const emit = (o) => fs.writeSync(4, JSON.stringify(o) + '\n');
  s.on('Debugger.scriptParsed', ({ params: p }) => { if (p.url === url || p.url === file) mine.add(p.scriptId); });
  const id = (k) => { if (!ids.has(k)) ids.set(k, ids.size + 1); return ids.get(k); };
  // Runs in the program's own thread, but only reads: no getters are called and no program function runs.
  const reader = `function(){const seen=(globalThis[Symbol.for('cm')]??={m:new WeakMap,n:0});const own=(o)=>{if(!seen.m.has(o))seen.m.set(o,++seen.n);return seen.m.get(o)};
    const t=(x,d)=>{if(x===null)return'null';switch(typeof x){case'string':return JSON.stringify(x.length>160?x.slice(0,160)+'…':x);case'bigint':return x+'n';case'function':return'function';case'object':break;default:return String(x)}
      if(d>2)return Array.isArray(x)?'[…]':'{…}';const cut=(a)=>a.length>48?[...a.slice(0,48),'…']:a;
      if(Array.isArray(x))return'['+cut(x.slice(0,49).map(v=>t(v,d+1))).join(', ')+']';if(ArrayBuffer.isView(x)&&x.length!==undefined)return'['+cut([...x.subarray(0,49)].map(String)).join(', ')+']';
      if(x instanceof Map)return'{'+[...Map.prototype.entries.call(x)].slice(0,48).map(([k,v])=>t(k,d+1)+': '+t(v,d+1)).join(', ')+'}';if(x instanceof Set)return'{'+[...Set.prototype.values.call(x)].slice(0,48).map(v=>t(v,d+1)).join(', ')+'}';
      const c=Object.getPrototypeOf(x)?.constructor?.name,k=Object.keys(x).slice(0,14).map(k=>{const p=Object.getOwnPropertyDescriptor(x,k);return k+': '+(p&&'value'in p?t(p.value,d+1):'…')});return(c&&c!=='Object'?'#'+own(x)+' '+c+' ':'')+'{'+k.join(', ')+'}'};
    const v=this;const k=v===null?'null':Array.isArray(v)?'array':v instanceof Map?'map':v instanceof Set?'set':typeof v;return[k,t(v,0).slice(0,1300),v!==null&&typeof v==='object'?own(v):0]}`;
  const simple = (r) => r.type === 'undefined' ? ['undefined', 'undefined', 0] : r.subtype === 'null' ? ['null', 'null', 0] : r.type === 'string' ? ['string', JSON.stringify(r.value.length > 160 ? r.value.slice(0, 160) + '…' : r.value), 0] : r.type === 'function' ? ['function', 'function', 0] : r.objectId ? null : [r.type, r.unserializableValue ?? String(r.value), 0];
  const show = async (r) => simple(r) ?? (await post('Runtime.callFunctionOn', { functionDeclaration: reader, objectId: r.objectId, returnByValue: true })).result.value ?? ['object', '…', 0];
  s.on('Debugger.paused', async ({ params: p }) => {
    try {
      const top = p.callFrames[0];
      if (done) return void (await post('Debugger.resume'));
      if (!mine.has(top.location.scriptId)) return void (await post(p.callFrames.some((f) => mine.has(f.location.scriptId)) ? 'Debugger.stepOut' : 'Debugger.stepInto'));
      const deep = p.callFrames.filter((f) => mine.has(f.location.scriptId)), d = deep.length - 1, back = top.returnValue !== undefined;
      while (stack.length > deep.length) stack.pop();
      const v = [], names = new Set();
      for (const c of top.scopeChain) {
        if (['global', 'script', 'with'].includes(c.type) && c.type !== 'script') continue;
        for (const q of (await post('Runtime.getProperties', { objectId: c.object.objectId, ownProperties: true })).result) {
          if (hide.has(q.name) || names.has(q.name) || v.length >= 40) continue; names.add(q.name);
          if (!q.value) continue; if (q.value.type === 'function' || q.value.type === 'undefined') continue;
          v.push([q.name, ...(await show(q.value))]);
        }
        if (c.type === 'local' && d > 0) break;
      }
      const o = { l: top.location.lineNumber + 1, d, f: top.functionName || (d ? 'function' : 'program'), v, o: fs.fstatSync(gateFd).size };
      if (stack.length < deep.length) { while (stack.length < deep.length) stack.push(++frames); if (d > 0) { emit({ ...o, l: top.functionLocation ? top.functionLocation.lineNumber + 1 : o.l, e: 'call', fr: stack[d] }); n++; } }
      if (p.reason === 'exception' || p.reason === 'promiseRejection') { emit({ ...o, e: 'exception', fr: stack[d], x: String(p.data?.description ?? p.data?.value ?? 'error').split('\n')[0] }); n++; }
      else if (back) { if (d > 0) { const r = await show(top.returnValue); emit({ ...o, e: 'return', fr: stack[d], ...(top.returnValue.type === 'undefined' ? {} : { r: r.slice(0, 2) }) }); n++; } }
      else { emit({ ...o, e: 'line', fr: stack[d] }); n++; }
      if (n >= cap) { done = true; emit({ e: 'cut' }); process.kill(process.pid, 'SIGTERM'); return; }
      await post(back && d === 0 ? 'Debugger.resume' : 'Debugger.stepInto');
    } catch (e) { fs.writeSync(2, 'recorder: ' + (e?.message ?? e) + '\n'); done = true; await post('Debugger.resume').catch(() => {}); }
  });
  const gateFd = fs.openSync(out, 'a');
  await post('Runtime.enable'); await post('Debugger.enable'); await post('Debugger.setPauseOnExceptions', { state: 'all' });
  await post('Debugger.setBlackboxPatterns', { patterns: ['^node:', '/node_modules/', 'trace\\.mjs$'] });
  await post('Debugger.setBreakpointByUrl', { url, lineNumber: 0 }); if (url !== file) await post('Debugger.setBreakpointByUrl', { url: file, lineNumber: 0 });
  parentPort.postMessage('ready');
}
