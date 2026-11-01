import { spawn } from 'node:child_process';
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const url = process.argv[2];
const port = 9351;
const chrome = spawn(CHROME, ['--headless=new','--no-sandbox','--use-gl=angle','--use-angle=metal','--enable-unsafe-swiftshader',
  '--autoplay-policy=no-user-gesture-required','--remote-debugging-port='+port,
  '--user-data-dir=/tmp/hf-cdp-math','about:blank'], {stdio:'ignore'});
const sleep = ms => new Promise(r=>setTimeout(r,ms));
async function waitFor(fn, ms){ const t0=Date.now(); while(Date.now()-t0<ms){ try{const v=await fn(); if(v) return v;}catch(e){} await sleep(250);} throw new Error('timeout'); }
try {
  await waitFor(async()=> (await (await fetch('http://127.0.0.1:'+port+'/json/version')).json()).webSocketDebuggerUrl, 20000);
  const list = await (await fetch('http://127.0.0.1:'+port+'/json/new?'+encodeURIComponent(url), {method:'PUT'})).json();
  const ws = new WebSocket(list.webSocketDebuggerUrl);
  await new Promise(r=>ws.addEventListener('open', r));
  let id=0; const pending=new Map(); const logs=[];
  ws.addEventListener('message', ev=>{ const m=JSON.parse(ev.data);
    if (m.method==='Runtime.exceptionThrown') logs.push('EXCEPTION: '+String(m.params.exceptionDetails?.exception?.description||'').slice(0,150));
    if(m.id&&pending.has(m.id)){ pending.get(m.id)(m); pending.delete(m.id);} });
  const send=(method,params={})=>new Promise(res=>{ const i=++id; pending.set(i,res); ws.send(JSON.stringify({id:i,method,params})); });
  await send('Runtime.enable');
  await sleep(17000);
  const names = ['POINTS','AXES','CIRCLE','CIRCUMF','SINE','TANGENT','CURVE','LIMIT'];
  for (let t = 28.4; t <= 46.6; t += 0.2) {
    const tt = Math.round(t * 10) / 10;
    const expr = '(()=>{ window.dispatchEvent(new CustomEvent("hf-seek",{detail:{time:' + tt + '}}));' +
      'var m = window.__HF_MATH || {rev:[],al:[]};' +
      'var on = []; for (var i=0;i<8;i++){ if (m.al[i] > 0.02) on.push(i + ":" + m.al[i].toFixed(2) + "/" + m.rev[i].toFixed(2)); }' +
      'var labs = []; document.querySelectorAll("#overlay .m, #overlay [id^=m]").forEach(function(e){ var cs=getComputedStyle(e); if(parseFloat(cs.opacity)>0.06) labs.push(e.id+"("+parseFloat(cs.opacity).toFixed(2)+")"); });' +
      'return JSON.stringify({t:' + tt + ', sheet:on, labels:labs}); })()';
    const r = await send('Runtime.evaluate', {expression: expr, returnByValue:true});
    const v = r.result && r.result.result ? r.result.result.value : 'ERR';
    console.log(v);
    await sleep(140);
  }
  console.log('errors: ' + (logs.length ? logs.join(' | ') : 'none'));
  ws.close();
} catch(e){ console.log('DRIVER ERROR', e.message); }
finally { chrome.kill(); process.exit(0); }
