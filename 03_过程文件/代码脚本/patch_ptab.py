import io, os, shutil, sys

WS = r'F:\agentShare\outputs\印控AI制度管理\index.html'
E = r'E:\PMwork-wjh\svn\项目原型新版html文件\契约锁制度AI演示demo\index.html'

s = io.open(WS, encoding='utf-8').read()
orig = s

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        print('FAIL count', n, 'for', old[:80])
        sys.exit(1)
    s = s.replace(old, new)

# 1. globals
rep("let activeSeals=false,org=0,role='policyAdmin',moduleId=4,sealOpen=false,compact=innerWidth<=900",
    "let policyTab=0,policyFocus='',policyShown='',activeSeals=false,org=0,role='policyAdmin',moduleId=4,sealOpen=false,compact=innerWidth<=900")

# 2. originalText bare option
rep("const originalText=(p,cs=rows(p),focus='')=>`<article><h2>${txt(p.name)}　${tag(fmt(p.v))}</h2><p>${txt(p.intro)}</p>${cs.map(c=>`<div class=\"box ${focus===c.id?'focus':''}\"><b>${txt(c.no)}　${txt(c.title)}</b><p>${txt(c.body)}</p><small>${txt(c.pos)}</small></div>`).join('')}</article>`",
    "const originalText=(p,cs=rows(p),focus='',bare=false)=>`<article>${bare?'':`<h2>${txt(p.name)}　${tag(fmt(p.v))}</h2>`}<p>${txt(p.intro)}</p>${cs.map(c=>`<div class=\"box ${focus===c.id?'focus':''}\"><b>${txt(c.no)}　${txt(c.title)}</b><p>${txt(c.body)}</p><small>${txt(c.pos)}</small></div>`).join('')}</article>`")

# 3. replace t===1 block in detail
i1 = s.find("if(t===1){if(x.scene)")
i2 = s.find("\nif(t===2){", i1)
assert i1 > 0 and i2 > i1
old_block = s[i1:i2]

new_block = r"""if(t===1){if(x.scene)s+=pair([['生效场景',txt(x.scene)],...Object.entries({biz:'适用业务',target:'管理对象',owners:'责任岗位',risk:'风险等级',from:'生效时间',to:'失效时间',approval:'审批条件',ban:'禁止事项',exception:'例外处理'}).filter(([k])=>String(x.extra?.[k]||'')).map(([k,v])=>[v,txt(x.extra[k])])]);let cs=rows(x),n=count(cs,unmet),rs=cs.flatMap(c=>rules(c))
s+=pair([['制度类型',x.type],['适用组织',txt(x.org)],['来源',txt(x.src)],['条款数量',cs.length+' 条']])+(n?note(`当前制度有 ${n} 条条款未落地规则　${link('gaps:'+id,'快速落地')}`,true):'')+`<div class="between mt">${seg(['制度原文','制度条款 '+cs.length,'原子规则 '+rs.length],'ptab',policyTab)}<span>${link('stat:'+id,'控制情况')}</span></div>`
if(policyTab===0)s+=originalText(x,cs,policyFocus,true)
else if(policyTab===1)s+=`<div class="flex mt">${link('edit:'+id,'从原文提取条款')}${link('addc:'+id,'手动添加条款')}</div>`+cs.map(c=>`<div class="box"><div class="between">${link('open:'+c.id,txt(c.no+'　'+c.title))}${unmet(c)?link('gen:'+c.id,'生成规则'):status(c)}</div><p>${txt(c.body)}</p><small>${link('ptab:0:'+c.id,txt(c.pos))} · ${fmt(c.v)} · ${rules(c).length} 条关联规则</small>　${link('edit:'+c.id,'编辑条款')}${rules(c).length?'<div class="mt flex wrap">'+rules(c).map(r=>link('open:'+r.id,txt(r.name))).join('')+'</div>':''}</div>`).join('')
else s+=rs.length?cs.map(c=>{let rr=rules(c);return rr.length?`<h3>${txt(c.no+'　'+c.title)}<small class="muted">　${rr.length} 条规则</small></h3>`+rr.map(r=>ruleCard(r)).join(''):''}).join(''):`<div class="empty">当前制度还没有原子规则　${link('edit:'+id,'从原文提取条款')}</div>`
}"""
s = s[:i1] + new_block + s[i2:]

# 4. detail ending: replace-aware panel + policyShown
rep("panel(names[t]+'详情',s,foot)}",
    "let same=t===1&&policyShown===id&&!!$('.body .seg [data-a^=\"ptab\"]');if(t===1)policyShown=id;panel(names[t]+'详情',s,foot,false,same)}")

# 5. openItem reset tab for fresh policy open
rep("function openItem(id){if(id[0]==='L')return callDetail(calls[+id.slice(1)]);if(id[0]==='F')return fbDetail(get(id));detail(id)}",
    "function openItem(id){if(id[0]==='L')return callDetail(calls[+id.slice(1)]);if(id[0]==='F')return fbDetail(get(id));if(id[0]==='P')policyTab=0;detail(id)}")

# 6. clauses case reset
rep("case 'clauses':return detail(id);", "case 'clauses':policyTab=0;return detail(id);")

# 7. dispatch ptab
rep("case 'open':return openItem(id)",
    "case 'open':return openItem(id)\ncase 'ptab':{policyTab=i;policyFocus=v||'';detail(policyShown);let f=$('.body .focus');if(f)f.scrollIntoView({block:'center'});return}")

assert s != orig
io.open(WS, 'w', encoding='utf-8', newline='').write(s)
print('patched workspace', len(orig), '->', len(s))
