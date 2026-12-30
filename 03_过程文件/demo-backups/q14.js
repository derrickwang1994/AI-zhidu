(async()=>{
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  document.querySelector('[data-a="go:3"]').click(); await sleep(500);
  document.querySelector('#result tbody tr [data-a^="open:"]').click(); await sleep(500);
  document.querySelector('#mask [data-a="edit:R1"]').click(); await sleep(600);
  const out={title:document.querySelector('#mask .head h2').textContent, foot:document.querySelector('#mask .foot').innerText, body:document.querySelector('#mask .body').innerText.replace(/\s+/g,' ').slice(0,700)};
  return JSON.stringify(out);
})()
