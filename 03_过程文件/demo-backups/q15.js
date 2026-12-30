(async()=>{
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  const out={};
  document.querySelector('[data-a="go:2"]').click(); await sleep(500);
  document.querySelector('#result [data-a="gen:C5"]').click(); await sleep(600);
  [...document.querySelectorAll('#mask button')].find(e=>e.innerText.includes('按条款生成建议')).click(); await sleep(500);
  out.afterSuggest={name:document.querySelector('#name').value, foot:document.querySelector('#mask .foot').innerText};
  document.querySelector('#mask .foot [data-a^="saveR"]')?.click(); await sleep(700);
  out.toast=document.querySelector('#toast')?.textContent;
  out.rules=db.r.length; out.c5rules=db.r.filter(r=>r.cid==='C5').map(r=>({id:r.id,name:r.name,v:r.v}));
  out.title=document.querySelector('#mask .head h2')?.textContent;
  document.querySelector('#mask [data-a="close"]')?.click(); await sleep(300);
  out.totalClause=document.querySelector('#total')?.textContent;
  // overview after
  document.querySelector('[data-a="go:0"]').click(); await sleep(700);
  const t=document.querySelector('#main').innerText.replace(/\n+/g,' | ');
  out.overviewTop=t.slice(0,420);
  out.todo=(t.match(/待办事项[^|]*(?:\|[^|]*){0,12}/)||[''])[0];
  return JSON.stringify(out);
})()
