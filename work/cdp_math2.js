import { spawn } from 'node:child_process';
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const url = process.argv[2];
const port = 9363;
const chrome = spawn(CHROME, ['--headless=new','--no-sandbox','--use-gl=angle','--use-angle=metal','--enable-unsafe-swiftshader',
  '--autoplay-policy=no-user-gesture-required','--remote-debugging-port='+port,
  '--user-data-dir=/tmp/hf-cdp-math2','about:blank'], {stdio:'ignore'});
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
  const MIDS = ['m0','m1','mx','my','mz','m2','m2r','m3','m3b','m4','m4b','m5','m6','m7','m7b'];
  for (let t = 28.6; t <= 46.4; t += 0.2) {
    const tt = Math.round(t * 10) / 10;
    const expr = '(()=>{ window.dispatchEvent(new CustomEvent("hf-seek",{detail:{time:' + tt + '}}));' +
      'var m = window.__HF_MATH || {rev:[],al:[]};' +
      'var on = []; for (var i=0;i<8;i++){ if (m.al[i] > 0.02) on.push(i); }' +
      'var labs = []; ' + JSON.stringify(MIDS) + '.forEach(function(id){ var e=document.getElementById(id); if(e && parseFloat(getComputedStyle(e).opacity)>0.06) labs.push(id); });' +
      'var evs = []; document.querySelectorAll("#events .ev").forEach(function(e){ if(parseFloat(getComputedStyle(e).opacity)>0.06 && e.id) evs.push(e.id+":"+e.textContent.trim().slice(0,14)); });' +
      'var sheet = document.getElementById("plotsheet");' +
      'var so = sheet ? parseFloat(getComputedStyle(sheet).opacity) : -1;' +
      'var dot = document.getElementById("psDot");' +
      'var dop = dot ? parseFloat(getComputedStyle(dot).opacity) : -1;' +
      'var gx = document.getElementById("psGx");' +
      'var gxp = gx ? gx.style.left : "";' +
      'return JSON.stringify({t:' + tt + ', figs:on, labs:labs, evs:evs, sheet:so, dot:dop, gx:gxp}); })()';
    const r = await send('Runtime.evaluate', {expression: expr, returnByValue:true});
    const v = r.result && r.result.result && r.result.result.value !== undefined ? r.result.result.value : 'ERR';
    console.log(v);
    await sleep(150);
  }
  ws.close();
} catch(e){ console.log('DRIVER ERROR', e.message); }
finally { chrome.kill(); process.exit(0); }
