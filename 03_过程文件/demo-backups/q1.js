JSON.stringify({
  policies: db.p.map(p=>({id:p.id,name:p.name,ver:p.v,type:p.type,org:p.org,src:p.src,cnt:db.c.filter(c=>c.pid===p.id&&!c.deleted).length,rules:db.r.filter(r=>!r.deleted&&db.c.some(c=>c.id===r.cid&&c.pid===p.id)).length,hist:(p.hist||[]).length})),
  clauses: db.c.filter(c=>c.pid==='P1'&&!c.deleted).map(c=>({id:c.id,code:c.code,title:c.title,body:c.body,pos:c.pos,v:c.v,on:c.on})),
  rules: db.r.map(r=>({id:r.id,name:r.name,cid:r.cid,risk:r.risk,action:r.action,scene:r.scene,v:r.v,conds:r.conds})),
  groups: db.g.map(g=>({id:g.id,name:g.name,org:g.org,seal:g.seal,biz:g.biz,file:g.file,agent:g.agent,ex:g.ex,refs:g.refs,v:g.v,hist:(g.hist||[]).length})),
  feedback: db.f, logs: db.log.slice(0,8), seq: db.seq
})
