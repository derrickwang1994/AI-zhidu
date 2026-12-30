(async()=>{
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  document.querySelector('[data-a="go:2"]').click(); await sleep(500);
  document.querySelector('#result [data-a="gen:C5"]').click(); await sleep(600);
  const out={cid:document.querySelector('#cid')?.value, selText:(()=>{let s=document.querySelector('#cid');return s?s.options[s.selectedIndex].text:''})()};
  let b=[...document.querySelectorAll('#mask button')].find(e=>e.innerText.includes('按条款生成建议')); b.click(); await sleep(600);
  out.after={name:document.querySelector('#name')?.value, desc:document.querySelector('#desc')?.value, scene:document.querySelector('#scene')?.value, risk:document.querySelector('#risk')?.value, action:document.querySelector('#action')?.value, conds:[...document.querySelectorAll('#condRows .cond-input')].map(i=>i.value)};
  return JSON.stringify(out);
})()
