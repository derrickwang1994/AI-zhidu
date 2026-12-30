(async()=>{
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  const out={};
  const pt=()=>document.querySelector('#mask .head h2')?.textContent;
  const body=()=>document.querySelector('#mask .body')?.innerText.replace(/\s+/g,' ').slice(0,1500);
  const foot=()=>document.querySelector('#mask .foot')?.innerText.replace(/\s+/g,' ');
  const btns=()=>[...document.querySelectorAll('#mask button')].map(e=>(e.innerText||e.title||'').trim().replace(/\s+/g,' ')).filter(Boolean).slice(0,30);
  const close=async()=>{document.querySelector('#mask [data-a="close"]')?.click(); await sleep(350)};
  // P1 detail tabs
  document.querySelector('[data-a="go:1"]').click(); await sleep(500);
  document.querySelector('#result tbody tr [data-a^="open:"]').click(); await sleep(700);
  out.p1tabs={};
  for(let i=0;i<3;i++){ let b=document.querySelector('#mask [data-a="ptab:'+i+'"]'); if(b){b.click(); await sleep(500); out.p1tabs[i]={body:body(),foot:foot()};}}
  out.p1btns=btns();
  await close();
  // 制度执行情况
  document.querySelector('#result tbody tr [data-a^="open:"]').click(); await sleep(600);
  out.p1stat={};
  // open stat via foot? search data-a stat
  let st=document.querySelector('#mask [data-a^="stat:P1"]'); if(st){st.click(); await sleep(500); out.p1stat={title:pt(),body:body()}; await close(); await sleep(200);}
  // ptab clause + rule tab body from P1
  await close();
  // new policy dialog
  document.querySelector('#mask')&&0; document.querySelector('[data-a="go:1"]').click(); await sleep(400);
  let nb=[...document.querySelectorAll('#main button')].find(e=>e.innerText.includes('新建制度')); nb&&nb.click(); await sleep(600);
  out.newPolicy={title:pt(),btns:btns(),body:body()};
  return JSON.stringify(out);
})()
