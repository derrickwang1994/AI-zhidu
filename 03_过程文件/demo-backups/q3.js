(async()=>{
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  const out={};
  const pt=()=>document.querySelector('#mask .head h2')?.textContent;
  const body=()=>document.querySelector('#mask .body')?.innerText.replace(/\s+/g,' ').slice(0,1200);
  const foot=()=>document.querySelector('#mask .foot')?.innerText.replace(/\s+/g,' ');
  // P1 detail
  document.querySelector('[data-a="go:1"]').click(); await sleep(500);
  document.querySelector('#result tbody tr [data-a^="open:"]').click(); await sleep(800);
  out.p1={title:pt(), tabs:[...document.querySelectorAll('#mask .tabs button, #mask .tab, #mask [role=tab]')].map(e=>e.innerText.trim()).slice(0,10)};
  out.p1.btns=[...document.querySelectorAll('#mask button')].map(e=>(e.innerText||e.title||'').trim().replace(/\s+/g,' ')).filter(Boolean).slice(0,30);
  out.p1.head=()=>''; out.p1.body=body(); out.p1.foot=foot();
  // click 制度原文/制度条款/原子规则 by text
  out.p1.tabBodies={};
  for(const name of ['制度原文','制度条款','原子规则','历史版本']){
    let btn=[...document.querySelectorAll('#mask button, #mask [data-a]')].find(e=>e.innerText.trim()===name);
    if(btn){btn.click(); await sleep(500); out.p1.tabBodies[name]={body:body(),foot:foot()};}
  }
  // close
  document.querySelector('#mask [data-a="close"]')?.click(); await sleep(300);
  out.p1_after_close=document.querySelector('#mask').hidden;
  // edit original button
  return JSON.stringify(out);
})()
