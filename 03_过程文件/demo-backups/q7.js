(async()=>{
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  document.querySelector('[data-a="go:0"]').click(); await sleep(600);
  const m=document.querySelector('#main');
  const out={text:m.innerText.replace(/\n+/g,' | '), links:[...m.querySelectorAll('[data-a]')].map(e=>e.dataset.a+'::'+(e.innerText||'').trim().replace(/\s+/g,' ').slice(0,20))};
  return JSON.stringify(out);
})()
