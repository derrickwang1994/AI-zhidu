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
    if a < 0 or s.find(start_marker, a + 1) >= 0:
        raise SystemExit('start not found/unique: ' + start_marker[:80])
    b = s.find(end_marker, a)
    if b < 0:
        raise SystemExit('end not found: ' + end_marker[:80])
    s = s[:a] + new_text + s[b:]

new_ai = r"""function chatbot(){
let chips=['有哪些未落地条款','查高风险原子规则','印章外带相关制度','合同场景规则组','把 R3 风险等级改为中风险','把 R6 处理方式改为人工复核','停用 G8','把 C5 正文改为 外带印章须当日归还，逾期系统自动预警。'];
panel('制度AI助手',`<div class="row">${symbol('Sparkles',colors[1])}<h2>制度 · 条款 · 规则 · 规则组助手</h2></div>`+note('支持查询与修改制度、条款、原子规则、场景规则组：可直接提问（名称、编号、关键词、状态），也可下达修改指令（停用/启用、风险等级、处理方式、名称、正文/描述等），修改前会给出变更确认。')+`<div class="flex wrap">${chips.map((s,i)=>btn('q:'+i,s,'bare')).join('')}</div><div id="chatlog">${chat.join('')}</div>`,`<input id="question" class="grow" placeholder="输入问题或指令，例如：把 R3 风险等级改为中风险">${btn('askSend','发送','primary','Send')}`,false,current&&!!$('#question'))
body.scrollTop=body.scrollHeight;$('#question').focus()}
function aiFindTarget(q){let m=q.match(/[PCRG]\d+/i);if(m){let x=get(m[0].toUpperCase());if(x&&!x.deleted)return x}let pool=[...db.p,...db.c.filter(c=>!c.deleted),...db.r,...db.g];return pool.filter(x=>x.name&&q.includes(x.name)).sort((a,b)=>b.name.length-a.name.length)[0]||null}
function aiPlain(v,n=90){v=String(v??'');return v.length>n?v.slice(0,n)+'…':v}
function aiPendingCard(rec,state,extra){
let x=get(rec.id);if(!x)return '';
let op=`<div class="ai-op"><b>${txt(x.id+'　'+x.name)}</b><br><span class="old">${txt(rec.oldLabel)}</span> → <span class="new">${txt(rec.newLabel)}</span>${rec.note?`<span class="muted">${txt(rec.note)}</span>`:''}</div>`;
if(state==='pending')op+=`<div class="ai-actions">${btn('aiDo:'+rec.i,'确认执行','primary')}${btn('aiCancel:'+rec.i,'取消','')}</div>`;
else if(state==='done')op+=`<span class="muted">✓ 已执行</span>`;
else if(state==='fail')op+=`<span class="muted red">${txt(extra||'执行失败')}</span>`;
else op+=`<span class="muted">已取消</span>`;
return op}
function aiModify(q){
let x=aiFindTarget(q);if(!x)return false;
let id=x.id,pre=id[0],m,op=null,val='',field='',oldLabel='',newLabel='',note='',intro='',msg='';
if((m=q.match(/风险(?:等级)?\s*(?:改为|调整为|改成|修改为|设置成|设置为|设为)\s*([高中低])/))){op='risk';val=m[1];oldLabel='风险等级：'+x.risk+'风险';newLabel='风险等级：'+val+'风险';note='规则版本 '+fmt(x.v)+' → '+fmt(x.v+1)+'，引用旧版的场景规则组将标记为「待确认」。';intro='将调整该原子规则的风险等级：'}
else if((m=q.match(/(?:处理方式|处置方式|建议处理|建议处置|处置)\s*(?:改为|调整为|改成|修改为|设置成|设置为|设为)\s*(通过|修改|阻断|人工复核)/))){op='action';val=m[1];oldLabel='处理方式：'+x.action;newLabel='处理方式：'+val;note='规则版本 '+fmt(x.v)+' → '+fmt(x.v+1)+'，引用旧版的场景规则组将标记为「待确认」。';intro='将调整该原子规则的处理方式：'}
else if((m=q.match(/(?:适用场景|场景)\s*(?:改为|调整为|改成|修改为|设置成|设置为|设为)\s*(印章管理|流程管理|文件管理)/))){op='scene';val=m[1];oldLabel='适用场景：'+x.scene;newLabel='适用场景：'+val;note='规则版本 '+fmt(x.v)+' → '+fmt(x.v+1)+'，引用旧版的场景规则组将标记为「待确认」。';intro='将调整该原子规则的适用场景：'}
else if((m=q.match(/正文\s*(?:改为|修改为|更新为|调整为|改成)\s*([\s\S]+)$/))){if(pre!=='C')return aiNote(q,'只有制度条款支持修改正文，请指定条款编号（如 C1）。');op='body';val=m[1].trim();oldLabel='正文：'+aiPlain(x.body);newLabel='正文：'+aiPlain(val);note='条款版本 '+fmt(x.v)+' → '+fmt(x.v+1)+'，关联原子规则将标记为「条款待同步」。';intro='将更新该条款的正文：'}
else if((m=q.match(/描述\s*(?:改为|修改为|更新为|调整为|改成)\s*([\s\S]+)$/))){if(!['R','G'].includes(pre))return aiNote(q,'只有原子规则或场景规则组支持修改描述。');op='desc';val=m[1].trim();oldLabel='描述：'+aiPlain(x.desc);newLabel='描述：'+aiPlain(val);note=(pre==='R'?'规则':'规则组')+'版本 '+fmt(x.v)+' → '+fmt(x.v+1)+'，'+(pre==='R'?'引用旧版的场景规则组将标记为「待确认」。':'已发布引用保持不变。');intro='将更新该'+(pre==='R'?'原子规则':'场景规则组')+'的描述：'}
else if((m=q.match(/(标题|名称|名字)\s*(?:改为|改成|重命名为|修改为|设为|设置为)\s*([\s\S]+)$/))){field=m[1]==='标题'?'title':'name';val=m[2].trim();if(field==='title'&&pre!=='C')return aiNote(q,'只有制度条款支持修改标题。');op='rename';oldLabel=(field==='title'?'标题：':'名称：')+x[field];newLabel=(field==='title'?'标题：':'名称：')+val;if(field==='title')note='条款版本 '+fmt(x.v)+' → '+fmt(x.v+1)+'，关联原子规则将标记为「条款待同步」。';else if(pre==='P')note='仅更新制度名称，不改变版本与条款内容。';else if(pre==='C')note='条款版本 '+fmt(x.v)+' → '+fmt(x.v+1)+'，关联原子规则将标记为「条款待同步」。';else if(pre==='R')note='规则版本 '+fmt(x.v)+' → '+fmt(x.v+1)+'，引用旧版的场景规则组将标记为「待确认」。';else note='规则组版本 '+fmt(x.v)+' → '+fmt(x.v+1)+'，已发布引用保持不变。';intro='将修改该'+(pre==='P'?'制度':pre==='C'?'条款':pre==='R'?'原子规则':'场景规则组')+(field==='title'?'标题':'名称')+'：'}
else if((m=q.match(/(停用|启用)/))&&!/(哪些|列出|查询|多少|列表|查看|统计|有没有)/.test(q)){op='toggle';oldLabel='当前状态：'+(x.on?'启用':'停用');newLabel='执行后：'+(x.on?'停用':'启用');note=x.on?(pre==='P'?'停用后该制度下的条款、规则与引用规则组将暂停执行。':pre==='C'?'停用后关联原子规则将不可用。':pre==='R'?'停用后引用该规则的场景规则组将暂停执行。':'停用后该规则组不再执行。'):'恢复后来源与引用均有效的对象可继续执行。';intro='将'+(x.on?'停用':'启用')+'该对象：'}
else return false;
if(['risk','action','scene'].includes(op)&&pre!=='R')return aiNote(q,'风险等级、处理方式与适用场景仅适用于原子规则，请指定规则编号（如 R3）。');
if(!val&&val!=='')return false;
if(op==='risk'&&x.risk===val)return aiNote(q,'「'+x.name+'」的风险等级已是 '+val+'风险，无需修改。');
if(op==='action'&&x.action===val)return aiNote(q,'「'+x.name+'」的处理方式已是「'+val+'」，无需修改。');
if(op==='scene'&&x.scene===val)return aiNote(q,'「'+x.name+'」的适用场景已是「'+val+'」，无需修改。');
if(op==='rename'&&!val)return aiNote(q,'请提供修改后的名称。');
if(op==='rename'&&(field==='title'||pre!=='P')){if(x[field]===val)return aiNote(q,'名称未发生变化，无需修改。');}
if(op==='rename'&&field==='name'){let list=pre==='P'?db.p:pre==='C'?db.c.filter(c=>!c.deleted):pre==='R'?db.r:db.g;if(list.some(o=>o.id!==id&&o.name===val))return aiNote(q,'已存在同名对象「'+val+'」，请换一个名称。');}
if((op==='body'||op==='desc')&&!val)return aiNote(q,'请提供修改后的内容。');
let rec={i:aiOps.length,op,id,val,field,oldLabel,newLabel,note,ci:0};aiOps.push(rec);
chat.push(`<div class="chat">${txt(q)}</div>`);
rec.ci=chat.length;
chat.push(`<div class="ai-msg">${txt(intro)}${aiPendingCard(rec,'pending')}</div>`);
chatbot();return true}
function aiNote(q,msg){chat.push(`<div class="chat">${txt(q)}</div>`);chat.push(`<div class="ai-msg">${txt(msg)}</div>`);chatbot();return true}
function aiRun(i){
let rec=aiOps[i];if(!rec||rec.done)return;let x=get(rec.id);if(!x||x.deleted)return;
let ok=true,msg='';
if(rec.op==='toggle'){
if(!x.on&&((x.pid&&!parent(x).on)||(x.conds&&!valid(source(x)))||(x.refs&&bad(x)))){ok=false;msg='无法启用：来源或引用无效，请先恢复关联对象。'}
else{x.on=!x.on;save(x.on?'启用':'停用',x.name+' · 制度AI助手');msg='已'+(x.on?'启用':'停用')+'「'+x.name+'」。'}
}
else if(['risk','action','scene'].includes(rec.op)){
let key=rec.op;revise(x,{[key]:rec.val});save('原子规则更新',x.name+' '+fmt(x.v)+' · '+(key==='risk'?'风险等级':key==='action'?'处理方式':'适用场景')+'调整为'+rec.val);msg='已将「'+x.name+'」的'+(key==='risk'?'风险等级':key==='action'?'处理方式':'适用场景')+'调整为「'+rec.val+'」，规则版本升级为 '+fmt(x.v)+'。'}
else if(rec.op==='rename'){
if(rec.field==='name'&&x.id[0]==='P'){x.name=rec.val;save('制度更新',x.name+' · 名称修改为'+rec.val);msg='已将制度名称修改为「'+rec.val+'」。'}
else{revise(x,{[rec.field]:rec.val});save((x.id[0]==='C'?'条款更新':x.id[0]==='R'?'原子规则更新':x.id[0]==='G'?'场景规则组更新':'制度更新'),x.name+' '+fmt(x.v)+' · '+(rec.field==='title'?'标题':'名称')+'修改为 '+rec.val);msg='已将「'+x.name+'」的'+(rec.field==='title'?'标题':'名称')+'修改为「'+rec.val+'」，'+(x.id[0]==='G'?'规则组':'')+'版本升级为 '+fmt(x.v)+'。'}
}
else if(rec.op==='body'){revise(x,{body:rec.val});save('条款更新',x.no+' '+x.title+' '+fmt(x.v)+' · 正文更新');msg='已更新 '+x.no+'「'+x.title+'」的正文，条款版本升级为 '+fmt(x.v)+'，关联原子规则将标记为「条款待同步」。'}
else if(rec.op==='desc'){revise(x,{desc:rec.val});save((x.id[0]==='R'?'原子规则':'场景规则组')+'更新',x.name+' '+fmt(x.v)+' · 描述更新');msg='已更新「'+x.name+'」的描述，版本升级为 '+fmt(x.v)+'。'}
rec.done=true;
chat[rec.ci]=`<div class="ai-msg">${aiPendingCard(rec,ok?'done':'fail',msg)}</div>`;
if(ok)chat.push(`<div class="ai-msg">${txt(msg)}</div>`);
chatbot()}
function aiCancel(i){
let rec=aiOps[i];if(!rec||rec.done)return;rec.done=true;
chat[rec.ci]=`<div class="ai-msg">${aiPendingCard(rec,'cancel')}</div>`;
chatbot()}
"""
slice_replace("function chatbot(){", "let lastIds=[]", new_ai)

rep("function answer(q){\nif(!q)return toast('请输入问题')",
    "function answer(q){\nif(!q)return toast('请输入问题')\nif(aiModify(q))return")
rep("db=seed();org=0;moduleId=4;role='policyAdmin';sealOpen=false;try{localStorage.removeItem(key)}catch{}chat=[];lastIds=[]",
    "db=seed();org=0;moduleId=4;role='policyAdmin';sealOpen=false;try{localStorage.removeItem(key)}catch{}chat=[];lastIds=[];aiOps=[]")

io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('ai patch ok', len(s))
