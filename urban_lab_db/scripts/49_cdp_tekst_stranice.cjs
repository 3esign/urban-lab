// 49 - F3n5: headless Chrome (CDP, samo citanje): otvori URL, sacekaj JS, ispisi naslov, tekst tela (do 2500 znakova) i linkove cije ime/adresa sadrzi uslov/licenc/copyright/terms/privacy/pravn/autor.
// Pokretanje: node 49_cdp_tekst_stranice.cjs <url> [port] [tekst-za-klik] [regex-za-linkove]   (profil u privremenom folderu van projekta)
const { spawn } = require('child_process');
const url = process.argv[2]; const port = +(process.argv[3] || 9335);
const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',
  ['--headless=new','--disable-gpu','--no-sandbox',`--remote-debugging-port=${port}`,
   `--user-data-dir=C:/Svemir/data/brain/scratch/f3n_chrome/prof${port}`,'about:blank'],{stdio:'ignore'});
const sleep = ms => new Promise(r=>setTimeout(r,ms));
(async()=>{
  let targets;
  for(let i=0;i<30;i++){ try{ targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); if(targets.length) break;}catch(e){} await sleep(500);}
  const ws = new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
  await new Promise(r=>ws.onopen=r);
  let id=0; const pend={};
  ws.onmessage=e=>{const m=JSON.parse(e.data); if(m.id&&pend[m.id]){pend[m.id](m);delete pend[m.id];} if(m.method==='Page.javascriptDialogOpening'){console.log('dialog',m.params.message);send('Page.handleJavaScriptDialog',{accept:true})}};
  const send=(method,params={})=>new Promise(r=>{const i=++id;pend[i]=r;setTimeout(()=>r({timeout:method}),15000);ws.send(JSON.stringify({id:i,method,params}));});
  const ev=async expr=>{const r=await send('Runtime.evaluate',{expression:expr,returnByValue:true});return r.result?.result?.value ?? JSON.stringify(r).slice(0,300)};
  await send('Page.enable');
  send('Page.navigate',{url}); await sleep(15000);
  if(process.argv[4]){ console.log('klik', await ev(`(()=>{const a=[...document.querySelectorAll('a,button,input,span,div')].filter(x=>(x.innerText||x.value||'').trim()===${JSON.stringify(process.argv[4])})[0];if(!a)return 'nema';a.click();return 'kliknuto '+a.tagName})()`)); await sleep(10000); }
  console.log('url', await ev('location.href'));
  console.log('naslov', await ev('document.title'));
  console.log('linkovi', await ev(`JSON.stringify([...document.querySelectorAll('a')].filter(a=>/uslov|licenc|copyright|terms|privacy|pravn|autor|zastit|impressum|legal|kolaci|cookie/i.test((a.innerText||'')+a.href)).slice(0,15).map(a=>(a.innerText||'').trim().slice(0,50)+' -> '+a.href))`));
  if(process.argv[5]) console.log('linkovi2', await ev(`JSON.stringify([...document.querySelectorAll('a')].filter(a=>new RegExp(${JSON.stringify(process.argv[5])},'i').test((a.innerText||'')+a.href)).slice(0,30).map(a=>(a.innerText||'').trim().slice(0,60)+' -> '+a.href))`));
  console.log('rep', await ev('document.body.innerText.slice(-1200)'));
  console.log('tekst', await ev('document.body.innerText.slice(0,2500)'));
  ws.close(); chrome.kill(); process.exit(0);
})().catch(e=>{console.error(e);chrome.kill();process.exit(1)});
