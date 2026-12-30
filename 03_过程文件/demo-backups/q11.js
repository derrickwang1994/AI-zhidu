(async()=>{
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  document.querySelector('[data-a="go:1"]').click(); await sleep(500);
  [...document.querySelectorAll('#main button')].find(e=>e.innerText.includes('新建制度')).click(); await sleep(800);
  const r=document.querySelector('#publisher').shadowRoot;
  const out={before:{p:db.p.length,c:db.c.filter(x=>!x.deleted).length,r:db.r.length,g:db.g.length}};
  r.querySelector('[data-method="sys"]').click(); await sleep(300);
  out.sysVisible = r.getElementById('npSysProgress') ? true:false;
  r.getElementById('npSysGenerate').click(); await sleep(4500);
  out.draftShown = r.getElementById('npSysDraft').style.display;
  out.draftCount = r.getElementById('npSysDraftCount').textContent;
  out.draftText = r.getElementById('npSysDraftList').innerText.replace(/\s+/g,' ').slice(0,400);
  r.getElementById('npSysConfirm').click(); await sleep(900);
  out.after={p:db.p.length,c:db.c.filter(x=>!x.deleted).length,r:db.r.length,g:db.g.length};
  out.newP=db.p.slice(0,3).map(p=>({id:p.id,name:p.name,src:p.src,type:p.type,org:p.org,v:p.v}));
  out.newR=db.r.slice(0,9).map(x=>({id:x.id,name:x.name,cid:x.cid,risk:x.risk,action:x.action,scene:x.scene}));
  out.toast=document.querySelector('#toast')?.textContent;
  out.hash=location.hash;
  return JSON.stringify(out);
})()
