(async()=>{
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  const out={};
  document.querySelector('[data-a="go:2"]').click(); await sleep(500);
  const links=[...document.querySelectorAll('#result [data-a]')].map(e=>e.dataset.a+'::'+e.innerText.trim().replace(/\s+/g,' ').slice(0,18));
  out.linkSample=links.slice(0,14);
  // click a gen link
  let g=document.querySelector('#result [data-a^="gen:"]');
  out.genFound=!!g; if(g){out.genA=g.dataset.a; g.click(); await sleep(600); out.genTitle=document.querySelector('#mask .head h2')?.textContent; out.genBody=document.querySelector('#mask .body').innerText.replace(/\s+/g,' ').slice(0,700);}
  return JSON.stringify(out);
})()
