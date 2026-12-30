import io, sys
p = r'F:\agentShare\outputs\印控AI制度管理\index.html'
s = io.open(p, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit('COUNT %d != %d for: %r' % (n, count, old[:90]))
    s = s.replace(old, new)

rep("const key='seal-control-20261228v1'", "const key='seal-control-20261228v2'")

old = """let p=d.p[0],c=d.c[0],r=d.r[0]
p.hist=[{...snap(p),rows:d.c.filter(x=>x.pid===p.id).map(snap)}];p.v=2;c.hist=[snap(c)];c.v=2;c.body=c.body.replace('银行开户','银行开户、政务办理')
let r2=d.r[5];r2.hist=[snap(r2)];r2.v=2;r2.conds=['审批稿与用印稿正文或附件存在差异']"""

new = """let p1=d.p[0],pcs=d.c.filter(x=>x.pid===p1.id),pc=k=>pcs.find(x=>x.id===k);
let T={C1v1:'因异地签约、银行开户等确需外带印章的，申请人须提前 2 个工作日提交外带申请单。',C1v2:'因异地签约、银行开户、政务办理等确需外带印章的，申请人须提前 2 个工作日提交外带申请单。',C2v1:'须经印章管理员初审、单位负责人复核后方可外带。',C2v2:'须经印章管理员初审、单位负责人复核、集团印章管理部门批准后方可外带。',C3v1:'外带印章实行双人同行，监印人须现场监督。',C3v2:'外带印章实行双人同行，监印人须现场监督，不得由用印人兼任。',C4v1:'异地用印须逐份登记台账，同步上传文件影像备查。',C4v2:'异地用印须逐份登记台账，同步上传文件影像与现场照片备查。',C5v1:'外带印章须当日归还。',C5v2:'外带印章须当日归还，并在 1 个工作日内完成台账核销。',C5v3:'外带印章须当日归还，并在 1 个工作日内完成台账核销，逾期系统自动预警。'};
let pvRows=ov=>pcs.map(x=>Object.assign(snap(x),{body:ov[x.id]||x.body}));
let V1={C1:T.C1v1,C2:T.C2v1,C3:T.C3v1,C4:T.C4v1,C5:T.C5v1},V2={...V1,C1:T.C1v2},V3={...V2,C2:T.C2v2,C3:T.C3v2},V4={...V3,C4:T.C4v2,C5:T.C5v2};
let pSnap=(ver,intro,ov)=>{let s=snap(p1);s.v=ver;s.intro=intro;s.rows=pvRows(ov);return s};
p1.hist=[pSnap(4,'为规范印章外带与异地用印，防范用印风险，明确岗位审批与监印责任，制定本办法。',V4),pSnap(3,'为规范印章外带与异地用印，防范用印风险，制定本办法。',V3),pSnap(2,'',V2),pSnap(1,'',V1)];
p1.v=5;p1.intro='为规范印章外带与异地用印，防范用印风险，明确岗位审批责任，实行全程留痕与逾期预警，制定本办法。';
let c1=pc('C1');c1.hist=[{...snap(c1),body:T.C1v1}];c1.v=2;c1.body=T.C1v2;
pc('C2').body=T.C2v2;pc('C3').body=T.C3v2;pc('C4').body=T.C4v2;pc('C5').body=T.C5v3;
let r1=d.r[0];r1.hist=[{...snap(r1),v:2,conds:['申请类型为印章外带','距外带日期不足 2 个工作日'],desc:T.C1v1},{...snap(r1),v:1,conds:['申请类型为印章外带','距外带日期不足 3 个工作日'],desc:T.C1v1}];
r1.v=3;r1.pv=5;r1.cv=1;
[d.r[1],d.r[2],d.r[3]].forEach(x=>{x.pv=5});
let r2=d.r[5];
r2.hist=[{...snap(r2),v:3,conds:['审批稿与用印稿正文或附件存在差异'],desc:'实际用印文件须与审批通过的文件一致。'},{...snap(r2),v:2,conds:['审批稿与用印稿内容存在差异'],desc:'实际用印文件须与审批通过的文件一致。'},{...snap(r2),v:1,conds:['审批稿与用印稿内容存在差异'],desc:'实际用印文件须与审批通过的文件内容一致。'}];
r2.v=4;r2.conds=['审批稿与用印稿正文或附件存在差异（含页码、签章页）'];
let g1=d.g[0];g1.hist=[{...snap(g1),v:2},{...snap(g1),v:1}];g1.v=3;g1.refs=g1.refs.map(a=>a.id==='R6'?{...a,v:4}:a);
let g3=d.g[2];g3.hist=[{...snap(g3),v:1}];g3.v=2;g3.refs=g3.refs.map(a=>a.id==='R1'?{...a,v:3}:a);"""

rep(old, new)

rep("d.log=[['制度修订',p.name+' · V2.0，第一条调整适用事项'],['原子规则更新',r2.name+' · V2.0，增加附件比对']].map(([type,msg],i)=>({type,msg,time:date(i+1)+' 09:30',op:'林悦'}))",
    "d.log=[['制度修订',p1.name+' · V5.0，更新审批权限与逾期预警条款'],['原子规则更新',r2.name+' · V4.0，增加附件比对范围'],['场景规则组发布',g1.name+' · V3.0，引用原子规则最新版本']].map(([type,msg],i)=>({type,msg,time:date(i)+' 09:30',op:'林悦'}))")

io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('seed patched', len(s))
