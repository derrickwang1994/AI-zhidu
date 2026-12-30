(async()=>{
  const out={};
  for(let t=1;t<=6;t++){
    document.querySelector('[data-a="go:'+t+'"]').click(); await new Promise(r=>setTimeout(r,700));
    const m=document.querySelector('#main');
    out[t]={tab:tabs[t],
      h1:(m.querySelector('.heading h1')||{}).textContent,
      headingText:(m.querySelector('.heading')||{}).innerText||'',
      btns:[...m.querySelectorAll('button')].filter(e=>e.offsetParent).slice(0,16).map(e=>e.innerText.trim().replace(/\s+/g,' ').slice(0,30)),
      filters:[...m.querySelectorAll('select')].map(e=>e.options[e.selectedIndex].text).join(' | '),
      ths:[...m.querySelectorAll('th')].map(e=>e.textContent.trim()),
      tree:[...m.querySelectorAll('#tree .tree-item')].map(e=>e.innerText.trim().replace(/\s+/g,' ')).join(' | '),
      total:(m.querySelector('#total')||{}).textContent,
      firstRow:(m.querySelector('tbody tr')?m.querySelector('tbody tr').innerText:'').replace(/\s+/g,' ').slice(0,220)
    };
  }
  return JSON.stringify(out);
})()
