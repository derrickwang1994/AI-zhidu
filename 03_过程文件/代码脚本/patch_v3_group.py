import io
p = r'F:\agentShare\outputs\印控AI制度管理\index.html'
s = io.open(p, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit('COUNT %d != %d for: %r' % (n, count, old[:140]))
    s = s.replace(old, new)

def slice_replace(start_marker, end_marker, new_text):
    global s
    a = s.find(start_marker)
    if a < 0:
        raise SystemExit('start not found: ' + start_marker[:80])
    if s.find(start_marker, a + 1) >= 0:
        raise SystemExit('start not unique: ' + start_marker[:80])
    b = s.find(end_marker, a)
    if b < 0:
        raise SystemExit('end not found: ' + end_marker[:80])
    s = s[:a] + new_text + s[b:]

# state add groupBase
rep(",pickerMode=''", ",pickerMode='',groupBase=''")

# close() closes picker & menu
rep("function close(){stack=[];current=null;mask.hidden=true;document.body.style.overflow='';body.innerHTML=''}",
    "function close(){stack=[];current=null;mask.hidden=true;document.body.style.overflow='';body.innerHTML='';pickerClose();closeMenu()}")

# ---- groupForm replacement ----
new_group_form = """function groupForm(id='',rid='',ai=false,mode=''){
editing=id;groupBase=rid||'';let g=id?get(id):{};formRefs=clone(g.refs||[]);
if(!db.r.length)return toast('请先创建可执行的原子规则');
panel(id?'编辑场景规则组':ai?'AI 生成场景规则组':'新建场景规则组',field('规则组名称','name',g.name)+field('描述','desc',g.desc,'area')+`<div class="flex gr-tools">${btn('fillRefs','AI 获取规则','soft','Sparkles')}</div>`+`<div class="pair">${field('适用组织','org',g.org||(org?company():'全集团'))}${field('适用印章','seal',g.seal||'全部印章')}${field('适用业务（流程）','biz',g.biz)}${field('适用文件类型','filetype',g.file||'全部文件')}${field('关联智能体','agent',g.agent)}${field('例外审批策略','ex',g.ex,policies)}</div><div id="strategybox">${field('触发条件与审批要求','strategy',g.strategy)}</div><h3 class="between"><span>关联原子规则</span>${btn('pickFormRefs','手动添加关联规则','soft','Plus')}</h3>`+note('至少选择一条必须执行的规则。旧版默认保留，切换版本后发布生效。')+`<div id="refList"></div>`,btn('saveG',id?'确认引用并发布':'发布规则组','primary'),true);
renderFormRefs();strategyUI();if(ai)fillG()}
function groupNewChoice(){
panel('新建场景规则组',note('请选择场景规则组的创建方式：按规则生成会由 AI 根据原子规则及来源条款自动生成可调整方案；手动维护由你逐项填写规则组信息与关联规则。')+`<div class="type-choice"><button type="button" class="type-card" data-a="newMode:rule">${symbol('Sparkles',colors[0])}<div><b>按原子规则生成</b><small>选择一条已生效的原子规则，AI 自动生成规则组名称、描述、适用范围与关联规则，生成后可继续调整</small></div>${ico('ChevronRight')}</button><button type="button" class="type-card" data-a="newMode:manual">${symbol('Pencil',colors[1])}<div><b>手动维护</b><small>自行填写规则组名称、描述、适用组织、业务流程等，并通过「AI 获取规则」或「手动添加关联规则」关联原子规则</small></div>${ico('ChevronRight')}</button></div>`)}
function groupByRulePanel(){
let rs=db.r.filter(r=>live(r)&&!pending(r));
panel('按原子规则生成',note('选择一条已生效的原子规则，AI 将依据规则及其来源条款自动生成场景规则组方案，生成后可继续调整字段与关联规则。')+(rs.length?rs.map(r=>`<button type="button" class="type-card" data-a="baseRule:${r.id}">${symbol('Sparkles',colors[1])}<div class="grow"><b>${txt(r.name)}</b><small>${txt(refName(r))} · ${txt(r.scene)}</small></div>${risk(r.risk)} ${action(r.action)}${ico('ChevronRight')}</button>`).join(''):note('暂无可用的原子规则，请先创建原子规则或选择手动维护。')),'')}
function renderFormRefs(){
let el=$('#refList');if(!el)return;
if(!formRefs.length){el.innerHTML=note('尚未关联原子规则。可点击上方「AI 获取规则」自动匹配并确认，或点击「手动添加关联规则」从规则库勾选。');return}
el.innerHTML=formRefs.map(a=>{let r=get(a.id);if(!r)return '';let staleV=a.v!==r.v;return `<div class="option wrap" data-ref="${r.id}"><div class="grow" style="min-width:200px"><b>${txt(r.name)}</b> ${risk(r.risk)} ${!live(r)?tag('失效','red'):pending(r)?tag('条款待同步','orange'):''}<div class="sub">${txt(refName(byVer(r,a.v)||r))}</div></div>${staleV?`<select aria-label="${html(r.name)}" id="rv_${r.id}">${opt([[a.v,fmt(a.v)+' 引用中'],[r.v,fmt(r.v)+' 最新']],a.v)}</select>`:fmt(a.v)}<select aria-label="${html(r.name)}" id="rm_${r.id}">${opt([['必须','必须'],['可选','可选']],a.m?'必须':'可选')}</select><button type="button" class="cond-del" data-a="rmFormRef:${r.id}" title="移除关联" aria-label="移除关联">${ico('X',15)}</button>${staleV?`<details style="width:100%"><summary>比较规则版本</summary>${versionBody(byVer(r,a.v))}<hr>${versionBody(r)}</details>`:''}</div>`}).join('')}
function removeFormRef(id){formRefs=formRefs.filter(a=>a.id!==id);renderFormRefs()}
function openRulePicker(cfg){
pickerMode=cfg.ai?'ai':'manual';let old=$('#pickerMask');if(old)old.remove();
let rows=cfg.cands.map(({r,hit})=>`<div class="picker-row" data-k="${html((r.name+' '+r.conds.join(' ')+' '+r.scene).toLowerCase())}"><label><input type="checkbox" class="opt-check pk-check" id="pk_${r.id}"${cfg.ai?' checked':''}><span class="pk-txt"><b>${txt(r.name)}</b> ${risk(r.risk)} ${action(r.action)}${pending(r)?' '+tag('条款待同步','orange'):''}<span class="pk-sub">${txt(r.conds.join(' / '))}</span>${hit?`<span class="pk-sub">匹配依据：${txt(hit)}</span>`:''}</span></label><select aria-label="${html(r.name)}" id="pkm_${r.id}">${opt([['必须','必须'],['可选','可选']],'必须')}</select></div>`).join('');
let el=document.createElement('div');el.id='pickerMask';el.className='picker-mask';
el.innerHTML=`<div class="picker-dialog" role="dialog" aria-modal="true"><div class="picker-head"><h2>${txt(cfg.title)}</h2><button type="button" class="ico" data-a="pickerCancel" aria-label="关闭">${ico('X',17)}</button></div><div class="picker-sub">${cfg.sub}</div><div class="picker-search"><input id="pickSearch" type="search" placeholder="搜索规则名称、触发条件或适用场景"></div><div class="picker-list" id="pickList">${rows}</div><div class="picker-foot"><span class="muted">已选 <b id="pickCount">${cfg.ai?cfg.cands.length:0}</b> 条</span><button type="button" data-a="pickerCancel">取消</button><button type="button" class="primary" data-a="pickerOk">确认添加</button></div></div>`;
document.body.append(el);
el.addEventListener('click',e=>{if(e.target===el)pickerClose()});
el.addEventListener('change',e=>{if(e.target.classList.contains('pk-check')){let n=$$('#pickerMask .pk-check:checked').length;let c=$('#pickCount');if(c)c.textContent=n}});
}
function pickerClose(){let el=$('#pickerMask');if(el)el.remove();pickerMode=''}
function confirmPick(){
let picks=[];$$('#pickerMask .pk-check:checked').forEach(el=>{let id=el.id.slice(3),r=get(id);if(r&&live(r)&&!formRefs.some(a=>a.id===id))picks.push({id,m:val('pkm_'+id)!=='可选',v:r.v})});
if(!picks.length)return toast('请勾选要添加的原子规则');
formRefs=[...formRefs,...picks];pickerClose();renderFormRefs();toast(`已添加 ${picks.length} 条关联规则，请确认后发布`)}
function pickFormRules(){
let cands=db.r.filter(r=>live(r)&&!formRefs.some(a=>a.id===r.id)).map(r=>({r,hit:''}));
if(!cands.length)return toast('原子规则库中没有可继续添加的规则');
openRulePicker({title:'手动添加关联规则',sub:'从原子规则库中勾选要关联的规则，可为每条规则设置「必须」或「可选」，确认后添加到关联规则列表。',cands,ai:false})}
"""
slice_replace("function groupForm(id='',rid='',ai=false){", "function strategyUI(){", new_group_form)

# ---- fillG ----
new_fillG = """function fillG(){let r=get(groupBase||val('base'));if(!r)return;let p=parent(source(r)),file=r.scene===scenes[2]
for(let [k,v] of Object.entries({name:r.name+'场景组',desc:`依据《${p.name}》执行${r.name}，命中时建议${r.action}。`,org:p.org,seal:r.name.includes('合同')?'合同专用章':'全部印章',biz:r.scene+'审批',filetype:file?'待审文件':'全部文件',agent:r.scene+'智能体',ex:policies[0]}))$('#'+k).value=v
formRefs=[{id:r.id,v:r.v,m:true}];renderFormRefs();strategyUI();toast('AI 已生成场景规则组方案，请核对后发布')}
"""
slice_replace("function fillG(){", "function saveG(){", new_fillG)

# ---- saveG refs line ----
rep("o.refs=db.r.filter(r=>['必须','可选'].includes(val('ref'+r.id))).map(r=>({id:r.id,m:val('ref'+r.id)==='必须',v:Number(val('v'+r.id))||r.v}))",
    "o.refs=formRefs.map(a=>{let r=get(a.id);if(!r)return null;let mv=$('#rm_'+a.id)?$('#rm_'+a.id).value:(a.m?'必须':'可选'),vv=$('#rv_'+a.id)?Number($('#rv_'+a.id).value)||a.v:a.v;return {id:a.id,m:mv==='必须',v:vv}}).filter(Boolean)")

# ---- fillGroupRefs ----
new_fillRefs = """function fillGroupRefs(){
let g={name:val('name'),desc:val('desc'),biz:val('biz'),file:val('filetype'),agent:val('agent'),seal:val('seal'),refs:formRefs};
if(!g.desc&&!g.name)return toast('请先填写规则组名称与描述');
let c=matchRules(g);
if(!c.length)return toast('未匹配到可添加的原子规则，请使用「手动添加关联规则」');
openRulePicker({title:'AI 获取规则',sub:`AI 根据规则组描述、适用业务、文件类型与关联智能体匹配到 ${c.length} 条建议规则，确认后将添加到关联规则列表。`,cands:c.map(({r,hit})=>({r,hit:hit.join('、')})),ai:true})}
"""
slice_replace("function fillGroupRefs(){", "function saveOrigin(id){", new_fillRefs)

io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('group patch ok', len(s))
