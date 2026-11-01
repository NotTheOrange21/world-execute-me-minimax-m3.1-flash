import { spawn } from 'node:child_process';
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const url = process.argv[2];
const port = 9341;
const chrome = spawn(CHROME, ['--headless=new','--no-sandbox','--use-gl=angle','--use-angle=metal','--enable-unsafe-swiftshader',
  '--autoplay-policy=no-user-gesture-required','--remote-debugging-port='+port,
  '--user-data-dir=/tmp/hf-cdp-halt','about:blank'], {stdio:'ignore'});
const sleep = ms => new Promise(r=>setTimeout(r,ms));
async function waitFor(fn, ms){ const t0=Date.now(); while(Date.now()-t0<ms){ try{const v=await fn(); if(v) return v;}catch(e){} await sleep(250);} throw new Error('timeout'); }
try {
  await waitFor(async()=> (await (await fetch('http://127.0.0.1:'+port+'/json/version')).json()).webSocketDebuggerUrl, 20000);
  const list = await (await fetch('http://127.0.0.1:'+port+'/json/new?'+encodeURIComponent(url), {method:'PUT'})).json();
  const ws = new WebSocket(list.webSocketDebuggerUrl);
  await new Promise(r=>ws.addEventListener('open', r));
  let id=0; const pending=new Map(); const logs=[];
  ws.addEventListener('message', ev=>{ const m=JSON.parse(ev.data);
    if (m.method==='Runtime.consoleAPICalled' && ['error','warning'].includes(m.params.type))
      logs.push(m.params.type+': '+m.params.args.map(a=>String(a.value??a.description)).join(' ').slice(0,180));
    if (m.method==='Runtime.exceptionThrown') logs.push('EXCEPTION: '+(m.params.exceptionDetails?.exception?.description||m.params.exceptionDetails?.text||'').slice(0,200));
    if(m.id&&pending.has(m.id)){ pending.get(m.id)(m); pending.delete(m.id);} });
  const send=(method,params={})=>new Promise(res=>{ const i=++id; pending.set(i,res); ws.send(JSON.stringify({id:i,method,params})); });
  await send('Runtime.enable');
  await sleep(18000);
  const times = [204.0, 205.9, 206.05, 206.2, 207.0, 209.4];
  for (const t of times) {
    const expr = '(()=>{ window.dispatchEvent(new CustomEvent("hf-seek",{detail:{time:' + t + '}}));' +
      'var pips=Array.from(document.querySelectorAll("#hud .pip")).map(e=>e.className+":"+getComputedStyle(e).opacity);' +
      'return JSON.stringify({t:' + t + ', bar:document.getElementById("hudBar").innerText,' +
        ' label:document.getElementById("hudLabel").innerText, time:document.getElementById("hudTime").innerText,' +
        ' pips:pips, cap:(document.querySelector("#captions .cap__text")||{}).textContent}); })()';
    const r = await send('Runtime.evaluate', {expression: expr, returnByValue:true});
    const v = (r.result && r.result.result && r.result.result.value !== undefined) ? r.result.result.value : ('RAW ' + JSON.stringify(r).slice(0, 300));
    console.log(v);
    await sleep(400);
  }
  console.log('console errors/warnings: ' + (logs.length ? logs.join(' | ') : 'none'));
  ws.close();
} catch(e){ console.log('DRIVER ERROR', e.message); }
finally { chrome.kill(); process.exit(0); }
