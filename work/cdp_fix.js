import { spawn } from 'node:child_process';
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const url = process.argv[2];
const port = 9371;
const chrome = spawn(CHROME, ['--headless=new','--no-sandbox','--use-gl=angle','--use-angle=metal','--enable-unsafe-swiftshader',
  '--autoplay-policy=no-user-gesture-required','--remote-debugging-port='+port,
  '--user-data-dir=/tmp/hf-cdp-fix','about:blank'], {stdio:'ignore'});
const sleep = ms => new Promise(r=>setTimeout(r,ms));
async function waitFor(fn, ms){ const t0=Date.now(); while(Date.now()-t0<ms){ try{const v=await fn(); if(v) return v;}catch(e){} await sleep(250);} throw new Error('timeout'); }
try {
  await waitFor(async()=> (await (await fetch('http://127.0.0.1:'+port+'/json/version')).json()).webSocketDebuggerUrl, 20000);
  const list = await (await fetch('http://127.0.0.1:'+port+'/json/new?'+encodeURIComponent(url), {method:'PUT'})).json();
  const ws = new WebSocket(list.webSocketDebuggerUrl);
  await new Promise(r=>ws.addEventListener('open', r));
  let id=0; const pending=new Map();
  ws.addEventListener('message', ev=>{ const m=JSON.parse(ev.data); if(m.id&&pending.has(m.id)){ pending.get(m.id)(m); pending.delete(m.id);} });
  const send=(method,params={})=>new Promise(res=>{ const i=++id; pending.set(i,res); ws.send(JSON.stringify({id:i,method,params})); });
  await send('Runtime.enable');
  await sleep(24000);
  const times = [29.2, 29.6, 30.0, 31.4, 33.4, 34.8, 37.4, 38.6, 40.6, 42.4, 81.5, 83.0, 84.5, 85.6, 157.1, 158.5, 159.5];
  for (const t of times) {
    const expr = '(()=>{ window.dispatchEvent(new CustomEvent("hf-seek",{detail:{time:' + t + '}}));' +
      'var xy = window.__HF_PLOT_XY || {x:0,y:0};' +
      'var sineY = 0.34 + 0.66 * Math.sin(xy.x * 1.75);' +
      'var gx = document.getElementById("psGx");' +
      'var gy = document.getElementById("psGy");' +
      'var m = window.__HF_MATH || {rev:[],al:[]};' +
      'var figs=[]; for(var i=0;i<8;i++){ if(m.al[i]>0.02) figs.push(i); }' +
      'return JSON.stringify({t:' + t + ', x:+xy.x.toFixed(3), y:+xy.y.toFixed(3), sineY:+sineY.toFixed(3),' +
        ' onSine: Math.abs(xy.y - sineY) < 0.02, gxTop: gy ? gy.style.top : "", figs:figs}); })()';
    const r = await send('Runtime.evaluate', {expression: expr, returnByValue:true});
    const v = r.result && r.result.result && r.result.result.value !== undefined ? r.result.result.value : 'ERR';
    console.log(v);
    await sleep(150);
  }
  ws.close();
} catch(e){ console.log('DRIVER ERROR', e.message); }
finally { chrome.kill(); process.exit(0); }
