}else if(/\.(txt|md)$/i.test(f.name))s=await f.text()
if(!s.trim())throw Error()
return s.trim()}
async function readFile(f){if(!f)return;let out=$('#fileState'),target=$('#content');out.textContent='正在读取…';try{let s=await fileText(f);if(!out.isConnected||$('#file').files[0]!==f)return;target.value=s.trim();if(!val('name'))$('#name').value=f.name.replace(/\.[^.]+$/,'');out.textContent='已读取 '+s.trim().length+' 字，请核对原文。'
}catch{out.textContent='读取失败或未识别到文字，请换用文字版文件或粘贴原文。'}}
function parse(s){
let ls=s.split(/\r?\n/).map(v=>v.trim()).filter(Boolean),re=/^(第[零〇一二三四五六七八九十百千万两\d]+条(?:之[一二三四五六七八九十\d]+)?|\d+[.、]|[A-Za-z0-9_-]+(?=\s*【))\s*[：:]?\s*(.*)$/,numbered=ls.some(v=>re.test(v)),cs=[],intro='',chapter='',count=0
for(let l of ls){let m=l.match(re)
if(numbered&&!m){if(/^第.{1,8}章/.test(l)){chapter=l;count=0}else if(cs.length)cs.at(-1).body+='\n'+l;else intro+=(intro?'\n':'')+l;continue}
let no=m?m[1]:'第'+(cs.length+1)+'条',body=m?m[2]:l,title=body.match(/^【([^】]+)】/)?.[1]||''
if(title)body=body.slice(title.length+2).trim()
cs.push({no,title,body,pos:(chapter||'正文')+' · 第 '+(++count)+' 段'})
}
cs.forEach(c=>{c.title||=c.body.split(/须|应当|不得|[，。；：]/)[0].slice(0,18)||c.body.slice(0,12)||c.no;c.name=c.title})
return {intro,cs}}
function preview(){
let name=val('name'),org=val('org'),type=val('type'),s=val('content')
if($('#fileState')?.textContent.includes('正在'))return toast('文件读取中，请稍候');if(!name||!org||!s)return toast('请填写制度名称、组织和原文')
if(db.p.some(p=>p.name===name&&p.id!==editing))return toast('制度名称已存在，请更换名称或修订原制度')
let {intro,cs}=parse(s),p=editing?get(editing):null,old=p?rows(p):[]
if(!cs.length||cs.some(c=>!c.body))return toast('条款正文不能为空')
if(new Set(cs.map(c=>c.no)).size!==cs.length)return toast('条款编号重复，请调整后再提取')
let used=new Set()
for(let by of ['exact','body','title','no'])for(let c of cs)if(!c.id){
let matches=old.filter(o=>!used.has(o.id)&&(by==='exact'?o.no===c.no&&o.body===c.body:o[by]===c[by]))
if(matches.length===1){let x=matches[0];c.id=x.id;used.add(x.id);if(x.title===c.title)c.name=x.name;if(x.pos&&!/^正文 · 第 \d+ 段$/.test(x.pos)&&!/^第.{1,8}章/m.test(s))c.pos=x.pos}}
draft={p:{name,org,type,src:methods[originMethod],intro},cs};review()}
function changed(c){return !c.id||['name','title','body','no'].some(k=>c[k]!==get(c.id)[k])}
function diffs(){let old=editing?rows(get(editing)):[],del=old.filter(c=>!draft.cs.some(o=>o.id===c.id)),mod=draft.cs.filter(c=>c.id&&changed(c)),add=draft.cs.filter(c=>!c.id);return {del,mod,add}}
function review(){
amendIndex=-1;
let {del,mod,add}=diffs()
let affected=c=>c.id?rules(c).map(r=>`<div class="sub" style="max-width:none;white-space:normal">${txt(r.name)} → ${txt(groups(r).map(g=>g.name).join('、')||'未应用')}</div>`).join(''):''
panel('确认条款变更',`<h1>${txt(draft.p.name)}</h1>`+note(`新增 ${add.length} 条　修改 ${mod.length} 条　删除 ${del.length} 条`)+(del.length?note(`删除后自动停用 ${del.reduce((n,c)=>n+rules(c).length,0)} 条关联规则，含失效引用的规则组暂停执行。`,true):'')+(mod.length?note('修改条款后，相关规则和场景规则组将标记为待确认。确认新规则后，仍需单独切换规则组引用。'):'')+[...del,...draft.cs].map((c,i)=>`<div class="box">${del.includes(c)?tag('删除','red'):!c.id?tag('新增','green'):changed(c)?tag('修改','orange'):tag('未变更')} <b>${txt(c.no+' '+c.title)}</b>${mod.includes(c)?`<p class="muted">原文　${txt(get(c.id).no+' '+get(c.id).title+' '+get(c.id).body)}</p>`:''}<p>${txt(c.body)}</p><small>${txt(c.pos)}</small> ${!del.includes(c)?link('amend:'+(i-del.length),'调整条款'):''}${affected(c)}</div>`).join(''),btn('back','返回修改')+btn('apply','确认发布','primary'),true)}
function apply(){
let {del,mod,add}=diffs(),p=editing?get(editing):null
if(!p){p={id:uid('P'),...draft.p,hist:[],v:1,on:true};db.p.unshift(p)}
else{let old=rows(p).map(snap);if(!draft.cs.some((c,i)=>c.pos!==old[i]?.pos||c.id!==old[i]?.id)&&!del.length&&!mod.length&&!add.length&&['name','org','type','intro'].every(k=>draft.p[k]===p[k]))return toast('没有内容变更，无需发布')
revise(p,draft.p);p.hist[0].rows=old}
for(let c of del){revise(c,{deleted:true,on:false});rules(c).forEach(r=>r.on=false)}
for(let c of mod)revise(get(c.id),c)
for(let c of draft.cs)if(c.id)get(c.id).pos=c.pos
let ordered=draft.cs.map(c=>c.id?get(c.id):{...c,id:uid('C'),pid:p.id,hist:[],v:1,on:true})
db.c=[...ordered,...db.c.filter(c=>c.pid!==p.id||c.deleted)]
save('制度发布',`${p.name} ${fmt(p.v)} · 新增 ${add.length}、修改 ${mod.length}、删除 ${del.length} 条`);close();detail(p.id);toast('制度和条款已更新')}
let amendIndex=-1
function clauseForm(c={},pid='',i=-1){
amendIndex=i;let x=c.id?get(c.id):null
if(i<0)editing=x?x.pid:pid
panel(i>=0?'调整提取结果':x?'修订条款':'新建条款',(!x&&i<0?field('所属制度','pid',pid,db.p.map(p=>[p.id,p.name])):'')+field('条款名称','name',c.name)+`<div class="pair">${field('条款编号','no',c.no||'','','例如 第三条')}${field('原文位置','pos',c.pos||'','','例如 第二章 · 第 3 段')}</div>`+field('标题','title',c.title)+field('正文','body',c.body,'area')+(i<0?note('发布条款将同步更新所属制度原文和版本。'):''),btn('savec:'+(c.id||''),i<0?'预览变更':'保留调整','primary'))}
function oneClause(id,del=false){
let x=id?get(id):null,p=x?parent(x):amendIndex>=0?null:get(val('pid')),c={name:val('name'),no:val('no'),pos:val('pos'),title:val('title'),body:val('body')}
if(!del&&Object.values(c).some(v=>!v))return toast('请完整填写条款信息')
if(!del&&(!/^(第[零〇一二三四五六七八九十百千万两\d]+条(?:之[一二三四五六七八九十\d]+)?|\d+[.、])$/.test(c.no))) {
if(/^\d+$/.test(c.no))c.no='第'+c.no+'条'
else if(!/^[A-Za-z0-9_-]+$/.test(c.no))return toast('编号请使用“第三条”、数字或字母编号')
}
if(amendIndex>=0&&!del){if(draft.cs.some((o,i)=>i!==amendIndex&&o.no===c.no))return toast('编号重复');Object.assign(draft.cs[amendIndex],c);back();back();amendIndex=-1;return review()}
if(!del&&rows(p).some(o=>o.id!==id&&o.no===c.no))return toast('同一制度下的条款编号须唯一')
editing=p.id;let cs=rows(p).map(o=>Object.fromEntries(['id','name','title','no','body','pos'].map(k=>[k,o[k]])))
if(del){cs=cs.filter(o=>o.id!==id);cs.forEach((a,i)=>{if(/^正文 · 第 \d+ 段$/.test(a.pos))a.pos='正文 · 第 '+(i+1)+' 段'})}else if(id)Object.assign(cs.find(o=>o.id===id),c);else cs.push(c)
draft={p:{name:p.name,type:p.type,src:p.src,org:p.org,intro:p.intro},cs};review()}
function versionBody(x){
if(x.refs)return pair([['适用范围',txt([x.org,x.biz,x.file,x.seal].join(' · '))],['智能体',txt(x.agent)],['例外审批',x.ex+' '+txt(x.strategy)],['规则',x.refs.map(a=>txt(byVer(get(a.id),a.v).name)+' '+fmt(a.v)+(a.m?' 必须':' 可选')).join('<br>')]])+`<p>${txt(x.desc)}</p>`
if(x.conds)return `<p>${txt(x.desc)}</p><p>${txt(refName(x))} · 条款 ${fmt(x.cv)} · ${x.scene}</p><p>${x.join}　${txt(x.conds.join(' / '))}</p>${risk(x.risk)} ${action(x.action)}`
if(x.pid)return `<p>${txt(x.no+' '+x.title+' · '+x.pos)}</p><p>${txt(x.body)}</p>`
return `<p>${txt(x.type+' · '+x.org)}</p>`+originalText(x,x.rows||rows(x))}
function versions(id,v){let x=get(id);panel(v?'规则版本对比':'历史版本',(x.hist.length&&!v?note('历史版本默认折叠，展开可查看内容；点击「恢复」可将该版本内容恢复为新版本。'):'')+(v?[byVer(x,+v),x]:[x,...x.hist]).map((o,i)=>{let canRestore=!v&&i>0;return `<details class="box ver"><summary><span class="ver-t">${fmt(o.v)}　${txt(o.name)} ${o.v===x.v?'（当前）':v?'（引用中）':''}</span>${canRestore?btn('restore:'+id+':'+o.v,'恢复','mini'):''}</summary>${versionBody(o)}</details>`}).join('')+(x.hist.length?'':note('当前为首个版本。')))}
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
}


function ruleForm(id='',cid='',ai=false){
let r=id?get(id):{},cs=db.c.filter(c=>valid(c)||c.id===r.cid)
if(!cs.length)return toast('请先维护有效的制度条款')
editing=id;editMode=ai?'ai':'manual'
let c=get(cid||r.cid||cs[0].id)
panel(id?'编辑原子规则':ai?'AI 生成原子规则':'新建原子规则',field('关联条款 · 制度 / 版本 / 条款号','cid',c.id,cs.map(o=>[o.id,`${parent(o).name} ${fmt(parent(o).v)} · ${o.no} ${o.title}`]))+'<div id="source"></div>'+btn('fillRule','按条款生成建议','soft','Sparkles')+'<h3>规则定义</h3>'+field('规则名称','name',r.name)+field('规则描述','desc',r.desc,'area')+`<div class="pair">${field('适用场景','scene',r.scene,scenes)}${field('判断逻辑','join',r.join,['全部满足','任一满足'])}</div>`+field('触发条件 · 每行一个','conds',r.conds?.join('\n'),'area','例如 申请人和监印人为同一人')+`<div class="pair">${field('风险等级','risk',r.risk,['高','中','低'])}${field('建议处理方式','action',r.action,acts)}</div>`+(id?note('影响的场景规则组　'+txt(groups(r).map(g=>g.name).join('、')||'无')+'。发布后原有引用保持不变。'):'')+note('AI 建议为本地演示，请核对适用场景、触发条件及处置方式。'),btn('saveR',id?'确认并发布新版本':'确认创建','primary'))
ruleSource(ai)}
function ruleSource(fill=false){
let c=get(val('cid')),r=editing?get(editing):null
$('#source').innerHTML=(r&&pending(r)?note('原引用 '+fmt(r.cv)+'　'+txt(byVer(source(r),r.cv).body),true):'')+note('当前条款 '+fmt(c.v)+'　'+txt(c.body))
if(!fill)return
let high=/不得|禁止|严禁|不可|保密/.test(c.body),n=c.body.match(/提前\s*(\d+)\s*个工作日/),cond=n?`申请提前量不足 ${n[1]} 个工作日`:c.body.includes('当日归还')?'外带印章未当日归还\n归还后超过 1 个工作日未核销':c.body.includes('交接信息')?'保管人已变更但未登记交接信息':c.body.includes('异常')||c.body.includes('超范围')?'发生异常且未及时上报':c.body.includes('重新发起')?'合同变更或解除后未重新发起签署流程':c.body.includes('单独归档')?'涉密用印记录未单独归档':`未满足以下要求「${c.body}」`
for(let [k,v] of Object.entries({name:c.title+'校验',desc:c.body,scene:/申请|审批|复核/.test(c.body)?scenes[1]:/文件|归档/.test(c.body)?scenes[2]:scenes[0],risk:high?'高':'中',action:high?'阻断':'人工复核',join:cond.includes('\n')?'任一满足':'全部满足',conds:cond}))$('#'+k).value=v}
function readKeys(ks){let o=Object.fromEntries(ks.split(' ').map(k=>[k,val(k)]));if(Object.values(o).some(x=>!x)){toast('请完整填写必填信息');return null}return o}
function saveR(){
let o=readKeys('cid name desc scene join risk action conds');if(!o)return
if(db.r.some(r=>r.id!==editing&&r.name===o.name))return toast('已有同名规则，请修改名称')
let c=get(o.cid);if(!valid(c))return toast('来源无效，请先更换条款或恢复来源')
Object.assign(o,{conds:o.conds.split('\n').map(s=>s.trim()).filter(Boolean),cv:c.v,pv:parent(c).v})
let r=editing?get(editing):null
if(r){if(Object.keys(o).every(k=>JSON.stringify(r[k])===JSON.stringify(o[k])))return toast('未检测到变化');revise(r,o)}else{r={...o,id:uid('R'),v:1,hist:[],on:true};db.r.unshift(r)}
save('原子规则发布',r.name+' '+fmt(r.v)+' · '+refName(r));close();detail(r.id);toast('已发布 '+fmt(r.v)+(groups(r).length?'，规则组仍引用旧版':''))}
let chosen=''
function groupForm(id='',rid='',ai=false){
editing=id;let g=id?get(id):{},rs=db.r.filter(r=>live(r)||g.refs?.some(a=>a.id===r.id))
if(!rs.length)return toast('请先创建可执行的原子规则')
chosen=rid||rs[0].id
rs.sort((a,b)=>Number(b.id===chosen)-Number(a.id===chosen))
panel(id?'编辑场景规则组':ai?'AI 生成场景规则组':'新建场景规则组',(!id?`<div class="box">${field('依据原子规则生成建议','base',chosen,rs.map(r=>[r.id,r.name]))}${btn('fillG','AI 生成可调整方案','soft','Sparkles')}</div>`:'')+field('规则组名称','name',g.name)+field('描述','desc',g.desc,'area')+`<div class="flex gr-tools">${btn('fillRefs','AI 获取规则','soft','Sparkles')}</div>`+`<div class="pair">${field('适用组织','org',g.org||(org?company():'全集团'))}${field('适用印章','seal',g.seal||'全部印章')}${field('适用业务（流程）','biz',g.biz)}${field('适用文件类型','filetype',g.file||'全部文件')}${field('关联智能体','agent',g.agent)}${field('例外审批策略','ex',g.ex,policies)}</div><div id="strategybox">${field('触发条件与审批要求','strategy',g.strategy)}</div><h3>关联原子规则</h3>`+note('至少选择一条必须执行的规则。旧版默认保留，切换版本后发布生效。')+rs.map(r=>{let a=g.refs?.find(x=>x.id===r.id),st=a&&a.v!==r.v;return `<div class="option wrap"><div class="grow" style="min-width:200px">${txt(r.name)}　${risk(r.risk)} ${!live(r)?tag('失效','red'):pending(r)?tag('条款待同步','orange'):''}<div class="sub">${txt(refName(a?byVer(r,a.v):r))}</div></div>${st?sel('v'+r.id,[[a.v,fmt(a.v)+' 引用中'],[r.v,fmt(r.v)+' 最新']],a.v):fmt(r.v)}${sel('ref'+r.id,['不执行','必须','可选'],a?a.m?'必须':'可选':r.id===rid?'必须':'不执行',r.name)}${st?`<details style="width:100%"><summary>比较规则版本</summary>${versionBody(byVer(r,a.v))}<hr>${versionBody(r)}</details>`:''}</div>`}).join(''),btn('saveG',id?'确认引用并发布':'发布规则组','primary'),true)
if(ai)fillG();strategyUI()}
function strategyUI(){$('#strategybox').hidden=val('ex')===policies[0]}
function fillG(){let r=get(val('base')),p=parent(source(r)),file=r.scene===scenes[2]
for(let [k,v] of Object.entries({name:r.name+'场景组',desc:`依据《${p.name}》执行${r.name}，命中时建议${r.action}。`,org:p.org,seal:r.name.includes('合同')?'合同专用章':'全部印章',biz:r.scene+'审批',filetype:file?'待审文件':'全部文件',agent:r.scene+'智能体',ex:policies[0]}))$('#'+k).value=v
for(let x of $$('select[id^="refR"]'))x.value=x.id==='ref'+r.id?'必须':'不执行'
strategyUI()}
function saveG(){
let o=readKeys('name desc org seal biz filetype agent ex');if(!o)return
o.file=o.filetype;delete o.filetype;o.strategy=o.ex===policies[0]?'':val('strategy')
if(o.ex!==policies[0]&&!o.strategy)return toast('请填写例外审批要求')
if(db.g.some(g=>g.name===o.name&&g.id!==editing))return toast('已有同名规则组')
o.refs=db.r.filter(r=>['必须','可选'].includes(val('ref'+r.id))).map(r=>({id:r.id,m:val('ref'+r.id)==='必须',v:Number(val('v'+r.id))||r.v}))
if(!o.refs.some(a=>a.m))return toast('请至少选择一条必须执行规则')
if(bad(o))return toast('请移除失效规则、切换到有效版本或恢复来源')
let g=editing?get(editing):null
if(g){revise(g,o);g.on=true}else{g={...o,id:uid('G'),on:true,v:1,hist:[]};db.g.unshift(g)}
save('场景规则组发布',g.name+' '+fmt(g.v)+' · '+g.refs.map(a=>a.id+' '+fmt(a.v)).join('、'));close();detail(g.id);toast('规则组已发布')}
const groupConcepts=[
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
const rulePickRow=(r,hit='',checked=true)=>`<div class="option wrap"><label class="grow flex" style="align-items:flex-start;min-width:210px;cursor:pointer"><input type="checkbox" class="opt-check" id="gr_${r.id}"${checked?' checked':''}><span class="grow"><b>${txt(r.name)}</b> ${risk(r.risk)} ${action(r.action)}${pending(r)?' '+tag('条款待同步','orange'):''}<span class="sub" style="display:block;max-width:none;white-space:normal">${txt(r.conds.join(' / '))}</span>${hit?`<span class="sub" style="display:block;max-width:none;white-space:normal">匹配依据：${txt(hit)}</span>`:''}</span></label>${sel('grm_'+r.id,['必须','可选'],'必须',r.name)}</div>`
function aiGroupRules(id){
let g=get(id),c=matchRules(g)
if(!c.length)return panel('AI 获取规则',`<h1>${txt(g.name)}</h1>`+note('AI 已检索当前全部可执行原子规则，未发现与描述、适用业务和文件类型匹配且尚未关联的规则。可以手动添加关联规则。')+`<p class="muted">当前已关联 ${g.refs.length} 条规则：${txt(g.refs.map(a=>get(a.id).name).join('、')||'无')}</p>`,btn('back','返回')+btn('pickGroup:'+id,'手动添加关联规则','primary','Plus'))
panel('AI 获取规则',`<h1>${txt(g.name)}</h1>`+note(`AI 已根据描述、适用业务、文件类型与关联智能体，从原子规则库匹配到 ${c.length} 条建议规则，默认勾选为「必须」。取消不需要的规则或调整执行方式后确认添加。`)+c.map(({r,hit})=>rulePickRow(r,hit.join('、'))).join(''),btn('back','取消')+btn('addGroupRules:'+id,'添加所选规则','primary'))
}
function pickGroupRules(id){
let g=get(id),rs=db.r.filter(r=>live(r)&&!g.refs.some(a=>a.id===r.id))
panel('手动添加关联规则',`<h1>${txt(g.name)}</h1>`+(rs.length?note(`从原子规则库选择要关联的规则，可为每条规则设置「必须」或「可选」。当前已关联 ${g.refs.length} 条。`)+rs.map(r=>rulePickRow(r,'',false)).join(''):note('原子规则库中没有可继续添加的规则。')),btn('back','取消')+(rs.length?btn('addGroupRules:'+id,'添加所选规则','primary'):''))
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
function toggle(id,confirmed=false){
let x=get(id)
if(!x.on&&(x.deleted||x.pid&&!parent(x).on||x.conds&&!valid(source(x))||x.refs&&bad(x)))return toast('来源或引用无效，请先恢复关联对象')
if(!confirmed)return panel('确认'+(x.on?'停用':'启用'),`<h2>${txt(x.name)}</h2>`+note(x.on?'停用后该对象不再执行。依赖它的规则与规则组将暂停执行，历史记录保留。':'恢复后，来源和引用均有效的对象可继续执行。',x.on),btn('back','取消')+btn('yesToggle:'+id,'确认','primary'))
x.on=!x.on;save(x.on?'启用':'停用',x.name);close();toast('已'+(x.on?'启用':'停用'))}
function changes(){
let rs=db.r.filter(pending),gs=db.g.filter(g=>stale(g)||bad(g))
panel('待确认版本变更',`<h3>条款影响的原子规则 · ${rs.length}</h3>`+rs.map(r=>`<div class="box"><div class="between"><b>${txt(r.name)}</b>${link('edit:'+r.id,'核对并同步')}</div><p>${txt(refName(r))}</p><small>影响 ${txt(groups(r).map(g=>g.name).join('、')||'暂无规则组')}</small></div>`).join('')+`<h3>受影响的场景规则组 · ${gs.length}</h3>`+gs.map(g=>`<div class="box"><div class="between"><b>${txt(g.name)}</b>${link('open:'+g.id,'查看影响')}</div><p>${txt(g.agent)} · ${gsState(g)}</p>${g.refs.map(a=>{let r=get(a.id);return !live(r)||pending(r)||r.v!==a.v?`<p>${txt(r.name)}　${!live(r)?'失效':r.v!==a.v?fmt(a.v)+' → '+fmt(r.v):'来源条款待同步'}</p>`:''}).join('')}</div>`).join('')+(!rs.length&&!gs.length?note('当前没有待确认的变更'):''))
}


function feedback(id=''){
let l=id.startsWith('L')?calls[+id.slice(1)]:null,cid=l?original(l.rid||l.rs[0]).cid:id.startsWith('R')?source(get(id)).id:id
panel('提交反馈',(l?note(l.id+' · '+l.target+' · '+l.time):'')+field('反馈类型','type',types[0],types)+field('来源端','channel',channels[0],channels)+field('关联制度条款','cid',cid,db.c.filter(c=>!c.deleted||c.id===cid).map(c=>[c.id,parent(c).name+' · '+c.no+' '+c.title+(c.deleted?'（已删除）':'')]))+field('问题描述','msg','','area','说明遇到的问题及预期处理方式'),btn('sendfb:'+(l?.id||''),'提交反馈','primary'))}
function fbDetail(x){let c=get(x.cid)
panel('反馈处理',`<div class="row"><h1>${x.type}</h1>${fbstate(x)}</div><div class="box"><p>${txt(x.msg)}</p><small>${x.op} · ${x.channel} · ${x.time}</small></div><h3>关联条款</h3>${link('open:'+c.id,txt(parent(c).name+' · '+c.no+' '+c.title))}<p class="mt">${txt(c.body)}</p>`+(x.log?link('open:'+x.log,'回看调用记录'):'')+(x.status==='已处理'?note('处理人　'+(x.by||'林悦')+' · '+x.done+'<br>'+txt(x.reply)):field('处理意见','reply',x.reply,'area','记录分析结果和制度优化措施')),x.status==='已处理'?'':(c.deleted?'':btn('improve:'+x.id,'修订条款'))+btn('accept:'+x.id,x.status==='待处理'?'受理':'保存进度')+btn('finish:'+x.id,'办结','primary'))}
function chatbot(){
panel('AI 查询',`<div class="row">${symbol('Sparkles',colors[1])}<h2>查询制度与规则</h2></div>${note('本地模拟问答，按名称、编号、关键词与状态检索当前数据。可继续追问关联对象。')}<div class="flex wrap">${['有哪些未落地条款','查高风险原子规则','印章外带相关制度','合同场景规则组'].map((s,i)=>btn('q:'+i,s,'bare')).join('')}</div><div id="chatlog">${chat.join('')}</div>`,`<input id="question" class="grow" placeholder="输入问题，例如 R1 关联哪些规则组">${btn('askSend','发送','primary','Send')}`,false,current&&!!$('#question'))
body.scrollTop=body.scrollHeight;$('#question').focus()}
let lastIds=[]
function answer(q){
if(!q)return toast('请输入问题')
q=q.replace(/还?没(有)?落地(规则)?|尚未落地规则?/g,'未落地').replace(/还?没(有)?应用(到)?(具体)?场景|尚未应用(到)?(具体)?场景/g,'未应用').replace(/(尚未|没有|还没)关联(到)?(任何)?场景规则组/g,'未应用')
let t=/未落地/.test(q)?2:/未应用/.test(q)?3:/规则组|场景组/.test(q)?4:/原子规则|哪些规则|查规则/.test(q)?3:/条款/.test(q)?2:/制度/.test(q)?1:0,ids=q.toUpperCase().match(/[PCRG]\d+/g),sourceIds=ids||(/它|这些|关联|对应|来源/.test(q)?lastIds:[]),base=(sourceIds||[]).map(get).filter(Boolean)
function related(x){let a=[x.id];if(x.pid)a.push(x.pid,...rules(x).flatMap(r=>[r.id,...groups(r).map(g=>g.id)]));else if(x.conds)a.push(x.cid,source(x).pid,...groups(x).map(g=>g.id));else if(x.refs)for(let e of x.refs){let r=get(e.id);a.push(r.id,r.cid,source(r).pid)}else for(let c of rows(x))a.push(...related(c));return a}
let term=q.replace(/[PCRG]\d+/ig,'').replace(/场景规则组|规则组|原子规则|未落地|未应用|[高中低]风险|制度条款|条款|制度|当前|现在|找出|名字|名称|关于|看看|查找|查询|请问|请|列出|帮我|哪些|所有|全部|查|有没有|还有|多少|相关|关联|对应|来源|这些|它们|它|有|的|是|和|了|吗|到|尚未|应用|场景|规则|？|\?|[，。 \u3000]/g,'')
let exact=[...db.p,...arr(2),...db.r,...db.g].filter(x=>q.includes(x.name)).sort((a,b)=>b.name.length-a.name.length)[0]
if(exact&&!ids){base=[exact];term='';if(!/关联|哪些|对应|引用|属于|来源/.test(q))t=0}
let a=(t?arr(t):[...db.p,...arr(2),...db.r,...db.g]).filter(x=>(!ids||base.length)&&(!base.length||base.some(b=>(t?related(b):[b.id]).includes(x.id)))&&(!q.includes('未落地')||x.pid&&unmet(x))&&(!q.includes('未应用')||x.conds&&unused(x))&&(!/[高中低]风险/.test(q)||x.risk===q.match(/([高中低])风险/)[1])&&(!term||searchText(x).includes(term.toLowerCase())||x.name.includes(q)))
lastIds=a.map(x=>x.id);chat.push(`<div class="chat">${txt(q)}</div><b>${a.length?'找到 '+a.length+' 条结果':'没有匹配记录，请尝试名称、编号或更短的关键词。'}</b>`+a.map(x=>`<div class="box between">${link('open:'+x.id,txt(x.name))}<small>${names[' PCRG'.indexOf(x.id[0])]} · ${x.id} · ${fmt(x.v)}</small></div>`).join(''));chatbot()}
function help(i=1){if(role==='sealAdmin')return panel('帮助中心',note('在印章列表中查看管理员和签章人。处理权限变更申请后，印章列表与风险状态将同步更新。')+shortcuts([['menu:12','SquareCheck','查看印章审批'],['menu:13','ShieldAlert','查看印章风险'],['profile','UserRound','切换身份与演示角色']]))
let pages=[`<h3>整体说明</h3><p>制度库维护原文，条款在制度内容中维护。原子规则定义判断条件，场景规则组按业务范围发布。业务调用记录保留当时的执行结果。</p>`, `<h3>推荐演示路径</h3>${[['待确认版本变更','todo:2','先同步外带条款，再决定规则组切换到哪个版本。'],['条款落地','todo:0','选择未落地条款，调整生成建议后发布规则。'],['快速搭建场景','todo:1','为未应用规则配置执行方式与例外审批。'],['反馈处理','go:6','受理意见，修订条款后回到反馈列表办结。']].map(([s,k,d],j)=>`<div class="box">${link(k,(j+1)+'　'+s)}<p>${d}</p></div>`).join('')}`,`<h3>版本和统计逻辑</h3><p>条款按编号和正文识别变更，修订后请核对配对。修改条款后，关联规则等待人工确认。规则组保留旧版引用，直到管理员明确选择新版并发布。\n\n条款删除会停用规则，存在失效规则的规则组暂停执行。历史调用快照保持原样。\n\n每条调用只计一次风险处置，例外审批优先单列。同期比较使用此前相同天数。待办按全库统计，与时间、规则组筛选无关。</p>`,`<h3>修订记录</h3><p>2026-12-28　制度原文改为可编辑的全文文本，保存后同步更新制度条款并联动原子规则待确认；场景规则组描述下方新增「AI 获取规则」与「手动添加关联规则」。<br>2026-12-28　总览改为与运行分析一致的卡片结构；新建制度支持外部知识库、第三方系统同步获取数据；历史版本默认折叠并支持恢复至低版本；制度详情「控制情况」改为「制度执行情况」。<br>2026-12-28　制度详情改为制度原文、制度条款、原子规则三个并列页签，条款定位回到原文对应条款。<br>2026-12-28　恢复风控运营总览与四种制度新建方式，条款集中在制度内容中管理。<br>2026-12-28　加入契约锁侧栏、组织身份与演示角色切换、个人信息及印章管控视图。<br>2026-12-28　创建需求。完成制度、条款、原子规则与场景规则组的同级导航和版本追溯。</p>`]
panel('演示指南',seg(['整体说明','原型','原型逻辑','修订记录'],'guide',i)+pages[i]+note('独立 PC 演示。AI、系统同步和业务调用使用本地模拟数据。修改保存在此浏览器，导出内容为当前数据。'),btn('reset','重置演示数据','','RotateCcw'),false,!!$('.body .seg [data-a^="guide"]'))}
function download(rows,name){
let csv=rows.map(a=>a.map(v=>{let s=String(v??'');return '"'+(/^[=+\-@\t\r]/.test(s)?"'":'')+s.replaceAll('"','""')+'"'}).join(',')).join('\r\n')
let a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff',csv],{type:'text/csv;charset=utf-8'}));a.download=name+'-'+date()+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000);toast('已生成 '+name+'.csv')}
function openItem(id){if(id[0]==='L')return callDetail(calls[+id.slice(1)]);if(id[0]==='F')return fbDetail(get(id));if(id[0]==='P'){policyTab=0;originEdit=''}detail(id)}
function audit(){panel('变更历史',db.log.map(l=>`<div class="box"><div class="between"><b>${txt(l.type)}</b><small>${l.op}　${l.time}</small></div><p>${txt(l.msg)}</p></div>`).join(''),btn('exportAudit','导出变更历史','','Download'))}
function dispatch(key,el){
let [k,id='',v]=key.split(':'),i=Number(id)
switch(k){
case 'go':return go(i)
case 'activeSeals':return selectMenu(11,true)
case 'collapse':case 'menu':case 'profile':case 'idPick':case 'rolePick':case 'quick':case 'tasks':case 'messages':case 'other':case 'template':case 'sealInfo':case 'sealVerdict':return shellAction(k,id,i)
case 'chart':chart=i;return overview()
case 'rank':rank=i;return overview()
case 'kpi':return records(kNames[i],kFns[i])
case 'riskRecords':return records('风险处置',kFns[1])
case 'dis':return records(dispos[i],x=>dis(x)===dispos[i])
case 'misses':return misses();case 'todo':if(!i)return go(1,{}, {name:'含未落地条款的制度',fn:p=>rows(p).some(unmet)});if(i===1)return go(3,{}, {name:'未应用原子规则',fn:unused});if(i===2)return changes();return go(6,{}, {name:'未办结反馈',fn:x=>x.status!=='已处理'})
case 'stat':return stat(id)
case 'statlog':return records(get(id).name+(v!==undefined?' · '+dispos[v]:''),l=>belongs(l,id)&&(v===undefined||part(l,id)&&dis(l)===dispos[v]))
case 'logs':return records(get(id).name,l=>l.gid===id,true)
case 'clear':return go(tab)
case 'prev':case 'next':page+=k==='prev'?-1:1;results();return scrollTo(0,0)
case 'fold':{let name=$('#result')._keys[i];fold.has(name)?fold.delete(name):fold.add(name);return results()}
case 'open':return openItem(id)
case 'ptab':{policyTab=i;policyFocus=v||'';if(i!==0)originEdit='';detail(policyShown);let f=$('.body .focus');if(f)f.scrollIntoView({block:'center'});return}
case 'more':{let x=get(id);return panel('更多操作',`<h2>${txt(x.name)}</h2><div class="mt">${btn('hist:'+id,'历史版本','bare todo','History')}${btn('toggle:'+id,x.on?'停用':'启用','bare todo','Power')}${tab===2?btn('del:'+id,'删除条款','bare todo','Trash2'):tab===1||tab===4?btn('stat:'+id,id[0]==='P'?'制度执行情况':'控制情况','bare todo','Activity'):btn('feedback:'+id,'提交反馈','bare todo','MessageSquare')}</div>`)}
case 'toggle':case 'yesToggle':return toggle(id,k==='yesToggle')
case 'hist':case 'compare':return versions(id,v)
case 'restore':return restoreVersion(id,+v)
case 'origin':{let p=get(id);panel('制度原文',originalText(p,rows(p),v));$('.body .focus')?.scrollIntoView({block:'center'});return}
case 'pin':{let r=byVer(get(id),+v);return panel('规则组引用的原子规则','<h1>'+txt(r.name)+'　'+tag(fmt(r.v),'blue')+'</h1>'+versionBody(r)+'<h3>引用的制度条款</h3><div class="box"><p>'+txt(byVer(source(r),r.cv).body)+'</p>'+link('trace:'+id+':'+v,'定位到制度原文')+'</div>',btn('open:'+id,'查看当前规则')+btn('compare:'+id+':'+v,'对比新版','primary'))}
case 'trace':{let r=v?byVer(get(id),+v):get(id),c=source(r),p=byVer(parent(c),r.pv);panel('引用时的制度原文',originalText(p,p.rows||rows(p),c.id));$('.body .focus')?.scrollIntoView({block:'center'});return}
case 'clauses':policyTab=0;return detail(id);case 'gaps':return panel('未落地条款 · '+txt(get(id).name),rows(get(id)).filter(unmet).map(c=>`<div class="box"><div class="between">${link('open:'+c.id,txt(c.no+' '+c.title))}${link('gen:'+c.id,'生成规则')}</div><p>${txt(c.body)}</p></div>`).join(''))
case 'new':case 'ai':{let a=k==='ai';if(i===1)return legacyNew();if(i===2)return a?panel('自动提取条款',field('选择制度','pick',db.p[0].id,db.p.map(p=>[p.id,p.name]))+note('核对制度原文，补充尚未维护的条款，再提取并确认。'),btn('extract','核对原文','primary')):clauseForm();if(i===3)return ruleForm('','',a);return groupForm('','',a)}
case 'extract':return policyForm(val('pick'))
case 'edit':{let x=get(id);return x.pid?clauseForm(x):x.conds?ruleForm(id):x.refs?groupForm(id):policyForm(id)}
case 'pull':{let [a,b]=samples[+val('sample')];$('#name').value=a;$('#content').value=b;return toast('已读取示例制度')}
case 'chatSample':$('#chatraw').value='林经理：项目章领用须提前 1 个工作日登记。\n陈主管：项目章不得用于对外担保。';return
case 'parseChat':{let s=val('chatraw');if(!s)return toast('请先填写聊天记录');let raw=val('content'),n=parse(raw).cs.length;$('#content').value=[raw,...s.split('\n').filter(Boolean).map(l=>'第'+(++n)+'条 '+l.replace(/^.{1,20}?[：:]\s*/,''))].filter(Boolean).join('\n');if(!val('name'))$('#name').value=s.includes('项目章')?'项目章领用管理办法':'用印管理补充规定';return toast('已解析到原文，请核对')}
case 'preview':return preview()
case 'apply':return apply()
case 'addc':return clauseForm({},id)
case 'amend':return clauseForm(draft.cs[i],'',i)
case 'savec':return oneClause(id)
case 'del':return oneClause(id,true)
case 'gen':return ruleForm('',id,true)
case 'build':return groupForm('',id,true)
case 'fillRule':ruleSource(true);return toast('已按条款生成建议，可继续修改')
case 'fillG':fillG();return toast('已生成场景建议，可继续修改')
case 'fillRefs':return fillGroupRefs()
case 'aiGroup':return aiGroupRules(id)
case 'pickGroup':return pickGroupRules(id)
case 'addGroupRules':return addGroupRules(id)
case 'editOrigin':{originEdit=id;policyTab=0;policyFocus='';detail(id);return}
case 'cancelOrigin':{originEdit='';detail(id);return}
case 'saveOrigin':return saveOrigin(id)
case 'saveR':return saveR()
case 'saveG':return saveG()
case 'feedback':return feedback(id)
case 'sendfb':{let a=readKeys('type channel cid msg');if(!a)return;db.f.unshift({...a,id:uid('F'),log:id,time:now(),op:who(),status:'待处理',reply:''});save('提交反馈',a.msg);close();return toast('反馈已提交，可在日常反馈中处理')}
case 'improve':case 'accept':case 'finish':{let x=get(id);if(k==='finish'&&!val('reply'))return toast('办结前请填写处理意见')
x.reply=val('reply');x.status=k==='finish'?'已处理':'处理中';x.done=now();x.by=who();save('反馈'+x.status,x.id+' '+x.reply);close();if(k==='improve')return clauseForm(get(x.cid));return toast('反馈'+x.status)}
case 'ask':return chatbot()
case 'q':return answer(el.textContent.trim())
case 'askSend':return answer(val('question'))
case 'audit':return audit()
case 'exportAudit':return download([['时间','操作人','操作','内容'],...db.log.map(l=>[l.time,l.op,l.type,l.msg])],'变更历史')
case 'csv':return download([['调用时间','调用系统','调用智能体','规则组','行为类型','主体','组织','执行规则','命中规则','风险','处置','例外策略','操作人'],...filtered.map(l=>{let g=original(l.gid);return [l.time,l.sys,g.agent,g.name,g.biz,l.target,l.org,l.rs.map(i=>byVer(original(i),1).name+' V1.0').join('、'),l.rid?byVer(original(l.rid),1).name:'',l.risk,dis(l),l.exc?g.ex:'否',l.op]})],'调用记录')
case 'report':{let a=localCalls().filter(l=>l.n<period&&belongs(l,scope));return download([['统计日期','规则组',...kNames,...dispos.slice(0,3)],...chartPoints.map(([t])=>{let b=a.filter(l=>l.time.startsWith(t));return [t,scope?get(scope).name:'全部',...kFns.map(f=>count(b,f)),...dispos.slice(0,3).map(s=>count(b,l=>dis(l)===s))]})],'风控总览')}
case 'help':return help()
case 'guide':return help(i)
case 'reset':return panel('确认重置',note('将清除本演示在当前浏览器中的所有修改，恢复初始样例数据。此操作无法撤销。',true),btn('back','取消')+btn('yesReset','重置','primary'))
case 'yesReset':db=seed();org=0;moduleId=4;role='policyAdmin';sealOpen=false;try{localStorage.removeItem(key)}catch{}chat=[];lastIds=[];scope='';period=30;rank=chart=0;go(0);return toast('已重置演示数据')
case 'close':return close()
case 'back':amendIndex=-1;return back()
}}
document.onclick=e=>{if(e.target===mask)return close();let el=e.target.closest('[data-a]');if(el){tip.hidden=true;dispatch(el.dataset.a,el)}}
document.oninput=e=>{if(e.target.id==='search'){query=e.target.value.trim();page=1;results()}}
document.onchange=e=>{let t=e.target,k=t.id
if(k==='identity')return switchContext('id',t.value)
if(k==='roleSelect')return switchContext('role',t.value)
if(k==='scopePick'){scope=t.value;overview()}
if(k==='period'){period=+t.value;overview()}
if(k==='page'){page=parseInt(t.value)||1;results()}
if(k.startsWith('filter')){filters[dimensions()[+k.slice(6)][0]]=t.value;page=1;fold.clear();results()}
if(k==='group'){group=t.value;secondary='';page=1;fold.clear();render()}if(k==='second'){secondary=t.value;page=1;fold.clear();results()}
if(k==='method')methodUI()
if(k==='file')readFile(t.files[0])
if(k==='cid'&&$('#source'))ruleSource(editMode==='ai')
if(k==='ex')strategyUI()}
document.onkeydown=e=>{if($('#publisher')){if(e.key==='Escape')$('#publisher').cancel();return}if(e.key==='Escape'&&current){amendIndex=-1;back()};if(e.key==='Enter'&&e.target.id==='question')answer(val('question'));if(e.key==='Enter'&&e.target.id==='page')e.target.blur();if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();if(role==='sealAdmin')return shortcutsPanel('quick');if(!current)chatbot();else if($('#question'))$('#question').focus();else toast('请先关闭当前面板')}}
render()


</script><script type="text/plain" id="licenses">Lucide Icons
ISC License

Copyright (c) 2026 Lucide Icons and Contributors

Permission to use, copy, modify, and/or distribute this software for any
purpose with or without fee is hereby granted, provided that the above
copyright notice and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

---

The following Lucide icons are derived from the Feather project:

airplay, alert-circle, alert-octagon, alert-triangle, aperture, arrow-down-circle, arrow-down-left, arrow-down-right, arrow-down, arrow-left-circle, arrow-left, arrow-right-circle, arrow-right, arrow-up-circle, arrow-up-left, arrow-up-right, arrow-up, at-sign, calendar, cast, check, chevron-down, chevron-left, chevron-right, chevron-up, chevrons-down, chevrons-left, chevrons-right, chevrons-up, circle, clipboard, clock, code, columns, command, compass, corner-down-left, corner-down-right, corner-left-down, corner-left-up, corner-right-down, corner-right-up, corner-up-left, corner-up-right, crosshair, database, divide-circle, divide-square, dollar-sign, download, external-link, feather, frown, hash, headphones, help-circle, info, italic, key, layout, life-buoy, link-2, link, loader, lock, log-in, log-out, maximize, meh, minimize, minimize-2, minus-circle, minus-square, minus, monitor, moon, more-horizontal, more-vertical, move, music, navigation-2, navigation, octagon, pause-circle, percent, plus-circle, plus-square, plus, power, radio, rss, search, server, share, shopping-bag, sidebar, smartphone, smile, square, table-2, tablet, target, terminal, trash-2, trash, triangle, tv, type, upload, x-circle, x-octagon, x-square, x, zoom-in, zoom-out

The MIT License (MIT) (for the icons listed above)

Copyright (c) 2013-present Cole Bemis

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

PDF.js

                                 Apache License
                           Version 2.0, January 2004
                        http://www.apache.org/licenses/

   TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION

   1. Definitions.

      "License" shall mean the terms and conditions for use, reproduction,
      and distribution as defined by Sections 1 through 9 of this document.

      "Licensor" shall mean the copyright owner or entity authorized by
      the copyright owner that is granting the License.

      "Legal Entity" shall mean the union of the acting entity and all
      other entities that control, are controlled by, or are under common
      control with that entity. For the purposes of this definition,
      "control" means (i) the power, direct or indirect, to cause the
      direction or management of such entity, whether by contract or
      otherwise, or (ii) ownership of fifty percent (50%) or more of the
      outstanding shares, or (iii) beneficial ownership of such entity.

      "You" (or "Your") shall mean an individual or Legal Entity
      exercising permissions granted by this License.

      "Source" form shall mean the preferred form for making modifications,
      including but not limited to software source code, documentation
      source, and configuration files.

      "Object" form shall mean any form resulting from mechanical
      transformation or translation of a Source form, including but
      not limited to compiled object code, generated documentation,
      and conversions to other media types.

      "Work" shall mean the work of authorship, whether in Source or
      Object form, made available under the License, as indicated by a
      copyright notice that is included in or attached to the work
      (an example is provided in the Appendix below).

      "Derivative Works" shall mean any work, whether in Source or Object
      form, that is based on (or derived from) the Work and for which the
      editorial revisions, annotations, elaborations, or other modifications
      represent, as a whole, an original work of authorship. For the purposes
      of this License, Derivative Works shall not include works that remain
      separable from, or merely link (or bind by name) to the interfaces of,
      the Work and Derivative Works thereof.

      "Contribution" shall mean any work of authorship, including
      the original version of the Work and any modifications or additions
      to that Work or Derivative Works thereof, that is intentionally
      submitted to Licensor for inclusion in the Work by the copyright owner
      or by an individual or Legal Entity authorized to submit on behalf of
      the copyright owner. For the purposes of this definition, "submitted"
      means any form of electronic, verbal, or written communication sent
      to the Licensor or its representatives, including but not limited to
      communication on electronic mailing lists, source code control systems,
      and issue tracking systems that are managed by, or on behalf of, the
      Licensor for the purpose of discussing and improving the Work, but
      excluding communication that is conspicuously marked or otherwise
      designated in writing by the copyright owner as "Not a Contribution."

      "Contributor" shall mean Licensor and any individual or Legal Entity
      on behalf of whom a Contribution has been received by Licensor and
      subsequently incorporated within the Work.

   2. Grant of Copyright License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      copyright license to reproduce, prepare Derivative Works of,
      publicly display, publicly perform, sublicense, and distribute the
      Work and such Derivative Works in Source or Object form.

   3. Grant of Patent License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      (except as stated in this section) patent license to make, have made,
      use, offer to sell, sell, import, and otherwise transfer the Work,
      where such license applies only to those patent claims licensable
      by such Contributor that are necessarily infringed by their
      Contribution(s) alone or by combination of their Contribution(s)
      with the Work to which such Contribution(s) was submitted. If You
      institute patent litigation against any entity (including a
      cross-claim or counterclaim in a lawsuit) alleging that the Work
      or a Contribution incorporated within the Work constitutes direct
      or contributory patent infringement, then any patent licenses
      granted to You under this License for that Work shall terminate
      as of the date such litigation is filed.

   4. Redistribution. You may reproduce and distribute copies of the
      Work or Derivative Works thereof in any medium, with or without
      modifications, and in Source or Object form, provided that You
      meet the following conditions:

      (a) You must give any other recipients of the Work or
          Derivative Works a copy of this License; and

      (b) You must cause any modified files to carry prominent notices
          stating that You changed the files; and

      (c) You must retain, in the Source form of any Derivative Works
          that You distribute, all copyright, patent, trademark, and
          attribution notices from the Source form of the Work,
          excluding those notices that do not pertain to any part of
          the Derivative Works; and

      (d) If the Work includes a "NOTICE" text file as part of its
          distribution, then any Derivative Works that You distribute must
          include a readable copy of the attribution notices contained
          within such NOTICE file, excluding those notices that do not
          pertain to any part of the Derivative Works, in at least one
          of the following places: within a NOTICE text file distributed
          as part of the Derivative Works; within the Source form or
          documentation, if provided along with the Derivative Works; or,
          within a display generated by the Derivative Works, if and
          wherever such third-party notices normally appear. The contents
          of the NOTICE file are for informational purposes only and
          do not modify the License. You may add Your own attribution
          notices within Derivative Works that You distribute, alongside
          or as an addendum to the NOTICE text from the Work, provided
          that such additional attribution notices cannot be construed
          as modifying the License.

      You may add Your own copyright statement to Your modifications and
      may provide additional or different license terms and conditions
      for use, reproduction, or distribution of Your modifications, or
      for any such Derivative Works as a whole, provided Your use,
      reproduction, and distribution of the Work otherwise complies with
      the conditions stated in this License.

   5. Submission of Contributions. Unless You explicitly state otherwise,
      any Contribution intentionally submitted for inclusion in the Work
      by You to the Licensor shall be under the terms and conditions of
      this License, without any additional terms or conditions.
      Notwithstanding the above, nothing herein shall supersede or modify
      the terms of any separate license agreement you may have executed
      with Licensor regarding such Contributions.

   6. Trademarks. This License does not grant permission to use the trade
      names, trademarks, service marks, or product names of the Licensor,
      except as required for reasonable and customary use in describing the
      origin of the Work and reproducing the content of the NOTICE file.

   7. Disclaimer of Warranty. Unless required by applicable law or
      agreed to in writing, Licensor provides the Work (and each
      Contributor provides its Contributions) on an "AS IS" BASIS,
      WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or
      implied, including, without limitation, any warranties or conditions
      of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A
      PARTICULAR PURPOSE. You are solely responsible for determining the
      appropriateness of using or redistributing the Work and assume any
      risks associated with Your exercise of permissions under this License.

   8. Limitation of Liability. In no event and under no legal theory,
      whether in tort (including negligence), contract, or otherwise,
      unless required by applicable law (such as deliberate and grossly
      negligent acts) or agreed to in writing, shall any Contributor be
      liable to You for damages, including any direct, indirect, special,
      incidental, or consequential damages of any character arising as a
      result of this License or out of the use or inability to use the
      Work (including but not limited to damages for loss of goodwill,
      work stoppage, computer failure or malfunction, or any and all
      other commercial damages or losses), even if such Contributor
      has been advised of the possibility of such damages.

   9. Accepting Warranty or Additional Liability. While redistributing
      the Work or Derivative Works thereof, You may choose to offer,
      and charge a fee for, acceptance of support, warranty, indemnity,
      or other liability obligations and/or rights consistent with this
      License. However, in accepting such obligations, You may act only
      on Your own behalf and on Your sole responsibility, not on behalf
      of any other Contributor, and only if You agree to indemnify,
      defend, and hold each Contributor harmless for any liability
      incurred by, or claims asserted against, such Contributor by reason
      of your accepting any such warranty or additional liability.

   END OF TERMS AND CONDITIONS
</script></body></html>