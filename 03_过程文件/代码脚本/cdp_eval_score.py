import asyncio, json, os, subprocess, sys, time, urllib.request, tempfile, shutil
import websockets

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
PORT = 9334
URL = 'http://127.0.0.1:8765/index.html'
profile = tempfile.mkdtemp(prefix='cdp-eval-')
proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
                         f'--remote-debugging-port={PORT}', f'--user-data-dir={profile}', '--window-size=1300,900', 'about:blank'],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def get_ws():
    for _ in range(60):
        try:
            data = json.loads(urllib.request.urlopen(f'http://127.0.0.1:{PORT}/json', timeout=2).read())
            for t in data:
                if t.get('type') == 'page':
                    return t['webSocketDebuggerUrl']
        except Exception:
            pass
        time.sleep(0.5)
    raise RuntimeError('no devtools')

JS = r'''
(() => {
 const CONCEPTS=[
  [/外带|异地/,['外带','异地','监印','归还','核销','双人同行','一致性','审批稿']],
  [/归档/,['归档','骑缝','业务编号','留存']],
  [/涉密|保密/,['涉密','保密','下载','密级','转发权限','权限']],
  [/刻制|备案/,['刻制','备案','资质','定点']],
  [/劳动|员工|人事/,['劳动合同','实名','续签','员工']],
  [/日常用印|日常/,['空白','合同章','一致性','审批稿']],
  [/合同|签署/,['签署','授权','双审批','合同章','证书','审批稿','一致性','签约']],
  [/保管|分支机构/,['保管','交接','保管人','分支机构']],
  [/印章|用印/,['空白','授权','登记','台账','印章']]
 ];
 const keysFor=(g)=>{let text=[g.name,g.desc,g.biz,g.file,g.agent].join(' '),keys=new Set(),hit=[],spec=CONCEPTS.slice(0,-1).some(([re])=>re.test(text));for(let [re,ws] of CONCEPTS){if(re.test(text)&&!(spec&&re.source==='印章|用印')){hit.push(String(re));ws.forEach(w=>keys.add(w))}}return {keys:[...keys],hit}};
 const matchRules=(g)=>{let {keys,hit:trig}=keysFor(g),out=[],gt=[g.name,g.desc,g.biz,g.file,g.agent].join(' '),labor=/劳动|员工|人事/.test(gt);for(let r of db.r){if(!live(r)||pending(r)||g.refs.some(a=>a.id===r.id))continue;let c=source(r),p=parent(c);if(!labor&&/劳动/.test(p.name))continue;let raw=[r.name,r.desc,r.scene,c.title,c.body,p.name,r.conds.join(' ')].join(' '),hit=keys.filter(k=>raw.includes(k));if(hit.length)out.push({name:r.name,id:r.id,score:hit.length,hit,conds:r.conds});}return {trig,cands:out.sort((a,b)=>b.score-a.score).slice(0,3)}};
 return db.g.map(g=>Object.assign({g:g.name,biz:g.biz,have:g.refs.map(a=>get(a.id).name)},matchRules(g)));
})()
'''

async def main():
    ws_url = get_ws()
    async with websockets.connect(ws_url, max_size=30_000_000) as ws:
        mid = 0
        async def send(method, params=None):
            nonlocal mid
            mid += 1
            await ws.send(json.dumps({'id': mid, 'method': method, 'params': params or {}}))
            while True:
                msg = json.loads(await ws.recv())
                if msg.get('id') == mid:
                    return msg
        await send('Page.enable'); await send('Runtime.enable')
        await send('Page.navigate', {'url': URL})
        await asyncio.sleep(3)
        r = await send('Runtime.evaluate', {'expression': JS, 'returnByValue': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            print('EXC', json.dumps(res['exceptionDetails'], ensure_ascii=False)[:800])
        else:
            val = res.get('result', {}).get('value')
            for item in val:
                print('==', item['g'], '|', item['biz'], '| trig:', ','.join(item['trig']), '| have:', '、'.join(item['have']))
                for c in item['cands']:
                    print('   ', c['score'], c['id'], c['name'], '::', '/'.join(c['hit']))
asyncio.run(main())
proc.terminate()
try:
    proc.wait(timeout=5)
except Exception:
    proc.kill()
shutil.rmtree(profile, ignore_errors=True)
