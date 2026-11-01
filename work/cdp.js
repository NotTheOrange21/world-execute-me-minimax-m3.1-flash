import { spawn } from 'node:child_process';
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const url = process.argv[2];
const port = 9333;
const chrome = spawn(CHROME, ['--headless=new','--disable-gpu','--no-sandbox',
  '--autoplay-policy=no-user-gesture-required','--remote-debugging-port='+port,
  '--user-data-dir=/tmp/hf-cdp-profile2','about:blank'], {stdio:'ignore'});
const sleep = ms => new Promise(r=>setTimeout(r,ms));
async function waitFor(fn, ms=20000){
  const t0=Date.now();
  while (Date.now()-t0 < ms){ try { const v=await fn(); if(v) return v; } catch(e){} await sleep(250); }
  throw new Error('timeout waiting');
}
try {
  await waitFor(async ()=> (await (await fetch('http://127.0.0.1:'+port+'/json/version')).json()).webSocketDebuggerUrl);
  const list = await (await fetch('http://127.0.0.1:'+port+'/json/new?'+encodeURIComponent(url), {method:'PUT'})).json();
  const ws = new WebSocket(list.webSocketDebuggerUrl);
  await new Promise(r=>ws.addEventListener('open', r));
  let id=0; const pending=new Map();
  ws.addEventListener('message', ev=>{ const m=JSON.parse(ev.data); if(m.id&&pending.has(m.id)){ pending.get(m.id)(m); pending.delete(m.id);} });
  const send=(method,params={})=>new Promise(res=>{ const i=++id; pending.set(i,res); ws.send(JSON.stringify({id:i,method,params})); });
  await send('Runtime.enable');
  await send('Log.enable');
  const t0=Date.now();
  let val=null;
  while (Date.now()-t0 < 240000) {
    const r = await send('Runtime.evaluate', {expression:'JSON.stringify(window.__result||null)', returnByValue:true});
    const s = r.result && r.result.result ? r.result.result.value : null;
    if (s && s !== 'null') { val = s; break; }
    await sleep(1000);
  }
  console.log(val || 'NO RESULT after ' + Math.round((Date.now()-t0)/1000) + 's');
  ws.close();
} catch(e){ console.log('DRIVER ERROR', e.message); }
finally { chrome.kill(); process.exit(0); }
