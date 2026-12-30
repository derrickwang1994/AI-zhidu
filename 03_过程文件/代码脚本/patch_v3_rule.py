import io
p = r'F:\agentShare\outputs\印控AI制度管理\index.html'
s = io.open(p, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit('COUNT %d != %d for: %r' % (n, count, old[:140]))
    s = s.replace(old, new)

# 1. ruleForm cond component
old_cond = "field('触发条件 · 每行一个','conds',r.conds?.join('\\n'),'area','例如 申请人和监印人为同一人')"
new_cond = "`<div class=\"field cond-field\"><span>触发条件 <small class=\"muted\">支持多个条件，命中后按「处理方式」执行</small></span><div id=\"condRows\" class=\"cond-rows\"></div><div><button type=\"button\" class=\"soft\" data-a=\"addCond\">${ico('Plus',15)}添加条件</button></div></div>`"
rep(old_cond, new_cond)

rep("btn('saveR',id?'确认并发布新版本':'确认创建','primary'))\nruleSource(ai)}",
    "btn('saveR',id?'确认并发布新版本':'确认创建','primary'))\nrenderConds(r.conds&&r.conds.length?r.conds:['']);ruleSource(ai)}\nlet condRowsData=[]\nfunction condLabel(i){return '条件'+('一二三四五六七八九十'[i]||(i+1))}\nfunction renderConds(vals,focusIdx=-1){condRowsData=(vals&&vals.length?vals:['']).slice();let el=$('#condRows');if(!el)return;el.innerHTML=condRowsData.map((v,i)=>`<div class=\"cond-row\"><span class=\"cond-label\">${condLabel(i)}</span><input class=\"cond-input\" data-i=\"${i}\" value=\"${html(v)}\" placeholder=\"如：提交用印申请的组织与印章所属组织不一致\"><button type=\"button\" class=\"cond-del\" data-a=\"delCond:${i}\" aria-label=\"删除条件\" title=\"删除条件\">${ico('X',15)}</button></div>`).join('');if(focusIdx>=0){let inputs=$$('#condRows .cond-input');inputs[focusIdx]?.focus()}}\nfunction collectConds(){return $$('#condRows .cond-input').map(i=>i.value)}\nfunction addCondRow(){let v=collectConds();v.push('');renderConds(v,v.length-1)}\nfunction delCondRow(i){let v=collectConds();if(v.length<=1){renderConds(['']);return}v.splice(i,1);renderConds(v,Math.min(i,v.length-1))}")

# 2. ruleSource fill conds
old_fill = "for(let [k,v] of Object.entries({name:c.title+'校验',desc:c.body,scene:/申请|审批|复核/.test(c.body)?scenes[1]:/文件|归档/.test(c.body)?scenes[2]:scenes[0],risk:high?'高':'中',action:high?'阻断':'人工复核',join:cond.includes('\\n')?'任一满足':'全部满足',conds:cond}))$('#'+k).value=v}"
new_fill = "for(let [k,v] of Object.entries({name:c.title+'校验',desc:c.body,scene:/申请|审批|复核/.test(c.body)?scenes[1]:/文件|归档/.test(c.body)?scenes[2]:scenes[0],risk:high?'高':'中',action:high?'阻断':'人工复核',join:cond.includes('\\n')?'任一满足':'全部满足'}))$('#'+k).value=v;renderConds(cond.split('\\n'))"
rep(old_fill, new_fill)

# 3. saveR
rep("let o=readKeys('cid name desc scene join risk action conds');if(!o)return",
    "let o=readKeys('cid name desc scene join risk action');if(!o)return\nlet condList=collectConds().map(s=>s.trim()).filter(Boolean);if(!condList.length)return toast('请至少填写一个触发条件')")
rep("Object.assign(o,{conds:o.conds.split('\\n').map(s=>s.trim()).filter(Boolean),cv:c.v,pv:parent(c).v})",
    "Object.assign(o,{conds:condList,cv:c.v,pv:parent(c).v})")

# 4. helpers ruleGroups & groupRefs
rep("function detail(id){",
    """function ruleGroups(id){let r=get(id),gs=groups(r);panel('引用规则组',`<h1>${txt(r.name)}</h1><div class="row mt">${tag(id)} ${tag(fmt(r.v),'blue')} ${risk(r.risk)} ${action(r.action)}</div>`+note(gs.length?`该原子规则当前被 ${gs.length} 个场景规则组引用，点击规则组可查看详情。`:'该原子规则尚未被任何场景规则组引用。')+gs.map(g=>{let a=g.refs.find(a=>a.id===id);return `<div class="box between"><div><div class="row">${link('open:'+g.id,txt(g.name))} ${tag(a.m?'必须执行':'可选执行',a.m?'blue':'')}</div><small>${txt(g.biz)} · ${txt(g.agent)} · 引用 ${fmt(a.v)}${a.v!==r.v?'（最新 '+fmt(r.v)+'）':''}</small></div>${bad(g)?tag('引用失效','red'):stale(g)?tag('待确认','orange'):tag('已同步','green')}</div>`}).join(''),'')}
function groupRefs(id){let g=get(id),all=localCalls().filter(l=>belongs(l,id)),ls=all.slice(0,30);panel('场景引用记录',`<h1>${txt(g.name)}</h1><p class="muted mt">近 30 天该规则组共被调用 ${num(all.length)} 次${all.length>ls.length?'，以下展示最近 '+ls.length+' 条':''}</p>`+(ls.length?ls.map(l=>`<div class="box between"><div><div class="row">${link('open:'+l.id,txt(l.target))} ${l.rid?risk(l.risk):tag('通过','green')}</div><small>${txt(l.time)} · ${txt(l.sys)} · ${txt(l.biz)} · ${txt(l.op)}</small></div>${l.rid?action(l.action):''}</div>`).join(''):note('暂无调用记录')),btn('logs:'+id,'在调用记录中查看全部','primary'))}
function detail(id){""")

io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('rule patch ok', len(s))
