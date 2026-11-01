import { spawn } from 'node:child_process';
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const url = process.argv[2];
const port = 9337;
const chrome = spawn(CHROME, ['--headless=new','--no-sandbox','--use-gl=angle','--use-angle=metal','--enable-unsafe-swiftshader',
  '--autoplay-policy=no-user-gesture-required','--remote-debugging-port='+port,
  '--user-data-dir=/tmp/hf-cdp-profile3','about:blank'], {stdio:'ignore'});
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
    if (m.method==='Runtime.exceptionThrown')
      logs.push('EXCEPTION: '+(m.params.exceptionDetails?.exception?.description||m.params.exceptionDetails?.text||'').slice(0,220));
    if(m.id&&pending.has(m.id)){ pending.get(m.id)(m); pending.delete(m.id);} });
  const send=(method,params={})=>new Promise(res=>{ const i=++id; pending.set(i,res); ws.send(JSON.stringify({id:i,method,params})); });
  await send('Runtime.enable');
  await sleep(16000);
  const expr = `(() => {
    const cjk = /[\u4e00-\u9fff]/g;
    const txt = (document.body.innerText || '') + ' ' + (document.documentElement.textContent || '');
    return JSON.stringify({
      captionCjkHits: window.__HF_CAPTION_CJK_HITS,
      captionCjkRemoved: window.__HF_CAPTION_CJK_REMOVED,
      domCjkHits: (txt.match(cjk) || []).length,
      spectrumSource: window.__HF_SPECTRUM ? window.__HF_SPECTRUM.source : null,
      spectrumFrames: window.__HF_SPECTRUM ? Math.floor(window.__HF_SPECTRUM.bands.length/16) : 0,
      timelines: Object.keys(window.__timelines || {}),
      captionGroups: document.querySelectorAll('#captions .clip').length,
      overlayClips: document.querySelectorAll('#overlay .clip').length,
      eventClips: document.querySelectorAll('#events .clip').length,
      eventTexts: Array.from(document.querySelectorAll('#events .ev')).slice(0,3).map(e=>e.textContent.trim().slice(0,40)),
      eventCjk: (Array.from(document.querySelectorAll('#events .ev')).map(e=>e.textContent).join(' ').match(cjk)||[]).length,
      plotSheet: !!document.getElementById('plotsheet'),
      memCells: document.querySelectorAll('#memmap .mm__cell').length,
      stageCanvas: !!document.querySelector('#stage canvas'),
      canvasSize: (function(){const c=document.querySelector('#stage canvas'); return c? c.width+'x'+c.height : null;})(),
      webgl: (function(){try{const c=document.createElement('canvas');return !!(c.getContext('webgl2')||c.getContext('webgl'));}catch(e){return false;}})(),
      visibleTextSample: Array.from(document.querySelectorAll('#captions .cap__text')).slice(0,4).map(e=>e.textContent)
    });
  })()`;
  const r = await send('Runtime.evaluate', {expression: expr, returnByValue:true});
  const v = r.result && r.result.result ? r.result.result.value : null;
  console.log(v ? JSON.stringify(JSON.parse(v), null, 1) : 'NO RESULT: '+JSON.stringify(r).slice(0,600));
  console.log('\nconsole errors/warnings: ' + (logs.length ? '\n  ' + logs.join('\n  ') : 'none'));
  ws.close();
} catch(e){ console.log('DRIVER ERROR', e.message); }
finally { chrome.kill(); process.exit(0); }
