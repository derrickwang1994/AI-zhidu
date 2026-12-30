import io, sys

WS = r'F:\agentShare\outputs\印控AI制度管理\index.html'
s = io.open(WS, encoding='utf-8').read()
orig = s

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        print('FAIL count', n, 'expected', count, 'for:', old[:120]); sys.exit(1)
    s = s.replace(old, new)

# ---- 2.2 rename 控制情况 in policy context ----
rep("panel('控制情况',`<h1>${txt(x.name)}</h1>", "panel(id[0]==='P'?'制度执行情况':'控制情况',`<h1>${txt(x.name)}</h1>")
rep("seg(['制度原文','制度条款 '+cs.length,'原子规则 '+rs.length],'ptab',policyTab)}<span>${link('stat:'+id,'控制情况')}</span>",
    "seg(['制度原文','制度条款 '+cs.length,'原子规则 '+rs.length],'ptab',policyTab)}<span>${link('stat:'+id,'制度执行情况')}</span>")
rep("btn('stat:'+id,'控制情况','bare todo','Activity')", "btn('stat:'+id,id[0]==='P'?'制度执行情况':'控制情况','bare todo','Activity')")

# ---- 2.3 versions + restore ----
i = s.find('function versions(id,v){')
j = s.find('\n\n\nfunction ruleForm(', i)
assert i > 0 and j > i, (i, j)

new_versions = r'''function versions(id,v){let x=get(id);panel(v?'规则版本对比':'历史版本',(x.hist.length&&!v?note('历史版本默认折叠，展开可查看内容；点击「恢复」可将该版本内容恢复为新版本。'):'')+(v?[byVer(x,+v),x]:[x,...x.hist]).map((o,i)=>{let canRestore=!v&&i>0;return `<details class="box ver"><summary><span class="ver-t">${fmt(o.v)}　${txt(o.name)} ${o.v===x.v?'（当前）':v?'（引用中）':''}</span>${canRestore?btn('restore:'+id+':'+o.v,'恢复','mini'):''}</summary>${versionBody(o)}</details>`}).join('')+(x.hist.length?'':note('当前为首个版本。')))}
function restoreVersion(id,v){
let x=get(id),idx=x.hist.findIndex(o=>o.v===v);if(idx<0)return toast('未找到该版本')
let old=x.hist[idx],label=fmt(old.v)
if(x.id[0]==='P'){
let curRows=rows(x).map(snap),curSnap=snap(x);curSnap.rows=curRows;x.hist.unshift(curSnap);x.hist.splice(idx+1,1)
let {id:_id,hist:_h,rows:oldRows,v:_v,...patch}=old;Object.assign(x,patch);x.v++
let oldMap=new Map((oldRows||[]).map(r=>[r.id,r]))
for(let c of db.c.filter(c=>c.pid===id&&!c.deleted))if(!oldMap.has(c.id)){revise(c,{deleted:true,on:false});rules(c).forEach(r=>r.on=false)}
for(let [cid,row] of oldMap){let c=get(cid);if(!c)continue;let {id:_i,hist:_hh,v:_vv,...patchC}=row;if(c.deleted||!c.on){patchC.deleted=false;patchC.on=true}revise(c,patchC)}
save('版本恢复',x.name+' 恢复至 '+label+' 内容，生成 '+fmt(x.v));policyTab=0;close();detail(id);toast('已恢复至 '+label+' 内容，当前版本 '+fmt(x.v));return
}
let curSnap=snap(x);x.hist.unshift(curSnap);x.hist.splice(idx+1,1)
let {id:_id,hist:_h,v:_v,...patch}=old;Object.assign(x,patch);x.v++
save('版本恢复',x.name+' 恢复至 '+label+' 内容，生成 '+fmt(x.v));close();detail(id);toast('已恢复至 '+label+' 内容，当前版本 '+fmt(x.v))
}'''
s = s[:i] + new_versions + s[j:]

rep("case 'hist':case 'compare':return versions(id,v)", "case 'hist':case 'compare':return versions(id,v)\ncase 'restore':return restoreVersion(id,+v)")

# CSS for version details
css = r'''<style id="verStyle">
.ver summary{display:flex;align-items:center;gap:10px;list-style:none;cursor:pointer}
.ver summary::-webkit-details-marker{display:none}
.ver summary::before{content:'▸';color:var(--m);font-size:12px;flex:none}
.ver[open] summary::before{content:'▾'}
.ver summary .ver-t{flex:1;min-width:0;overflow-wrap:anywhere}
.ver summary .mini{flex:none;margin-left:auto}
button.mini{height:26px;padding:0 10px;font-size:12px;border-radius:6px}
</style></head>'''
assert s.count('</head>') == 1
s = s.replace('</head>', css, 1)

assert s != orig
io.open(WS, 'w', encoding='utf-8', newline='').write(s)
print('logic patched', len(orig), '->', len(s))
