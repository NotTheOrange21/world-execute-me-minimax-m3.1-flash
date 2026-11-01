import { spawn } from 'node:child_process';
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const url = process.argv[2];
const port = 9347;
const chrome = spawn(CHROME, ['--headless=new','--no-sandbox','--use-gl=angle','--use-angle=metal','--enable-unsafe-swiftshader',
  '--autoplay-policy=no-user-gesture-required','--remote-debugging-port='+port,
  '--user-data-dir=/tmp/hf-cdp-count','about:blank'], {stdio:'ignore'});
const sleep = ms => new Promise(r=>setTimeout(r,ms));
async function waitFor(fn, ms){ const t0=Date.now(); while(Date.now()-t0<ms){ try{const v=await fn(); if(v) return v;}catch(e){} await sleep(250);} throw new Error('timeout'); }
try {
  await waitFor(async()=> (await (await fetch('http://127.0.0.1:'+port+'/json/version')).json()).webSocketDebuggerUrl, 20000);
  const list = await (await fetch('http://127.0.0.1:'+port+'/json/new?'+encodeURIComponent(url), {method:'PUT'})).json();
  const ws = new WebSocket(list.webSocketDebuggerUrl);
  await new Promise(r=>ws.addEventListener('open', r));
  let id=0; const pending=new Map(); const logs=[];
  ws.addEventListener('message', ev=>{ const m=JSON.parse(ev.data);
    if (m.method==='Runtime.consoleAPICalled' && ['error','warning'].includes(m.params.type)) logs.push(m.params.type+': '+m.params.args.map(a=>String(a.value??a.description)).join(' ').slice(0,160));
    if (m.method==='Runtime.exceptionThrown') logs.push('EXCEPTION: '+String(m.params.exceptionDetails?.exception?.description||'').slice(0,180));
    if(m.id&&pending.has(m.id)){ pending.get(m.id)(m); pending.delete(m.id);} });
  const send=(method,params={})=>new Promise(res=>{ const i=++id; pending.set(i,res); ws.send(JSON.stringify({id:i,method,params})); });
  await send('Runtime.enable');
  await sleep(17000);
  for (const t of [158.2, 158.6, 159.1, 159.6, 160.1, 160.5, 161.0]) {
    const expr = '(()=>{ window.dispatchEvent(new CustomEvent("hf-seek",{detail:{time:' + t + '}}));' +
      'var out=[];' +
      'document.querySelectorAll("#events .ev__bignum").forEach(function(e){ var r=e.getBoundingClientRect(); var cs=getComputedStyle(e);' +
        'out.push(e.textContent+"@"+Math.round(r.left)+".."+Math.round(r.right)+" op="+cs.opacity+" t="+cs.transform.slice(0,28)); });' +
      'var caps=[]; document.querySelectorAll("#captions .cap").forEach(function(c){ var cs=getComputedStyle(c); if(cs.opacity>0.05) caps.push(c.textContent.trim()+"("+cs.opacity.slice(0,4)+")"); });' +
      'return JSON.stringify({t:' + t + ', numerals:out, visibleCaps:caps}); })()';
    const r = await send('Runtime.evaluate', {expression: expr, returnByValue:true});
    console.log(r.result && r.result.result ? r.result.result.value : 'ERR');
    await sleep(350);
  }
  console.log('console errors/warnings: ' + (logs.length ? logs.join(' | ') : 'none'));
  ws.close();
} catch(e){ console.log('DRIVER ERROR', e.message); }
finally { chrome.kill(); process.exit(0); }
