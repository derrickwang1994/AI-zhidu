(async()=>{
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  const out={};
  const pt=()=>document.querySelector('#mask .head h2')?.textContent;
  const body=()=>document.querySelector('#mask .body')?.innerText.replace(/\s+/g,' ').slice(0,1600);
  const btns=()=>[...document.querySelectorAll('#mask button')].map(e=>(e.innerText||e.title||'').trim().replace(/\s+/g,' ')).filter(Boolean).slice(0,30);
  const closeAll=async()=>{for(let i=0;i<6;i++){let b=document.querySelector('#mask [data-a="close"]');if(b&&!document.querySelector('#mask').hidden){b.click(); await sleep(200)}else break}};
  // new policy
  document.querySelector('[data-a="go:1"]').click(); await sleep(400);
  [...document.querySelectorAll('#main button')].find(e=>e.innerText.includes('新建制度')).click(); await sleep(600);
  out.newPolicy={title:pt(),btns:btns(),body:body()};
  // click 外部知识库 method? list data-a
  out.newPolicy.actions=[...document.querySelectorAll('#mask [data-a]')].map(e=>e.dataset.a).slice(0,20);
  await closeAll();
  // auto extract clauses (条款库)
  document.querySelector('[data-a="go:2"]').click(); await sleep(400);
  [...document.querySelectorAll('#main button')].find(e=>e.innerText.includes('自动提取条款')).click(); await sleep(500);
  out.extract={title:pt(),body:body(),btns:btns()};
  await closeAll();
  // AI generate rules (原子规则)
  document.querySelector('[data-a="go:3"]').click(); await sleep(400);
  [...document.querySelectorAll('#main button')].find(e=>e.innerText.includes('AI 生成规则')).click(); await sleep(500);
  out.aiRules={title:pt(),body:body(),btns:btns()};
  await closeAll();
  // rule detail R1
  document.querySelector('#result tbody tr [data-a^="open:"]').click(); await sleep(600);
  out.ruleDetail={title:pt(),body:body(),btns:btns()};
  await closeAll();
  // group detail G1
  document.querySelector('[data-a="go:4"]').click(); await sleep(400);
  document.querySelector('#result tbody tr [data-a^="open:"]').click(); await sleep(600);
  out.groupDetail={title:pt(),body:body(),btns:btns()};
  await closeAll();
  // log detail
  document.querySelector('[data-a="go:5"]').click(); await sleep(500);
  document.querySelector('#result tbody tr [data-a^="open:"]').click(); await sleep(600);
  out.logDetail={title:pt(),body:body(),btns:btns()};
  await closeAll();
  // feedback detail & process
  document.querySelector('[data-a="go:6"]').click(); await sleep(400);
  document.querySelector('#result tbody tr [data-a^="open:"]').click(); await sleep(600);
  out.fbDetail={title:pt(),body:body(),btns:btns()};
  await closeAll();
  // assistant
  document.querySelector('#nav .nav-ai').click(); await sleep(500);
  out.assistant={title:pt(),body:body(),btns:btns(),chips:[...document.querySelectorAll('#mask .chip')].map(e=>e.innerText.trim())};
  return JSON.stringify(out);
})()
