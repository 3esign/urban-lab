// 47 - F3n: headless Chrome (CDP, samo citanje) otvara demo.paragraf.rs; hvata JS alert() sa uslovima i klikom otvara popup "Informacije o licenci".
// Pokretanje: node 47_cdp_paragraf_dijalog.cjs http://demo.paragraf.rs/WebParagrafDemo/  (Chrome profil u privremenom folderu van projekta; vidi USER-DATA-DIR ispod)
// Isti okvir (bez klika) sa "terms-and-conditions" na next.ejn.gov.ba: ruta se otvara ali prikazuje istu ljusku portala (778 znakova) - uslovi se ne prikazuju.
// F3n: ucitaj SPA, klikni "Terms and conditions", ispisi tekst. Samo citanje.
const { spawn } = require('child_process');
const port = 9334;
const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',
  ['--headless=new','--disable-gpu','--no-sandbox',`--remote-debugging-port=${port}`,
   '--user-data-dir=C:/Svemir/data/brain/scratch/f3n_chrome/prof3','about:blank'],{stdio:'ignore'});
const sleep = ms => new Promise(r=>setTimeout(r,ms));
(async()=>{
  let targets;
  for(let i=0;i<30;i++){ try{ targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); if(targets.length) break;}catch(e){} await sleep(500);}
  const ws = new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
  await new Promise(r=>ws.onopen=r);
  let id=0; const pend={};
  ws.onmessage=e=>{const m=JSON.parse(e.data); if(m.id&&pend[m.id]){pend[m.id](m);delete pend[m.id];}};
  const send=(method,params={})=>new Promise(r=>{const i=++id;pend[i]=r;setTimeout(()=>r({timeout:method}),15000);ws.send(JSON.stringify({id:i,method,params}));});
  const ev=async expr=>{const r=await send('Runtime.evaluate',{expression:expr,returnByValue:true});return r.result?.result?.value ?? JSON.stringify(r).slice(0,300)};ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.method==='Page.javascriptDialogOpening'){console.log('dialog',m.params.message);send('Page.handleJavaScriptDialog',{accept:true})}});
  const target = process.argv[2], linkSel = process.argv[3];
  await send('Page.enable');
  send('Page.navigate',{url:process.argv[2]}); await sleep(12000);
  await sleep(8000);
    console.log('url0', await ev('location.href'));
  console.log('kandidati', await ev(`JSON.stringify([...document.querySelectorAll('a,span,div,input,button')].filter(x=>/licenc/i.test((x.innerText||x.value||x.title||'').slice(0,80))).slice(0,8).map(x=>x.tagName+'#'+x.id+':'+(x.innerText||x.value||x.title).slice(0,60)))`));
  console.log('klik', await ev(`(()=>{const a=[...document.querySelectorAll('a,span,input,button')].filter(x=>/licenc/i.test((x.innerText||x.value||x.title||'').slice(0,80)))[0];if(!a)return 'nema';a.click();return 'kliknuto '+a.id})()`));
  await sleep(5000);
  console.log('tekst', await ev(`[...document.querySelectorAll('[id*=opup],[class*=opup],[class*=icePnlPop],[class*=Pop]')].map(x=>x.innerText).filter(Boolean).join(' ## ').slice(0,4000)`));
  console.log('body', await ev('document.body.innerText.slice(0,1500)'));
  ws.close(); chrome.kill(); process.exit(0);
})().catch(e=>{console.error(e);chrome.kill();process.exit(1)});
