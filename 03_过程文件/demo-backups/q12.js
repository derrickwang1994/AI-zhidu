(async()=>{
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  document.querySelector('[data-a="go:1"]').click(); await sleep(500);
  document.querySelector('#result tbody tr [data-a^="open:"]').click(); await sleep(600);
  document.querySelector('#mask [data-a="editOrigin:P1"]').click(); await sleep(400);
  const out={};
  let ta=document.querySelector('#originText');
  out.before=ta.value.slice(0,260);
  ta.value=ta.value.replace('2 个工作日提交外带申请单','3 个工作日提交外带申请单');
  document.querySelector('#mask [data-a="saveOrigin:P1"]').click(); await sleep(800);
  out.toast=document.querySelector('#toast')?.textContent;
  out.title=document.querySelector('#mask .head h2')?.textContent;
  out.p1v=db.p.find(p=>p.id==='P1').v;
  out.c1={v:db.c.find(c=>c.id==='C1').v, body:db.c.find(c=>c.id==='C1').body};
  out.r1={v:db.r.find(r=>r.id==='R1').v,cv:db.r.find(r=>r.id==='R1').cv,pv:db.r.find(r=>r.id==='R1').pv};
  out.bodyAfter=document.querySelector('#mask .body').innerText.replace(/\s+/g,' ').slice(0,500);
  return JSON.stringify(out);
})()
