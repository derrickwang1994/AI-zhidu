(async()=>{
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  document.querySelector('[data-a="go:3"]').click(); await sleep(500);
  document.querySelector('#result tbody tr [data-a^="open:"]').click(); await sleep(600);
  const out={title:document.querySelector('#mask .head h2').textContent, acts:[...document.querySelectorAll('#mask [data-a]')].map(e=>e.dataset.a+'::'+(e.innerText||'').trim().slice(0,14))};
  return JSON.stringify(out);
})()
