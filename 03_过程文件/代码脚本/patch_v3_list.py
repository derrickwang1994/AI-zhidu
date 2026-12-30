import io
p = r'F:\agentShare\outputs\印控AI制度管理\index.html'
s = io.open(p, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit('COUNT %d != %d for: %r' % (n, count, old[:120]))
    s = s.replace(old, new)

# ---------- 1. CSS additions ----------
css = r'''<style id="v3Style">
#nav{gap:clamp(12px,1.5vw,28px)}
.nav-ai{margin-left:auto;display:inline-flex;align-items:center;gap:6px;height:32px;padding:0 13px;border-radius:17px;border:1px solid #d3ddff;background:linear-gradient(100deg,#eef4ff,#f4efff);color:#3350d6;font-size:13px;font-weight:600;flex:none;box-shadow:0 2px 8px #3458e014}
.nav-ai:hover{background:linear-gradient(100deg,#e4eeff,#eee6ff);border-color:#b8c7ff;color:#2141c4}
.nav-ai svg{color:#6a5cf5}
.list-wrap{display:flex;align-items:stretch}
.tree{width:226px;flex:none;border-right:1px solid #edf0f5;background:#fbfcfe;padding:14px 10px 18px;min-height:460px}
.tree-h{display:flex;align-items:center;gap:6px;padding:7px 8px;border-radius:7px;cursor:pointer;color:#41506b;font-size:13.5px;font-weight:500;user-select:none}
.tree-h:hover{background:#f0f5ff}
.tree-h.on{background:#e8f1ff;color:#1f57d6;font-weight:600}
.tree-arrow{display:inline-grid;place-items:center;width:16px;height:16px;border-radius:4px;color:#8c99ad}
.tree-arrow:hover{background:#e2ebfb}
.tree-h .cnt{margin-left:auto;color:#9aa5b8;font-size:12px;font-weight:400}
.tree-children{margin-left:14px;border-left:1px dashed #e3e9f3;padding-left:6px;margin-top:2px}
.tree-item{display:flex;align-items:center;gap:7px;padding:7px 8px;border-radius:7px;cursor:pointer;color:#4a566c;font-size:13px;user-select:none}
.tree-item:hover{background:#eef4ff}
.tree-item.on{background:#e9f1ff;color:#1f57d6;font-weight:600}
.tree-item .fi,.tree-h .fi{color:#90a1bc;flex:none}
.tree-item.on .fi,.tree-h.on .fi{color:#3b73ec}
.tree-item .nm{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
.tree-item .cnt{margin-left:auto;color:#a3adbf;font-size:12px;font-weight:400;flex:none}
.list-main{flex:1;min-width:0}
#scope .note{margin:12px 16px 0}
#popmenu{position:fixed;z-index:80;background:#fff;border:1px solid #e1e8f3;border-radius:10px;box-shadow:0 12px 34px #16305a2b;padding:6px;min-width:176px;animation:pop .12s ease-out}
@keyframes pop{from{opacity:0;transform:translateY(-4px)}}
#popmenu .pop-item{display:flex;align-items:center;gap:9px;width:100%;height:34px;padding:0 10px;border:0;background:transparent;border-radius:6px;font-size:13px;color:#3b4960;font-weight:400;justify-content:flex-start;white-space:nowrap}
#popmenu .pop-item:hover{background:#f1f5fd;color:var(--b)}
#popmenu .pop-item.red{color:#d5424c}
#popmenu .pop-item.red:hover{background:#fff1f1}
#popmenu .pop-sep{height:1px;background:#eef1f6;margin:5px 4px}
.more-btn{width:28px!important;height:28px!important;padding:0!important;display:inline-grid!important;place-items:center;color:#7b879c;border-radius:6px!important}
.more-btn:hover{background:#edf1f8;color:var(--b)}
.cell-wrap{max-width:340px;white-space:normal;line-height:1.65;color:#3c4a61;font-size:13px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.rule-links{display:flex;flex-direction:column;gap:3px;align-items:flex-start;max-width:240px;white-space:normal}
.rule-links>div{display:flex;align-items:center;gap:5px}
.ops{gap:5px;white-space:nowrap}
.cond-rows{margin-top:2px}
.cond-row{display:flex;align-items:center;gap:10px;margin-bottom:9px}
.cond-label{flex:none;width:48px;font-size:13px;color:#465266}
.cond-input{flex:1;height:36px}
.cond-del{flex:none;width:28px!important;height:28px!important;padding:0!important;display:inline-grid!important;place-items:center;color:#98a2b3;border:0!important;background:transparent!important}
.cond-del:hover{background:#f1f3f8!important;color:#d5424c}
.cond-field>span{display:flex;align-items:center;gap:8px}
.cond-field>span small{font-weight:400}
.type-choice{display:flex;flex-direction:column;gap:12px;margin-top:14px}
.type-card{display:flex;align-items:flex-start;gap:12px;width:100%;height:auto;padding:15px 16px;text-align:left;justify-content:flex-start;white-space:normal;border:1px solid #e3e9f3;background:#fff}
.type-card:hover{border-color:#9ebafa;background:#f7faff}
.type-card b{display:block;font-size:14px;color:#1f2d44}
.type-card small{display:block;margin-top:4px;line-height:1.6;font-weight:400}
.type-card>svg:last-child{margin-left:auto;margin-top:4px;color:#9aa6ba}
.picker-mask{position:fixed;inset:0;z-index:70;background:#15264a66;display:flex;align-items:center;justify-content:center;padding:24px}
.picker-dialog{background:#fff;border-radius:14px;width:min(720px,100%);max-height:86vh;display:flex;flex-direction:column;box-shadow:0 20px 60px #0f234030;overflow:hidden}
.picker-head{padding:15px 20px;border-bottom:1px solid var(--l);display:flex;align-items:center;gap:10px}
.picker-head h2{font-size:16px;flex:1}
.picker-sub{padding:12px 20px 0;font-size:13px;color:#526891;line-height:1.7}
.picker-search{padding:10px 20px 0}
.picker-search input{height:34px;font-size:13px}
.picker-list{padding:6px 20px 12px;overflow:auto;flex:1}
.picker-row{display:flex;align-items:flex-start;gap:10px;padding:11px 4px;border-bottom:1px solid #eef1f6}
.picker-row label{display:flex;align-items:flex-start;gap:9px;flex:1;cursor:pointer;min-width:0}
.picker-row .pk-txt b{font-size:13.5px;font-weight:600}
.picker-row .pk-sub{display:block;color:var(--m);font-size:12px;margin-top:3px;line-height:1.55}
.picker-row select{flex:none}
.picker-foot{padding:12px 20px;border-top:1px solid var(--l);display:flex;justify-content:flex-end;gap:10px;align-items:center}
.picker-foot .muted{margin-right:auto;font-size:12px}
.ai-msg{margin:12px 0;background:#f7f9fd;border:1px solid #e6ecf7;border-radius:12px;padding:12px 14px;line-height:1.75;font-size:13.5px;color:#31405a}
.ai-msg .ai-op{margin:8px 0 2px;padding:10px 12px;background:#fff;border:1px solid #e3eaf6;border-radius:8px;line-height:1.7}
.ai-msg .ai-op b{font-weight:600;color:#1f2d44}
.ai-msg .ai-op .old{color:#8a94a6;text-decoration:line-through}
.ai-msg .ai-op .new{color:#0b7a5d;font-weight:600}
.ai-msg .muted{font-size:12px;margin-top:6px;display:block}
.ai-actions{display:flex;gap:8px;margin-top:10px}
.ai-actions button{height:30px;font-size:12.5px;padding:0 12px}
.chat{display:block}
@media(max-width:900px){.list-wrap{flex-direction:column}.tree{width:100%;border-right:0;border-bottom:1px solid #edf0f5;min-height:0;max-height:210px;overflow:auto;padding:10px}.tree-children{display:flex;flex-wrap:wrap;gap:4px;border-left:0;margin-left:0;padding-left:0}.tree-item{padding:6px 9px;background:#fff;border:1px solid #e8edf5}.tree-item .cnt{margin-left:6px}.nav-ai{margin-left:6px;padding:0 10px}}
@media(max-width:600px){.nav-ai span{display:none}.nav-ai{padding:0 9px;width:32px;justify-content:center}.cond-label{width:42px}.cell-wrap{max-width:240px}}
</style>'''
rep('</head>', css + '</head>')

# ---------- 2. state ----------
rep(",stack=[],current,chat=[],timer,chartPoints=[]", ",stack=[],current,chat=[],timer,chartPoints=[],treeSel='',treeOpen=true,treeVals=[],formRefs=[],aiOps=[],pickerMode=''")

# ---------- 3. go() ----------
rep("function go(n,fs={},d=null){if(+n===2)n=1;close();moduleId=4;remember();tab=Number(n);filters=fs;query=group=secondary='';page=1;fold.clear();drill=d;history.replaceState(null,'','#'+tabs[tab]);render();scrollTo(0,0);$('nav .active').scrollIntoView({block:'nearest',inline:'nearest'})}",
    "function go(n,fs={},d=null){close();moduleId=4;remember();tab=Number(n);filters=fs;query=group=secondary='';treeSel='';treeOpen=true;page=1;fold.clear();drill=d;history.replaceState(null,'','#'+tabs[tab]);render();scrollTo(0,0);$('nav .active').scrollIntoView({block:'nearest',inline:'nearest'})}")

# ---------- 4. render / nav / heading ----------
rep("function render(){if(tab===2){tab=1;history.replaceState(null,'','#制度库')}",
    "function render(){")
rep("$('#nav').innerHTML=tabs.map((s,i)=>i===2?'':btn('go:'+i,s+(i===6&&pendingF().length?`<span class=\"badge\">${pendingF().length}</span>`:''),tab===i?'active':'',tabIcons[i])).join('')",
    "$('#nav').innerHTML=tabs.map((s,i)=>btn('go:'+i,s+(i===6&&pendingF().length?`<span class=\"badge\">${pendingF().length}</span>`:''),tab===i?'active':'',tabIcons[i])).join('')+`<button type=\"button\" class=\"nav-ai\" data-a=\"assistant\" title=\"制度AI助手\">${ico('Sparkles',15)}<span>制度AI助手</span></button>`")

old_heading = "main.innerHTML=`<div class=\"between heading wrap\"><div class=\"row\"><h1>${tabs[tab]}</h1><span class=\"muted\" id=\"total\"></span></div><div class=\"flex wrap\">${tab===1?btn('new:1','<b>＋</b><span>新建制度<small>支持直接维护 / AI解析 / 外部知识库 / 第三方系统</small></span>','newpolicy'):tab<=4?btn('ai:'+tab,['','','自动提取条款','AI 生成规则','AI 生成规则组'][tab],'soft','Sparkles')+btn('new:'+tab,'新建'+names[tab],'primary','Plus'):tab===6?btn('feedback','提交反馈','primary','Plus'):btn('csv','导出记录','','Download')}</div></div><div class=\"card list\"><div class=\"bar\"><div class=\"find\">${ico('Search')}<input id=\"search\" type=\"search\" placeholder=\"搜索${names[tab]}、编号或关键词\" value=\"${html(query)}\"></div>${dimensions().map(([name,fn],i)=>sel('filter'+i,[['','全部'+name],...[...new Set(arr(tab).map(fn))]],filters[name],name)).join('')}${sel('group',[['','分组方式'],...dimensions().map(([s])=>[s,'按'+s+'分组'])],group,'分组方式')}${group?sel('second',[['','第二分组'],...dimensions().filter(([s])=>s!==group).map(([s])=>[s,'再按'+s+'分组'])],secondary,'第二分组'):''}${btn('clear','重置','bare','RotateCcw')}</div><div id=\"scope\"></div><div id=\"result\"></div></div>`"
new_heading = "main.innerHTML=`<div class=\"between heading wrap\"><div class=\"row\"><h1>${tabs[tab]}</h1><span class=\"muted\" id=\"total\"></span></div><div class=\"flex wrap\">${tab===1?btn('new:1','<b>＋</b><span>新建制度<small>支持直接维护 / AI解析 / 外部知识库 / 第三方系统</small></span>','newpolicy'):tab===4?btn('new:4','新建场景规则组','primary','Plus'):tab<=4?btn('ai:'+tab,['','','自动提取条款','AI 生成规则',''][tab],'soft','Sparkles')+btn('new:'+tab,'新建'+names[tab],'primary','Plus'):tab===6?btn('feedback','提交反馈','primary','Plus'):btn('csv','导出记录','','Download')}</div></div><div class=\"card list\"><div class=\"bar\"><div class=\"find\">${ico('Search')}<input id=\"search\" type=\"search\" placeholder=\"搜索${names[tab]}、编号或关键词\" value=\"${html(query)}\"></div>${dimensions().map(([name,fn],i)=>sel('filter'+i,[['','全部'+name],...[...new Set(arr(tab).map(fn))]],filters[name],name)).join('')}${btn('clear','重置','bare','RotateCcw')}</div><div class=\"list-wrap\"><aside class=\"tree\" id=\"tree\" aria-label=\"分组\"></aside><div class=\"list-main\"><div id=\"scope\"></div><div id=\"result\"></div></div></div></div>`"
rep(old_heading, new_heading)

# ---------- 5. cols / cells ----------
rep("['条款名称 / 编号','标题 / 正文','所属制度','原文位置','关联规则','版本','状态','操作']",
    "['条款名称 / 编号','标题','正文','所属制度','原文位置','关联规则','版本','状态','操作']")
rep("let id=x.id,ops=`<div class=\"row\">${link('open:'+id,'查看')} ${tab<=4?link('edit:'+id,'编辑')+icon('more:'+id,'Ellipsis','更多操作'):tab===5?link('feedback:'+id,'反馈'):x.status==='已处理'?'':link('open:'+id,'处理')}</div>`,v=fmt(x.v),s=tab<5?status(x):''",
    "let id=x.id,ops=`<div class=\"row ops\">${link('open:'+id,'查看')}${moreBtn(id)}</div>`,v=fmt(x.v),s=tab<5?status(x):''")
rep("if(tab===2)return [desc(x.name,id+' · '+x.no),desc(x.title,x.body),desc(parent(x).name,fmt(parent(x).v)),txt(x.pos),unmet(x)?link('gen:'+id,'快速落地'):rules(x).length+' 条',v,s,ops]",
    "if(tab===2){let rr=rules(x);return [desc(x.name,id+' · '+x.no),txt(x.title),`<div class=\"cell-wrap\" title=\"${html(x.body)}\">${txt(x.body)}</div>`,desc(parent(x).name,fmt(parent(x).v)),txt(x.pos),rr.length?`<div class=\"rule-links\">${rr.map(r=>`<div>${link('open:'+r.id,txt(r.name))}${pending(r)?' '+tag('待同步','orange'):''}</div>`).join('')}</div>`:unmet(x)?link('gen:'+id,'未落地 · 生成规则'):'—',v,s,ops]}")
rep("if(tab===3)return [desc(x.name,id+(pending(x)?' · 条款待同步':'')),txt(x.scene),txt(refName(x)),risk(x.risk),action(x.action),unused(x)?link('build:'+id,'搭建场景'):groups(x).length+' 个',v,s,ops]",
    "if(tab===3)return [desc(x.name,id+(pending(x)?' · 条款待同步':'')),txt(x.scene),txt(refName(x)),risk(x.risk),action(x.action),groups(x).length?link('ruleGroups:'+id,groups(x).length+' 个规则组'):unused(x)?link('build:'+id,'搭建场景'):'0 个',v,s,ops]")

# ---------- 6. results() + tree + popmenu helpers ----------
old_results = """function results(){
let ds=dimensions(),all=arr(tab)
filtered=all.filter(x=>(!drill||drill.fn(x))&&ds.every(([n,f])=>!filters[n]||filters[n]===f(x))&&(!query||searchText(x).includes(query.toLowerCase())))
let gf2=ds.find(([n])=>n===secondary)?.[1],gf=ds.find(([n])=>n===group)?.[1],size=tab===5?15:10,pages=Math.ceil(filtered.length/size)||1;page=Math.min(pages,Math.max(1,page))
let map=new Map()
for(let x of filtered){let k=gf?gf(x)+(gf2?'　/　'+gf2(x):''):'';if(!map.has(k))map.set(k,[]);map.get(k).push(x)}
if(gf2)map=new Map([...map].sort(([a],[b])=>a.localeCompare(b,'zh-CN')));let tr='',i=0;for(let [k,xs] of map){let j=i;i+=xs.length;if(i<=(page-1)*size||j>=page*size)continue
if(gf)tr+=`<tr data-a="fold:${[...map.keys()].indexOf(k)}" class="group"><td colspan="${cols[tab].length}">${ico(fold.has(k)?'ChevronRight':'ChevronDown',15)} ${txt(k)}　${xs.length}</td></tr>`
if(!fold.has(k))tr+=xs.slice(Math.max(0,(page-1)*size-j),page*size-j).map(x=>`<tr data-a="open:${x.id}">${cells(x).map(c=>`<td>${c}</td>`).join('')}</tr>`).join('')}
$('#total').textContent=num(filtered.length)+' 条';$('#scope').innerHTML=drill?`<div class="note between">${txt(drill.name)}${link('clear','清除条件')}</div>`:''
$('#result').innerHTML=`<div class="scroll"><table><thead><tr>${cols[tab].map(c=>`<th>${c}</th>`).join('')}</tr></thead><tbody>${tr}</tbody></table></div>${filtered.length?'':`<div class="empty">没有符合条件的记录　${link('clear','清除筛选')}</div>`}<footer>共 ${num(filtered.length)} 条记录<div class="row">${btn('prev','','ico','ChevronLeft',page===1?'disabled':'title="上一页"')}<input aria-label="页码" id="page" value="${page}"> / ${pages}${btn('next','','ico','ChevronRight',page===pages?'disabled':'title="下一页"')}</div></footer>`
$('#result')._keys=[...map.keys()]}"""

new_results = r"""const treeDims=[null,x=>x.type,c=>parent(c).name,r=>r.scene,g=>g.org,l=>original(l.gid).name,f=>f.status];
function folderIco(open){return `<svg class="fi" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${open?'<path d="m6 14 1.5-2.9A2 2 0 0 1 9.24 10H20a2 2 0 0 1 1.94 2.5l-1.54 6a2 2 0 0 1-1.95 1.5H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H18a2 2 0 0 1 2 2v2"/>':'<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>'}</svg>`}
function treeHtml(entries,total){return `<div class="tree-h ${treeSel===''?'on':''}" data-a="treeRoot"><span class="tree-arrow" data-a="treeToggle">${ico(treeOpen?'ChevronDown':'ChevronRight',14)}</span>${folderIco(true)}<span>全部</span><span class="cnt">${num(total)}</span></div>`+(treeOpen?`<div class="tree-children">${entries.length?entries.map(([k,xs],i)=>`<div class="tree-item ${treeSel===k?'on':''}" data-a="tree:${i}" title="${html(k)}">${folderIco(false)}<span class="nm">${txt(k)}</span><span class="cnt">${num(xs.length)}</span></div>`).join(''):'<div class="tree-item muted" style="cursor:default">暂无分组</div>'}</div>`:'')}
function moreBtn(id){return `<button type="button" class="ico more-btn" data-a="menu:${id}" aria-label="更多操作" title="更多操作">${ico('Ellipsis',17)}</button>`}
function closeMenu(){let pm=$('#popmenu');if(pm)pm.hidden=true}
function menuItems(id){
let x=id[0]==='L'?null:get(id),p=id[0],I=(a,t,i,c='')=>({a,t,i,c}),items=[];
if(p==='P')items=[I('edit:'+id,'编辑制度','Pencil'),I('hist:'+id,'历史版本','History'),I('stat:'+id,'制度执行情况','Activity'),I('clauses:'+id,'查看制度条款','ListTree'),I('toggle:'+id,x.on?'停用制度':'启用制度','Power'),I('feedback:'+id,'提交反馈','MessageSquare')];
else if(p==='C')items=[I('edit:'+id,'编辑条款','Pencil'),I('hist:'+id,'历史版本','History'),I('origin:'+x.pid+':'+id,'定位制度原文','ScanText'),...(valid(x)?[I('gen:'+id,'生成原子规则','Sparkles')]:[]),I('toggle:'+id,x.on?'停用条款':'启用条款','Power'),I('del:'+id,'删除条款','Trash2','red')];
else if(p==='R')items=[I('edit:'+id,'编辑规则','Pencil'),I('hist:'+id,'历史版本','History'),I('ruleGroups:'+id,'查看引用规则组','Layers'),I('toggle:'+id,x.on?'停用规则':'启用规则','Power')];
else if(p==='G')items=[I('edit:'+id,'编辑规则组','Pencil'),I('refs:'+id,'场景引用记录','History'),I('hist:'+id,'历史版本','History'),I('stat:'+id,'控制情况','Activity'),I('toggle:'+id,x.on?'停用规则组':'启用规则组','Power')];
else if(p==='L'){let l=calls[+id.slice(1)],g=original(l.gid);items=[I('open:'+id,'查看调用详情','FileText'),I('open:'+g.id,'查看场景规则组','Layers'),I('feedback:'+id,'提交反馈','MessageSquare')]}
else{let c=get(x.cid);items=[I('open:'+id,'查看并处理反馈','FileText'),I('open:'+c.id,'查看关联条款','ListTree')];if(x.log)items.push(I('open:'+x.log,'查看调用记录','Activity'))}
return items}
function openMenu(el,id){
let pm=$('#popmenu');if(!pm){pm=document.createElement('div');pm.id='popmenu';document.body.append(pm)}
if(!pm.hidden&&pm.dataset.for===id){pm.hidden=true;return}
pm.dataset.for=id;let items=menuItems(id),lastRed=false;
pm.innerHTML=items.map(it=>{let sep=it.c==='red'&&!lastRed?'<div class="pop-sep"></div>':'';lastRed=it.c==='red';return sep+`<button type="button" class="pop-item ${it.c}" data-a="${it.a}">${ico(it.i,15)}<span>${txt(it.t)}</span></button>`}).join('');
pm.hidden=false;let r=el.getBoundingClientRect(),w=pm.offsetWidth,h=pm.offsetHeight;
let left=Math.min(window.innerWidth-w-8,Math.max(8,r.right-w)),top=r.bottom+6;if(top+h>window.innerHeight-8)top=Math.max(8,r.top-h-6);
pm.style.left=left+'px';pm.style.top=top+'px';
}
function results(){
let ds=dimensions(),all=arr(tab),tfn=treeDims[tab];
let base=all.filter(x=>(!drill||drill.fn(x))&&ds.every(([n,f])=>!filters[n]||filters[n]===f(x))&&(!query||searchText(x).includes(query.toLowerCase())));
let map=new Map();for(let x of base){let k=tfn?(tfn(x)||'未分组'):'未分组';if(!map.has(k))map.set(k,[]);map.get(k).push(x)}
let entries=[...map].sort((a,b)=>b[1].length-a[1].length||a[0].localeCompare(b[0],'zh-CN'));
treeVals=entries.map(([k])=>k);
if(treeSel&&!treeVals.includes(treeSel))treeSel='';
filtered=treeSel?base.filter(x=>(tfn?(tfn(x)||'未分组'):'未分组')===treeSel):base;
let size=tab===5?15:10,pages=Math.ceil(filtered.length/size)||1;page=Math.min(pages,Math.max(1,page));
let tr=filtered.slice((page-1)*size,page*size).map(x=>`<tr data-a="open:${x.id}">${cells(x).map(c=>`<td>${c}</td>`).join('')}</tr>`).join('');
$('#total').textContent=num(filtered.length)+' 条';
$('#scope').innerHTML=drill?`<div class="note between">${txt(drill.name)}${link('clear','清除条件')}</div>`:'';
let treeEl=$('#tree');if(treeEl)treeEl.innerHTML=treeHtml(entries,base.length);
$('#result').innerHTML=`<div class="scroll"><table><thead><tr>${cols[tab].map(c=>`<th>${c}</th>`).join('')}</tr></thead><tbody>${tr}</tbody></table></div>${filtered.length?'':`<div class="empty">没有符合条件的记录　${link('clear','清除筛选')}</div>`}<footer>共 ${num(filtered.length)} 条记录<div class="row">${btn('prev','','ico','ChevronLeft',page===1?'disabled':'title="上一页"')}<input aria-label="页码" id="page" value="${page}"> / ${pages}${btn('next','','ico','ChevronRight',page===pages?'disabled':'title="下一页"')}</div></footer>`;
}"""
rep(old_results, new_results)

# ---------- 7. event handlers ----------
rep("document.onclick=e=>{if(e.target===mask)return close();let el=e.target.closest('[data-a]');if(el){tip.hidden=true;dispatch(el.dataset.a,el)}}",
    "document.onclick=e=>{if(e.target===mask)return close();let el=e.target.closest('[data-a]');if(el){tip.hidden=true;if(!el.closest('#popmenu')&&!el.dataset.a.startsWith('menu:')&&!e.target.closest('.picker-mask')&&!e.target.closest('#pickerMask'))closeMenu();dispatch(el.dataset.a,el)}else closeMenu()}")
rep("document.oninput=e=>{if(e.target.id==='search'){query=e.target.value.trim();page=1;results()}}",
    "document.oninput=e=>{if(e.target.id==='search'){query=e.target.value.trim();page=1;results()}if(e.target.id==='pickSearch'){let q=e.target.value.trim().toLowerCase();$$('#pickList .picker-row').forEach(r=>{r.style.display=!q||(r.dataset.k||'').includes(q)?'':'none'})}}")
rep("if(k==='group'){group=t.value;secondary='';page=1;fold.clear();render()}if(k==='second'){secondary=t.value;page=1;fold.clear();results()}", "")
rep("if(k==='method')methodUI()", "if(k==='method')methodUI()")
rep("if(e.key==='Escape'&&current){amendIndex=-1;back()}",
    "if(e.key==='Escape'){let pm=$('#popmenu');if(pm&&!pm.hidden){pm.hidden=true;return}if($('#pickerMask')){pickerClose();return}if(current){amendIndex=-1;back();return}}")

# ---------- 8. dispatch cases ----------
rep("case 'close':return close()",
    """case 'menu':return openMenu(el,id);
case 'tree':treeSel=treeVals[i]||'';page=1;results();return;
case 'treeRoot':treeSel='';page=1;results();return;
case 'treeToggle':treeOpen=!treeOpen;results();return;
case 'ruleGroups':return ruleGroups(id);
case 'refs':return groupRefs(id);
case 'newMode':return id==='rule'?groupByRulePanel():groupForm('','',false,'manual');
case 'baseRule':return groupForm('',id,true,'rule');
case 'pickFormRefs':return pickFormRules();
case 'rmFormRef':return removeFormRef(id);
case 'pickerOk':return confirmPick();
case 'pickerCancel':return pickerClose();
case 'addCond':return addCondRow();
case 'delCond':return delCondRow(i);
case 'aiDo':return aiRun(i);
case 'aiCancel':return aiCancel(i);
case 'close':return close()""")
rep("if(i===3)return ruleForm('','',a);return groupForm('','',a)}",
    "if(i===3)return ruleForm('','',a);if(k==='new')return groupNewChoice();return groupForm('','',a)}")
rep("case 'ask':return chatbot()", "case 'ask':case 'assistant':return chatbot()")

io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('list patch ok', len(s))
