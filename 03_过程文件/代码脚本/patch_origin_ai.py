# -*- coding: utf-8 -*-
import io, shutil, os, sys

WS = r'F:\agentShare\outputs\印控AI制度管理\index.html'
E = r'E:\PMwork-wjh\svn\项目原型新版html文件\契约锁制度AI演示demo\index.html'

s = io.open(WS, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    print('rep count=%d :: %s' % (n, old[:70].replace('\n', ' ')))
    if n != count:
        raise SystemExit('ANCHOR MISMATCH: expected %d got %d for %r' % (count, n, old[:80]))
    s = s.replace(old, new)

# 1) state variable
rep("let draft,editing='',originMethod=0,editMode='',returnForm",
    "let draft,editing='',originMethod=0,editMode='',returnForm,originEdit=''")

# 2) CSS
rep(".box.focus,.focus{border-color:#95b5ff;background:#f5f8ff}",
    ".box.focus,.focus{border-color:#95b5ff;background:#f5f8ff}"
    ".box.orig-doc{padding:18px 22px}"
    ".orig-doc .orig-title{font-size:16px;margin:0 0 10px}"
    ".orig-doc p{margin:0 0 8px;line-height:1.95;font-size:14px;color:#1b2336;text-align:justify;white-space:pre-wrap}"
    ".orig-doc p:last-child{margin-bottom:0}"
    ".orig-doc .orig-chap{text-align:center;font-weight:600;margin:14px 0 8px}"
    ".orig-doc p.focus{padding:6px 10px;margin:0 -10px 8px;border-radius:7px;box-shadow:0 0 0 1px #95b5ff;background:#f5f8ff}"
    ".orig-doc p.focus:last-child{margin-bottom:0}"
    "#originText{min-height:360px;font-size:14px;line-height:1.95;padding:12px 14px}"
    ".gr-tools{margin:10px 0 6px}"
    ".opt-check{width:16px!important;height:16px!important;padding:0!important;flex:none;margin-top:2px}"
    ".opt-role{flex:none;width:86px!important}"
)

# 3) originalText -> continuous document text
old_orig = "const originalText=(p,cs=rows(p),focus='',bare=false)=>`<article>${bare?'':`<h2>${txt(p.name)}　${tag(fmt(p.v))}</h2>`}<p>${txt(p.intro)}</p>${cs.map(c=>`<div class=\"box ${focus===c.id?'focus':''}\"><b>${txt(c.no)}　${txt(c.title)}</b><p>${txt(c.body)}</p><small>${txt(c.pos)}</small></div>`).join('')}</article>`"
new_orig = ("const docLines=(p,cs=rows(p))=>{let out=[],last='';if(p.intro)out.push({intro:p.intro});"
            "for(let c of cs){let chap=(c.pos||'').split(' · ')[0];if(chap&&chap!==last&&/^第.{1,8}章/.test(chap))out.push({chap});last=chap;out.push({c})}return out}\n"
            "const originalText=(p,cs=rows(p),focus='',bare=false)=>`<article class=\"box orig-doc\">${bare?'':`<h2 class=\"orig-title\">${txt(p.name)}　${tag(fmt(p.v))}</h2>`}"
            "${docLines(p,cs).map(o=>o.intro?`<p>${txt(o.intro)}</p>`:o.chap?`<p class=\"orig-chap\">${txt(o.chap)}</p>`:"
            "`<p class=\"${focus===o.c.id?'focus':''}\" data-clause=\"${o.c.id}\">${txt(o.c.no)}${o.c.title?'　【'+txt(o.c.title)+'】':''}${txt(o.c.body)}</p>`).join('')}</article>`")
rep(old_orig, new_orig)

# 4) detail tab 0 editing + view toolbar
old_tab0 = "if(policyTab===0)s+=originalText(x,cs,policyFocus,true)\nelse if(policyTab===1)"
new_tab0 = ("if(policyTab===0){\n"
            "if(originEdit===id)s+=`<div class=\"box orig-edit\"><textarea id=\"originText\" aria-label=\"制度原文\">${txt(serialized(x))}</textarea>"
            "<div class=\"flex mt\">${btn('saveOrigin:'+id,'保存并更新条款与规则','primary','ScanText')}${btn('cancelOrigin:'+id,'取消')}</div>"
            "<small class=\"muted\">按「第 X 条 【标题】正文」分条保存：更新「制度条款」，受影响的「原子规则」标记为条款待确认，删除的条款自动停用关联规则。</small></div>`\n"
            "else s+=`<div class=\"between mt\"><small class=\"muted\">制度原文全文 · ${cs.length} 条条款 · 当前 ${fmt(x.v)}</small>"
            "<span>${btn('editOrigin:'+id,'编辑原文','soft','Pencil')}</span></div>`+originalText(x,cs,policyFocus,true)\n"
            "}\n"
            "else if(policyTab===1)")
rep(old_tab0, new_tab0)

# 5) t===4 toolbar under desc
rep("if(t===4){s+=`<p class=\"mt\">${txt(x.desc)}</p>`+pair([",
    "if(t===4){s+=`<p class=\"mt\">${txt(x.desc)}</p>`+`<div class=\"flex gr-tools\">${btn('aiGroup:'+id,'AI 获取规则','soft','Sparkles')}${btn('pickGroup:'+id,'手动添加关联规则','','Plus')}<small class=\"muted\">依据描述与适用业务自动匹配原子规则，也可从规则库选择</small></div>`+pair([")

# 6) groupForm AI button under desc
rep("+field('描述','desc',g.desc,'area')+`<div class=\"pair\">",
    "+field('描述','desc',g.desc,'area')+`<div class=\"flex gr-tools\">${btn('fillRefs','AI 获取规则','soft','Sparkles')}<small class=\"muted\">按描述、业务与文件类型自动勾选原子规则，也可在下方手动选择</small></div>`+`<div class=\"pair\">")

# 7) insert new functions before toggle()
new_funcs = r"""const groupConcepts=[
[/外带|异地/,['外带','异地','监印','归还','核销','双人同行','一致性','审批稿']],
[/归档/,['归档','骑缝','业务编号','留存']],
[/涉密|保密/,['涉密','保密','下载','密级','转发权限','权限']],
[/刻制|备案/,['刻制','备案','资质','定点']],
[/劳动|员工|人事/,['劳动合同','实名','续签','员工']],
[/日常用印|日常/,['空白','合同章','一致性','审批稿']],
[/合同|签署/,['签署','授权','双审批','合同章','证书','审批稿','一致性','签约']],
[/保管|分支机构/,['保管','交接','保管人','分支机构']],
[/印章|用印/,['空白','授权','登记','台账','印章']]]
function matchRules(g){
let text=[g.name,g.desc,g.biz,g.file,g.agent].filter(Boolean).join(' '),spec=groupConcepts.slice(0,-1).some(([re])=>re.test(text)),keys=new Set()
for(let [re,ws] of groupConcepts)if(re.test(text)&&!(spec&&re.source==='印章|用印'))ws.forEach(w=>keys.add(w))
let labor=/劳动|员工|人事/.test(text),out=[]
for(let r of db.r){
if(!live(r)||pending(r)||g.refs.some(a=>a.id===r.id))continue
let c=source(r),p=parent(c)
if(!labor&&/劳动/.test(p.name))continue
let raw=[r.name,r.desc,r.scene,c.title,c.body,p.name,r.conds.join(' ')].join(' '),hit=[...keys].filter(k=>raw.includes(k))
if(hit.length)out.push({r,score:hit.length,hit})
}
return out.sort((a,b)=>b.score-a.score).slice(0,3)
}
const rulePickRow=(r,hit='')=>`<div class="option wrap"><label class="grow flex" style="align-items:flex-start;min-width:210px;cursor:pointer"><input type="checkbox" class="opt-check" id="gr_${r.id}" checked><span class="grow"><b>${txt(r.name)}</b> ${risk(r.risk)} ${action(r.action)}${pending(r)?' '+tag('条款待同步','orange'):''}<span class="sub" style="display:block;max-width:none;white-space:normal">${txt(r.conds.join(' / '))}</span>${hit?`<span class="sub" style="display:block;max-width:none;white-space:normal">匹配依据：${txt(hit)}</span>`:''}</span></label>${sel('grm_'+r.id,['必须','可选'],'必须',r.name)}</div>`
function aiGroupRules(id){
let g=get(id),c=matchRules(g)
if(!c.length)return panel('AI 获取规则',`<h1>${txt(g.name)}</h1>`+note('AI 已检索当前全部可执行原子规则，未发现与描述、适用业务和文件类型匹配且尚未关联的规则。可以手动添加关联规则。')+`<p class="muted">当前已关联 ${g.refs.length} 条规则：${txt(g.refs.map(a=>get(a.id).name).join('、')||'无')}</p>`,btn('back','返回')+btn('pickGroup:'+id,'手动添加关联规则','primary','Plus'))
panel('AI 获取规则',`<h1>${txt(g.name)}</h1>`+note(`AI 已根据描述、适用业务、文件类型与关联智能体，从原子规则库匹配到 ${c.length} 条建议规则，默认勾选为「必须」。取消不需要的规则或调整执行方式后确认添加。`)+c.map(({r,hit})=>rulePickRow(r,hit.join('、'))).join(''),btn('back','取消')+btn('addGroupRules:'+id,'添加所选规则','primary'))
}
function pickGroupRules(id){
let g=get(id),rs=db.r.filter(r=>live(r)&&!g.refs.some(a=>a.id===r.id))
panel('手动添加关联规则',`<h1>${txt(g.name)}</h1>`+(rs.length?note(`从原子规则库选择要关联的规则，可为每条规则设置「必须」或「可选」。当前已关联 ${g.refs.length} 条。`)+rs.map(r=>rulePickRow(r)).join(''):note('原子规则库中没有可继续添加的规则。')),btn('back','取消')+(rs.length?btn('addGroupRules:'+id,'添加所选规则','primary'):''))
}
function addGroupRules(id){
let g=get(id),picks=[]
for(let el of $$('input[id^="gr_"]'))if(el.checked){let r=get(el.id.slice(3));if(r&&live(r))picks.push({id:r.id,m:val('grm_'+r.id)!=='可选',v:r.v})}
if(!picks.length)return toast('请勾选要添加的原子规则')
let before=g.refs.length,refs=[...g.refs,...picks.filter(p=>!g.refs.some(a=>a.id===p.id))]
let n=refs.length-before
if(!n)return toast('所选规则已关联')
if(!refs.some(a=>a.m))return toast('规则组至少需要一条必须执行的规则')
revise(g,{refs})
save('场景规则组更新',`${g.name} ${fmt(g.v)} · 新增关联规则 ${n} 条：${picks.map(p=>get(p.id).name).join('、')}`)
close();detail(g.id);toast(`已添加 ${n} 条关联规则，规则组升级为 ${fmt(g.v)}`)
}
function fillGroupRefs(){
let g={name:val('name'),desc:val('desc'),biz:val('biz'),file:val('filetype'),agent:val('agent'),seal:val('seal'),refs:[]}
if(!g.desc&&!g.name)return toast('请先填写规则组名称与描述')
let c=matchRules(g)
if(!c.length)return toast('未匹配到可添加的原子规则，请在下方手动选择')
for(let {r} of c){let el=$('#ref'+r.id);if(el)el.value='必须'}
toast(`AI 已选择 ${c.length} 条关联规则，请核对后发布`)
}
function saveOrigin(id){
let p=get(id),text=($('#originText')?.value||'').trim()
if(!text)return toast('请填写制度原文')
let {intro,cs}=parse(text)
if(!cs.length||cs.some(c=>!c.body))return toast('条款正文不能为空')
if(new Set(cs.map(c=>c.no)).size!==cs.length)return toast('条款编号重复，请调整后再保存')
let old=rows(p),used=new Set()
for(let by of ['exact','body','title','no'])for(let c of cs)if(!c.id){
let m=old.filter(o=>!used.has(o.id)&&(by==='exact'?o.no===c.no&&o.body===c.body:o[by]===c[by]))
if(m.length===1){let x=m[0];c.id=x.id;used.add(x.id);if(x.title===c.title)c.name=x.name;if(x.pos&&!/^正文 · 第 \d+ 段$/.test(x.pos)&&!/^第.{1,8}章/m.test(text))c.pos=x.pos}
}
let del=old.filter(c=>!cs.some(o=>o.id===c.id)),mod=cs.filter(c=>c.id&&['name','title','body','no','pos'].some(k=>c[k]!==get(c.id)[k])),add=cs.filter(c=>!c.id)
if(!del.length&&!mod.length&&!add.length&&(p.intro||'')===intro){originEdit='';detail(id);return toast('制度原文没有变更')}
let oldSnap=old.map(snap)
revise(p,{intro});p.hist[0].rows=oldSnap
for(let c of del){revise(c,{deleted:true,on:false});rules(c).forEach(r=>r.on=false)}
for(let c of mod)revise(get(c.id),{name:c.name,title:c.title,body:c.body,no:c.no,pos:c.pos})
let ordered=cs.map(c=>c.id?get(c.id):{...c,id:uid('C'),pid:p.id,hist:[],v:1,on:true})
db.c=[...ordered,...db.c.filter(c=>c.pid!==p.id||c.deleted)]
let pend=mod.reduce((n,c)=>n+rules(c).filter(pending).length,0),off=del.reduce((n,c)=>n+rules(c).length,0)
originEdit=''
save('制度修订',`${p.name} ${fmt(p.v)} · 按原文更新：新增 ${add.length}、修改 ${mod.length}、删除 ${del.length} 条`)
detail(id)
toast(`原文已更新：修改 ${mod.length}、新增 ${add.length}、删除 ${del.length} 条条款`+(pend?`，${pend} 条原子规则待确认`:'')+(off?`，停用 ${off} 条规则`:''))
}
"""
rep("function toggle(id,confirmed=false){", new_funcs + "function toggle(id,confirmed=false){")

# 8) dispatch cases
rep("case 'fillG':fillG();return toast('已生成场景建议，可继续修改')",
    "case 'fillG':fillG();return toast('已生成场景建议，可继续修改')\n"
    "case 'fillRefs':return fillGroupRefs()\n"
    "case 'aiGroup':return aiGroupRules(id)\n"
    "case 'pickGroup':return pickGroupRules(id)\n"
    "case 'addGroupRules':return addGroupRules(id)\n"
    "case 'editOrigin':{originEdit=id;policyTab=0;policyFocus='';detail(id);return}\n"
    "case 'cancelOrigin':{originEdit='';detail(id);return}\n"
    "case 'saveOrigin':return saveOrigin(id)")
rep("case 'ptab':{policyTab=i;policyFocus=v||'';detail(policyShown);",
    "case 'ptab':{policyTab=i;policyFocus=v||'';if(i!==0)originEdit='';detail(policyShown);")
rep("if(id[0]==='P')policyTab=0;detail(id)}",
    "if(id[0]==='P'){policyTab=0;originEdit=''}detail(id)}")

io.open(WS, 'w', encoding='utf-8', newline='').write(s)
shutil.copy2(WS, E)
print('patched', len(s.encode('utf-8')))
