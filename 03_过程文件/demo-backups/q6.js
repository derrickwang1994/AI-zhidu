(async()=>{
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  document.querySelector('[data-a="go:1"]').click(); await sleep(400);
  [...document.querySelectorAll('#main button')].find(e=>e.innerText.includes('新建制度')).click(); await sleep(900);
  const h=document.querySelector('#publisher'); const r=h.shadowRoot;
  const bodyEl=r.querySelector('body');
  const txt=bodyEl?bodyEl.innerText.replace(/\n+/g,' | ').slice(0,1600):'no body';
  const btn=[...r.querySelectorAll('button')].map(b=>b.innerText.trim()).filter(Boolean);
  const hd=[...r.querySelectorAll('h1,h2,h3,.title')].map(b=>b.innerText.trim()).slice(0,20);
  return JSON.stringify({txt,btn,hd});
})()
