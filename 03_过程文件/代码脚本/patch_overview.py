import io, sys

WS = r'F:\agentShare\outputs\印控AI制度管理\index.html'
s = io.open(WS, encoding='utf-8').read()
orig = s

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        print('FAIL count', n, 'expected', count, 'for:', old[:100]); sys.exit(1)
    s = s.replace(old, new)

i1 = s.find('function monitor(){')
i2 = s.find('function overview(){', i1)
assert i1 > 0 and i2 > i1, (i1, i2)

new_monitor = r'''function unmatchedData(){return Array.from({length:58},(_,i)=>({org:orgs[i%3],t:date(i%30),s:['临时项目章跨区借用','境外代理签约','电子印模离线核验','合作方代管用印'][i%4]})).filter(l=>!org||company()===l.org)}
function misses(){let unmatched=unmatchedData();panel('未匹配制度数据',note('以下模拟业务未匹配制度，未执行规则组校验。')+unmatched.map(x=>`<div class="box between">${x.s}<small>${x.org} · ${x.t}</small></div>`).join(''),btn('new:1','新建制度','primary'))}
function monitor(){
let host=$('#monitor');if(!host)return
let data=localCalls().filter(l=>l.n<30),N=data.length,risks=data.filter(l=>l.rid),high=l=>['G1','G3','G5'].includes(l.gid),H=data.filter(high),R=H.filter(l=>l.rid),B=R.filter(l=>dis(l)==='阻断'),gaps=db.c.filter(unmet),conflicts=db.r.filter(pending),unmatched=unmatchedData(),M=unmatched.length
let hitR=N+M?N/(N+M)*100:0,highR=H.length?R.length/H.length*100:0,blockR=R.length?B.length/R.length*100:0
const sys=[['印控平台','Stamp'],['合同管理系统','FileSignature'],['档案系统','BookOpen'],['OA 系统','ClipboardList'],['人事系统','Users']],sysC=['#326bff','#8861f3','#12b89a','#e48417','#e84955']
let sysCnt=sys.map(([name])=>data.filter(l=>l.sys===name))
const ring=(pct,c,size=64)=>{let r=27,cir=2*Math.PI*r;return `<svg class="ov-ring" style="width:${size}px;height:${size}px" viewBox="0 0 64 64"><circle cx="32" cy="32" r="${r}" stroke="#edf1f8"/><circle cx="32" cy="32" r="${r}" stroke="${c}" stroke-linecap="round" stroke-dasharray="${(cir*pct/100).toFixed(1)} ${cir.toFixed(1)}"/></svg>`}
let topDims=[{k:'印章',icon:'Stamp',c:'#8861f3',fn:l=>({G1:'合同专用章',G2:'公章',G3:'公章',G5:'公章',G7:'合同专用章'})[l.gid]},{k:'组织',icon:'Building2',c:'#326bff',fn:l=>l.org},{k:'流程',icon:'GitPullRequestArrow',c:'#e48417',fn:l=>original(l.gid).biz},{k:'合同类型',icon:'FileText',c:'#12b89a',fn:l=>({G1:'采购合同',G7:'劳动合同'})[l.gid]}]
let tops=topDims.map(d=>{let m={};for(let l of risks){let v=d.fn(l);if(v)m[v]=(m[v]||0)+1}let arr=Object.entries(m).sort((a,b)=>b[1]-a[1]);let [val,n]=arr[0]||['—',0];return {d,val,n,pct:risks.length?100*n/risks.length:0}})
host.innerHTML=`<div class="between heading wrap"><div class="row"><h1>风控运营总览</h1><span class="tag blue">近 30 天</span><span class="tag green">外部系统已接入</span></div><div class="flex"><span class="muted">规则校验 <b>${num(N)}</b> 次 · 生效制度 <b>${count(db.p,effective)}</b> 份 · 生效规则 <b>${count(db.r,live)}</b> 条</span><button type="button" class="primary" data-a="go:5">查看调用记录</button></div></div>
<div class="ov-top">
<button type="button" class="card metric ov-rate" id="ovKpiCalls"><div class="row"><span class="symbol" style="--c:${colors[0]}">${ico('Layers',18)}</span>制度调用情况</div><strong>${num(N)}<small>次</small></strong><span class="ov-foot">当前系统与外部业务系统近 30 天规则调用 · <b>5</b> 个调用来源</span></button>
<button type="button" class="card metric ov-rate" id="ovKpiHit"><div class="row"><span class="symbol" style="--c:${colors[3]}">${ico('Activity',18)}</span>制度命中率</div><strong>${hitR.toFixed(1)}<small>%</small></strong><span class="ov-foot">命中制度 <b>${num(N)}</b> 次　未匹配 <b>${M}</b> 条</span>${ring(hitR,colors[3])}</button>
<button type="button" class="card metric ov-rate" id="ovKpiHigh"><div class="row"><span class="symbol" style="--c:#e48417">${ico('ShieldAlert',18)}</span>高风险场景识别率</div><strong>${highR.toFixed(1)}<small>%</small></strong><span class="ov-foot">识别有风险 <b>${num(R.length)}</b> 次　判定无风险 <b>${num(H.length-R.length)}</b> 次<br>命中后阻断率 <b>${blockR.toFixed(1)}%</b></span>${ring(highR,'#e48417')}</button>
<button type="button" class="card metric ov-rate" id="ovKpiGov"><div class="row"><span class="symbol" style="--c:#e84955">${ico('ShieldX',18)}</span>待治理事项</div><strong>${num(conflicts.length+gaps.length+M)}<small>条</small></strong><span class="ov-foot">制度冲突 <b>${conflicts.length}</b> · 制度空白 <b>${gaps.length}</b> · 未匹配 <b>${M}</b></span></button>
</div>
<div class="ov-mid">
<section class="card ov-calls"><div class="between"><h2>调用来源分布</h2><span class="tag">5 个调用来源</span></div><p class="muted mt">按业务系统查看近 30 天规则调用、占比与风险命中</p><div class="ov-stack">${sys.map(([name,''],i)=>`<i style="width:${N?100*sysCnt[i].length/N:0}%;background:${sysC[i]}"></i>`).join('')}</div><div class="ov-list">${sys.map(([name,ic],i)=>{let a=sysCnt[i],pct=N?100*a.length/N:0;return `<button type="button" class="ov-row ov-sysrow" data-sys="${name}" title="${name} · 查看调用记录"><span class="symbol" style="--c:${sysC[i]}">${ico(ic,16)}</span><span class="ov-rn"><b>${name}</b><small class="muted">风险 ${count(a,l=>l.rid)} 次</small></span><span class="ov-bar"><i style="width:${pct}%;background:${sysC[i]}"></i></span><span class="ov-rc"><b>${num(a.length)}</b><small>次 · ${pct.toFixed(1)}%</small></span>${ico('ChevronRight',14)}</button>`}).join('')}</div></section>
<section class="card ov-topcard"><div class="between"><h2>风险最高的对象</h2><span class="tag">按风险命中次数</span></div><p class="muted mt">近 30 天风险命中 ${num(risks.length)} 次，点击对象查看对应调用记录</p><div class="ov-list">${tops.map((t,i)=>`<button type="button" class="ov-row ov-toprow" data-top="${i}" title="近 30 天风险命中次数最高的${t.d.k}；点击查询对应调用记录"><span class="symbol" style="--c:${t.d.c}">${ico(t.d.icon,16)}</span><span class="ov-rk">${t.d.k}</span><span class="ov-rv grow">${txt(t.val)}</span><span class="ov-bar"><i style="width:${t.pct}%;background:${t.d.c}"></i></span><small class="ov-rc">${t.n} 次</small>${ico('ChevronRight',14)}</button>`).join('')}</div></section>
<section class="card ov-gov-card"><div class="between"><h2>制度治理与覆盖</h2><span class="tag">AI 发现待治理事项</span></div><p class="muted mt">待核对条款版本、未落地条款与未匹配业务数据</p><div class="ov-list"><button type="button" class="ov-row ov-govrow" id="ovGovConflict"><span class="symbol" style="--c:#e84955">${ico('ShieldAlert',16)}</span><span class="ov-gk"><b>制度冲突数量</b><small class="muted">条款与规则版本待核对</small></span><b class="ov-count" style="color:#e84955">${conflicts.length}</b>${ico('ChevronRight',14)}</button><button type="button" class="ov-row ov-govrow" id="ovGovGap"><span class="symbol" style="--c:#e48417">${ico('FileText',16)}</span><span class="ov-gk"><b>制度空白数量</b><small class="muted">有效条款尚未落地规则</small></span><b class="ov-count" style="color:#e48417">${gaps.length}</b>${ico('ChevronRight',14)}</button><button type="button" class="ov-row ov-govrow" id="ovGovMiss"><span class="symbol" style="--c:#e48417">${ico('Search',16)}</span><span class="ov-gk"><b>未匹配制度数据</b><small class="muted">已联动制度空白分析</small></span><b class="ov-count" style="color:#e48417">${M}</b>${ico('ChevronRight',14)}</button></div></section>
</div>`
let q=id=>host.querySelector('#'+id)
q('ovKpiCalls').onclick=()=>go(5)
q('ovKpiHit').onclick=()=>panel('制度命中率',note('命中制度指匹配到可执行规则组，包含校验通过的调用。')+shortcuts([['go:5','ListTree','命中制度的调用',num(N)],['misses','FileText','未匹配制度数据',M]]))
q('ovKpiHigh').onclick=()=>records('高风险场景 · 合同签署、外带审批、涉密用印',high,true)
q('ovKpiGov').onclick=()=>{let el=host.querySelector('.ov-gov-card');if(el)el.scrollIntoView({behavior:'smooth',block:'center'})}
host.querySelectorAll('[data-sys]').forEach(el=>el.onclick=()=>{let name=el.dataset.sys;records(name,l=>l.sys===name,true)})
host.querySelectorAll('[data-top]').forEach(el=>el.onclick=()=>{let t=tops[+el.dataset.top];if(t.val&&t.val!=='—')records(t.val+' · 风险命中',l=>l.rid&&t.d.fn(l)===t.val,true)})
q('ovGovConflict').onclick=()=>panel('制度冲突核对',note('以下规则依据的条款已有新版，需核对规则是否与新要求冲突。')+conflicts.map(r=>ruleCard(r)).join(''))
q('ovGovGap').onclick=()=>go(1,{}, {name:'制度空白 · 尚有未落地条款',fn:p=>rows(p).some(unmet)})
q('ovGovMiss').onclick=()=>misses()
}
'''
s = s[:i1] + new_monitor + s[i2:]

# dispatch misses
rep("case 'misses':return $('#monitor').shadowRoot.misses();", "case 'misses':return misses();")

# CSS before </head>
css = r'''<style id="ovStyle">
#monitor .ov-top{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr) minmax(0,1fr);gap:16px}
#monitor .ov-rate{align-items:flex-start;white-space:normal}
#monitor .ov-rate strong{color:var(--fg)}
#monitor .ov-rate strong small{font-size:14px;font-weight:500;margin-left:3px;letter-spacing:0;color:var(--m)}
#monitor .ov-rate .row{gap:9px;color:#525e72}
#monitor .ov-foot{display:block;font-size:12px;line-height:1.65;color:var(--m);margin-top:2px}
#monitor .ov-foot b{color:#3a4a63;font-weight:600}
#monitor .ov-ring{position:absolute;right:20px;bottom:22px;transform:rotate(-90deg);overflow:visible}
#monitor .ov-ring circle{fill:none;stroke-width:8}
#monitor .ov-mid{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr) minmax(0,1fr);gap:16px;margin-top:16px}
#monitor .ov-mid .card{min-width:0}
#monitor .ov-stack{display:flex;width:100%;height:8px;border-radius:5px;overflow:hidden;background:#eef2f8;margin:14px 0 6px}
#monitor .ov-stack i{display:block;height:100%}
#monitor .ov-list{display:flex;flex-direction:column;margin-top:6px}
#monitor .ov-row{display:flex;align-items:center;gap:10px;width:100%;height:auto;padding:11px 2px;border:0;border-radius:0;background:transparent;text-align:left;white-space:normal;justify-content:flex-start;color:inherit;font-weight:400;transition:background .15s}
#monitor .ov-row+.ov-row{border-top:1px solid #f1f3f8}
#monitor .ov-row:hover{background:#f8faff;color:inherit;border-color:transparent}
#monitor .ov-row .symbol{width:28px;height:28px;border-radius:8px;flex:none}
#monitor .ov-row .ov-bar{flex:1;min-width:34px;height:6px;background:#edf2fb;border-radius:4px;overflow:hidden}
#monitor .ov-row .ov-bar i{display:block;height:100%;border-radius:4px}
#monitor .ov-row .ov-rn{display:flex;flex-direction:column;gap:1px;min-width:0;flex:0 0 108px}
#monitor .ov-row .ov-rn b{font-weight:500;color:#3a4a63;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:13px}
#monitor .ov-row .ov-rn small{font-size:11px}
#monitor .ov-row .ov-rc{display:flex;flex-direction:column;align-items:flex-end;gap:0;min-width:86px;flex:none;line-height:1.35}
#monitor .ov-row .ov-rc b{font:600 15px/1.35 'Segoe UI',Arial;color:#1b2336;letter-spacing:-.2px}
#monitor .ov-row .ov-rc small{font-size:11px;color:var(--m);white-space:nowrap}
#monitor .ov-row>svg{color:#98a1af;flex:none}
#monitor .ov-toprow .ov-rk{flex:0 0 52px;font-size:13px;color:var(--m)}
#monitor .ov-toprow .ov-rv{font-weight:600;color:#1b2336;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
#monitor .ov-toprow .ov-bar{flex:0 0 58px}
#monitor .ov-toprow .ov-rc{min-width:48px;font-size:12px;color:var(--m);display:block}
#monitor .ov-govrow .ov-gk{display:flex;flex-direction:column;gap:2px;flex:1;min-width:0}
#monitor .ov-govrow .ov-gk b{font-weight:500;color:#3a4a63}
#monitor .ov-govrow .ov-gk small{font-size:11px}
#monitor .ov-govrow .ov-count{font:600 20px/1.2 'Segoe UI',Arial;letter-spacing:-.3px;flex:none;padding-right:4px}
#monitor .ov-govrow>svg{color:#98a1af;flex:none}
@media(min-width:1500px){#monitor .ov-rate{padding:22px 26px}}
@media(max-width:1280px){#monitor .ov-top{grid-template-columns:1fr 1fr}#monitor .ov-top #ovKpiCalls{grid-column:1/-1}#monitor .ov-mid{grid-template-columns:1fr 1fr}#monitor .ov-mid .ov-calls{grid-column:1/-1}}
@media(max-width:1000px){#monitor .ov-mid{grid-template-columns:1fr}}
@media(max-width:925px){#monitor .ov-top{grid-template-columns:1fr 1fr}#monitor .ov-top #ovKpiGov{grid-column:1/-1}}
@media(max-width:600px){#monitor .ov-top{grid-template-columns:1fr}#monitor .ov-top #ovKpiCalls,#monitor .ov-top #ovKpiGov{grid-column:auto}#monitor .ov-ring{width:48px!important;height:48px!important;right:14px;bottom:16px}#monitor .ov-mid{gap:9px}#monitor .ov-row .ov-rc{min-width:70px}#monitor .ov-toprow .ov-bar{display:none}}
</style></head>'''
assert s.count('</head>') == 1
s = s.replace('</head>', css, 1)

assert s != orig
io.open(WS, 'w', encoding='utf-8', newline='').write(s)
print('overview patched', len(orig), '->', len(s))
