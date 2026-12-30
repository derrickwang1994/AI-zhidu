(async()=>{
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  const out={};
  const closeAll=async()=>{for(let i=0;i<5;i++){let b=document.querySelector('#mask [data-a="close"]');if(b&&!document.querySelector('#mask').hidden){b.click(); await sleep(200)}else break}};
  // feedback panel
  document.querySelector('[data-a="go:6"]').click(); await sleep(400);
  document.querySelector('#result tbody tr [data-a^="open:"]').click(); await sleep(500);
  out.fb={body:document.querySelector('#mask .body').innerText.replace(/\s+/g,' '), html:document.querySelector('#mask .body').innerHTML.length, hasTextarea:!!document.querySelector('#mask .body textarea'), hasSelect:!!document.querySelector('#mask .body select')};
  await closeAll();
  // submit feedback
  [...document.querySelectorAll('#main button')].find(e=>e.innerText.includes('提交反馈')).click(); await sleep(500);
  out.fbForm={title:document.querySelector('#mask .head h2')?.textContent, body:document.querySelector('#mask .body').innerText.replace(/\s+/g,' ').slice(0,600)};
  await closeAll();
  // assistant queries
  document.querySelector('#nav .nav-ai').click(); await sleep(400);
  const ask=async(q)=>{let el=document.querySelector('#question'); el.value=q; document.querySelector('[data-a="askSend"]').click(); await sleep(700); return document.querySelector('#chatlog').innerText.replace(/\n+/g,' | ').slice(-500);};
  out.a1=await ask('有哪些未落地条款');
  out.a2=await ask('查高风险原子规则');
  out.a3=await ask('印章外带相关制度');
  out.a4=await ask('合同场景规则组');
  out.a5=await ask('把 R6 处理方式改为人工复核');
  await sleep(300);
  out.confirm=document.querySelector('.ai-op')?.innerText.replace(/\s+/g,' | ');
  return JSON.stringify(out);
})()
