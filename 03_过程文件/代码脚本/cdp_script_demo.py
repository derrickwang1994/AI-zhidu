import asyncio, json, os, subprocess, time, urllib.request, tempfile, shutil
import base64, websockets
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
URL = 'http://127.0.0.1:8765/index.html?t=' + str(int(time.time()))
PORT = 9346
SHOTS = r'F:\agentShare\data\demo-backups\shots'
profile = tempfile.mkdtemp(prefix='cdp-demo-')
proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', f'--remote-debugging-port={PORT}', f'--user-data-dir={profile}', '--window-size=1600,1000', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def get_ws():
    for _ in range(60):
        try:
            data = json.loads(urllib.request.urlopen(f'http://127.0.0.1:{PORT}/json', timeout=2).read())
            for t in data:
                if t.get('type') == 'page': return t['webSocketDebuggerUrl']
        except Exception: pass
        time.sleep(0.5)
    raise RuntimeError('no devtools')

async def main():
    async with websockets.connect(get_ws(), max_size=40_000_000) as ws:
        mid = 0; events = []
        async def send(method, params=None):
            nonlocal mid; mid += 1; myid = mid
            await ws.send(json.dumps({'id': myid, 'method': method, 'params': params or {}}))
            while True:
                msg = json.loads(await ws.recv())
                if msg.get('id') == myid: return msg
                events.append(msg)
        async def ev(expr):
            r = await send('Runtime.evaluate', {'expression': expr, 'returnByValue': True, 'awaitPromise': True})
            res = r.get('result', {})
            if 'exceptionDetails' in res:
                ed = res['exceptionDetails']
                return ('EXC', ed.get('text'), str((ed.get('exception') or {}).get('description'))[:400])
            return res.get('result', {}).get('value')
        async def shot(name):
            await asyncio.sleep(0.45)
            r = await send('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False})
            data = base64.b64decode(r['result']['data'])
            open(os.path.join(SHOTS, name), 'wb').write(data)
            print('shot', name, len(data))
        async def click(sel):
            v = await ev("(function(){let el=document.querySelector(%s);if(!el)return 'NOTFOUND';el.click();return 'ok'})()" % json.dumps(sel))
            if v != 'ok': print('CLICK FAIL', sel, v)
            await asyncio.sleep(0.35)
            return v
        async def clickText(txt, scope='#mask'):
            js = """(function(){let b=[...document.querySelectorAll(%s+' button, '+%s+' [data-a]')].find(e=>(e.innerText||'').trim().includes(%s));if(!b)return 'NOTFOUND';b.click();return b.dataset.a||b.innerText.trim()})()""" % (json.dumps(scope), json.dumps(scope), json.dumps(txt, ensure_ascii=False))
            v = await ev(js)
            if v == 'NOTFOUND': print('CLICKTEXT FAIL', txt, scope)
            await asyncio.sleep(0.35)
            return v
        async def ptitle():
            return await ev("document.querySelector('#mask .head h2')?document.querySelector('#mask .head h2').textContent:''")
        async def pbody(n=900):
            t = await ev("document.querySelector('#mask .body')?document.querySelector('#mask .body').innerText.replace(/\\s+/g,' '):''")
            return (t or '')[:n]
        async def pfoot():
            return await ev("document.querySelector('#mask .foot')?document.querySelector('#mask .foot').innerText.replace(/\\s+/g,' '):''")
        async def toast():
            return await ev("document.querySelector('#toast').textContent")
        async def closepanel():
            v = await ev("document.querySelector('#mask:not([hidden]) #mask [data-a=\"close\"]')?1:0")
            await ev("(function(){let b=document.querySelector('#mask [data-a=\"close\"]');if(b&&!document.querySelector('#mask').hidden)b.click()})()")
            await asyncio.sleep(0.3)
        async def closeAll():
            for _ in range(6):
                r = await ev("(function(){let m=document.querySelector('#mask');if(!m||m.hidden)return 0;let b=m.querySelector('[data-a=\"close\"]');if(b){b.click();return 1}return 0})()")
                if r != 1: break
                await asyncio.sleep(0.25)
        def errs():
            out = []
            for e in events:
                if e['method'] == 'Runtime.exceptionThrown':
                    d = e['params']['exceptionDetails']; out.append('EXC: ' + str(d.get('text')) + ' ' + str((d.get('exception') or {}).get('description'))[:200])
                if e['method'] == 'Log.entryAdded' and e['params']['entry'].get('level') == 'error' and 'favicon' not in str(e['params']['entry']):
                    out.append('LOG: ' + str(e['params']['entry'].get('text'))[:200])
            return out
        async def metrics():
            t = await ev("document.querySelector('#main').innerText.replace(/\\s+/g,' ')")
            import re
            keys = ['规则校验', '待治理事项', '制度冲突', '制度空白', '未匹配', '待办事项', '未落地条款', '未应用原子规则', '待确认版本变更', '待处理反馈', '生效制度']
            i = t.find('规则校验'); j = t.find('待办事项'); k = t.find('待治理事项')
            return t[i:i+60] + ' || ' + t[k:k+55] + ' || ' + t[j:j+90]

        await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable')
        await send('Page.navigate', {'url': URL})
        await asyncio.sleep(3.5)
        print('TITLE', await ev('document.title'), '| ERR', errs())
        print('NAV', await ev("[...document.querySelectorAll('#nav button')].map(b=>b.textContent.trim().replace(/\\s+/g,' ')).join('|')"))
        await shot('demo-01-overview.png')
        print('S1 metrics:', await metrics())

        # ---- S2 制度库 + 新建制度（同步预览不确认） ----
        await click('[data-a="go:1"]')
        print('\n== S2 制度库', await ev("document.querySelector('#main .heading h1').textContent"), '| tree:', (await ev("[...document.querySelectorAll('#tree .tree-item')].map(e=>e.innerText.trim().replace(/\\s+/g,' ')).join(' | ')"))[:160])
        await click('#tree .tree-item'); print('tree filter 专项制度 total:', await ev("document.querySelector('#total').textContent")); await click('[data-a="treeRoot"]')
        await clickText('新建制度', '#main')
        await asyncio.sleep(0.6)
        # shadow root: switch to sys
        r = await ev("""(function(){
          let r=document.querySelector('#publisher').shadowRoot;
          let m=[...r.querySelectorAll('.np-method')].map(b=>b.innerText.trim().replace(/\\s+/g,' '));
          r.querySelector('[data-method="sys"]').click();
          return JSON.stringify({methods:m, sysText:r.querySelector('#npStageSys').innerText.replace(/\\s+/g,' ').slice(0,160)});
        })()""")
        print('dialog methods:', r)
        await shot('demo-02-newpolicy-sys.png')
        await ev("document.querySelector('#publisher').shadowRoot.querySelector('#npSysGenerate').click()")
        await asyncio.sleep(4.6)
        r = await ev("""(function(){
          let r=document.querySelector('#publisher').shadowRoot;
          return JSON.stringify({count:r.querySelector('#npSysDraftCount').textContent, draft:r.querySelector('#npSysDraftList').innerText.replace(/\\s+/g,' ').slice(0,320), progress:r.querySelector('#npSysProgress').className});
        })()""")
        print('after sync:', r)
        await shot('demo-03-newpolicy-synced.png')
        await ev("(function(){let r=document.querySelector('#publisher').shadowRoot;let b=[...r.querySelectorAll('button')].find(x=>x.innerText.trim()==='×');if(b)b.click()})()")
        await asyncio.sleep(0.6)
        print('dialog closed:', await ev("!document.querySelector('#publisher') || getComputedStyle(document.querySelector('#publisher')).display==='none'"), '| p count still', await ev('db.p.length'))
        await click('[data-a="go:1"]')

        # ---- S3 详情三页签 ----
        print('\n== S3 detail')
        await click('#result tbody tr [data-a^="open:"]')
        await asyncio.sleep(0.4)
        print('panel:', await ptitle())
        print('head-info:', (await pbody(420)))
        for i in range(3):
            await ev("document.querySelector('#mask [data-a=\"ptab:%d\"]').click()" % i); await asyncio.sleep(0.35)
            print(' ptab', i, (await pbody(520)))
            await shot('demo-04-ptab-%d.png' % i)
        await ev("document.querySelector('#mask [data-a=\"stat:P1\"]').click()"); await asyncio.sleep(0.5)
        print(' stat panel:', await ptitle(), '|', (await pbody(360)))
        await shot('demo-05-stat.png')
        await click('#mask .head [data-a="back"]')
        await asyncio.sleep(0.4)
        print(' after back:', await ptitle())

        # ---- S4 编辑原文 -> 待同步 -> 确认并同步 ----
        print('\n== S4 edit origin')
        await ev("document.querySelector('#mask [data-a=\"ptab:0\"]').click()"); await asyncio.sleep(0.35)
        await ev("document.querySelector('#mask [data-a=\"editOrigin:P1\"]').click()"); await asyncio.sleep(0.4)
        await shot('demo-06-edit-origin.png')
        r = await ev("""(function(){let ta=document.querySelector('#originText');let before=ta.value.includes('提前 2 个工作日');ta.value=ta.value.replace('提前 2 个工作日','提前 3 个工作日');return JSON.stringify({before, len:ta.value.length, changed:ta.value.includes('提前 3 个工作日')})})()""")
        print('textarea edit:', r)
        await ev("document.querySelector('#mask [data-a=\"saveOrigin:P1\"]').click()"); await asyncio.sleep(0.8)
        print('toast:', await toast())
        print('P1:', await ev("JSON.stringify({v:get('P1').v,c1v:get('C1').v,c1:get('C1').body})"))
        print('R1:', await ev("JSON.stringify({v:get('R1').v,cv:get('R1').cv,pending:pending(get('R1'))})"))
        print('body warn:', (await pbody(520)))
        await shot('demo-07-origin-saved.png')
        # click warning rule link
        print('click warn:', await click('#mask .body [data-a="edit:R1"]'))
        await asyncio.sleep(0.5)
        print('rule edit panel:', await ptitle(), '| foot:', await pfoot())
        await shot('demo-08-rule-pending.png')
        r = await ev("JSON.stringify({desc:(document.querySelector('#desc')||{}).value, conds:[...document.querySelectorAll('#condRows .cond-input')].map(i=>i.value), cid:(document.querySelector('#cid')||{}).value, sel:(function(){let s=document.querySelector('#cid');return s?s.options[s.selectedIndex].text:''})()})")
        print('rule edit fields:', r)
        await shot('demo-09-rule-edit.png')
        await ev("""(function(){let ins=document.querySelectorAll('#condRows .cond-input'); ins[1].value='距外带日期不足 3 个工作日'})()""")
        await ev("document.querySelector('#mask .foot [data-a=\"saveR\"]').click()"); await asyncio.sleep(0.8)
        print('after rule save toast:', await toast(), '| title:', await ptitle())
        print('R1 after:', await ev("JSON.stringify({v:get('R1').v,cv:get('R1').cv,conds:get('R1').conds,pending:pending(get('R1'))})"))
        await closeAll()

        # ---- S5 条款库 + C5 生成规则 ----
        print('\n== S5 条款库')
        await click('[data-a="go:2"]')
        print('title', await ev("document.querySelector('#main .heading h1').textContent"), '| total', await ev("document.querySelector('#total').textContent"))
        print('tree:', (await ev("[...document.querySelectorAll('#tree .tree-item')].map(e=>e.innerText.trim().replace(/\\s+/g,' ')).join(' | ')"))[:150])
        print('row5:', (await ev("document.querySelectorAll('#result tbody tr')[4].innerText.replace(/\\s+/g,' ')"))[:220])
        await shot('demo-10-clause-list.png')
        await click('#result [data-a="gen:C5"]')
        await asyncio.sleep(0.5)
        print('panel:', await ptitle(), '| cid=', await ev("document.querySelector('#cid')?.value"))
        await clickText('按条款生成建议')
        await asyncio.sleep(0.5)
        print('suggest:', await ev("JSON.stringify({name:document.querySelector('#name').value,scene:document.querySelector('#scene').value,risk:document.querySelector('#risk').value,action:document.querySelector('#action').value,conds:[...document.querySelectorAll('#condRows .cond-input')].map(i=>i.value),foot:document.querySelector('#mask .foot').innerText})"))
        await shot('demo-11-clause-ai-suggest.png')
        await click('#mask .foot [data-a^="saveR"]')
        await asyncio.sleep(0.8)
        print('after create toast:', await toast(), '| panel:', await ptitle())
        print('new rule:', await ev("JSON.stringify(db.r.filter(r=>r.cid==='C5').map(r=>({id:r.id,name:r.name,v:r.v,risk:r.risk,action:r.action,scene:r.scene,conds:r.conds})))"))
        await shot('demo-12-rule-created.png')
        await closeAll()
        await click('[data-a="go:2"]')
        print('clause row5 after:', (await ev("document.querySelectorAll('#result tbody tr')[4].innerText.replace(/\\s+/g,' ')"))[:200])

        # ---- S6 原子规则 ----
        print('\n== S6 原子规则')
        await click('[data-a="go:3"]')
        print('total', await ev("document.querySelector('#total').textContent"), '| tree', (await ev("[...document.querySelectorAll('#tree .tree-item')].map(e=>e.innerText.trim().replace(/\\s+/g,' ')).join(' | ')")))
        print('row1:', (await ev("document.querySelector('#result tbody tr').innerText.replace(/\\s+/g,' ')"))[:200])
        await shot('demo-13-rule-list.png')
        print('click R6 groups:', await click('#result [data-a="ruleGroups:R6"]'))
        await asyncio.sleep(0.5)
        print('panel:', await ptitle(), '|', (await pbody(420)))
        await shot('demo-14-rule-groups.png')
        await closeAll()

        # ---- S7 场景规则组 按规则生成 R6 ----
        print('\n== S7 group by rule')
        await click('[data-a="go:4"]')
        print('title', await ev("document.querySelector('#main .heading h1').textContent"), '| total', await ev("document.querySelector('#total').textContent"), '| tree', (await ev("[...document.querySelectorAll('#tree .tree-item')].map(e=>e.innerText.trim().replace(/\\s+/g,' ')).join(' | ')")))
        await shot('demo-15-group-list.png')
        await click('[data-a="new:4"]')
        await asyncio.sleep(0.4)
        print('choice:', await ptitle(), '|', (await pbody(260)))
        await click('.body [data-a="newMode:rule"]'); await asyncio.sleep(0.4)
        print('rule pick:', await ptitle(), '| cards', await ev("document.querySelectorAll('.body .type-card').length"))
        await click('.body [data-a="baseRule:R6"]'); await asyncio.sleep(0.6)
        print('ai form:', await ptitle(), '| foot', await pfoot())
        print('fields:', await ev("JSON.stringify({name:document.querySelector('#name')?.value,desc:document.querySelector('#desc')?.value,org:document.querySelector('#org')?.value,seal:document.querySelector('#seal')?.value,biz:document.querySelector('#biz')?.value,filetype:document.querySelector('#filetype')?.value,agent:document.querySelector('#agent')?.value,ex:document.querySelector('#ex')?.value,refs:[...document.querySelectorAll('#refList [data-ref]')].map(e=>e.innerText.replace(/\\s+/g,' ').slice(0,80))})"))
        await shot('demo-16-group-ai-generated.png')
        await click('.foot [data-a="saveG"]'); await asyncio.sleep(0.8)
        print('after publish toast:', await toast(), '| panel:', await ptitle(), '|', (await pbody(260)))
        print('g count:', await ev('db.g.length'), '| first:', await ev("JSON.stringify((()=>{let g=db.g.find(x=>x.name.includes('审批文件一致性比对场景组'));return g?{id:g.id,name:g.name,v:g.v,refs:g.refs}:null})())"))
        await shot('demo-17-group-published.png')
        await closeAll()
        await click('[data-a="go:4"]')
        print('group total after publish:', await ev("document.querySelector('#total').textContent"))

        # ---- S8 场景规则组 手动维护 ----
        print('\n== S8 group manual')
        await click('[data-a="new:4"]'); await asyncio.sleep(0.3)
        await click('.body [data-a="newMode:manual"]'); await asyncio.sleep(0.4)
        print('form:', await ptitle(), '| refs note:', await ev("!!document.querySelector('#refList .note')"))
        await ev("""(function(){
          let set=(id,v)=>{let el=document.getElementById(id);if(el){el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}))}};
          set('name','外带用印双人复核规则组'); set('desc','印章外带与异地用印前的双人复核与审批一致性校验'); set('biz','用印流程'); set('agent','用印审查智能体');
        })()""")
        await ev("document.querySelector('.body [data-a=\"fillRefs\"]').click()"); await asyncio.sleep(0.6)
        print('AI picker:', await ev("JSON.stringify({open:!!document.querySelector('#pickerMask'), title:document.querySelector('#pickerMask h2')?.textContent, sub:document.querySelector('#pickerMask .picker-sub')?.innerText, rows:document.querySelectorAll('#pickerMask .picker-row').length, names:[...document.querySelectorAll('#pickerMask .picker-row b')].map(e=>e.innerText), checked:document.querySelectorAll('#pickerMask .pk-check:checked').length})"))
        await shot('demo-18-group-ai-picker.png')
        await click('#pickerMask [data-a="pickerOk"]'); await asyncio.sleep(0.4)
        print('after AI add: refs', await ev("document.querySelectorAll('#refList [data-ref]').length"), '| toast:', await toast())
        await ev("document.querySelector('.body [data-a=\"pickFormRefs\"]').click()"); await asyncio.sleep(0.5)
        print('manual picker rows:', await ev("document.querySelectorAll('#pickerMask .picker-row').length"), '| checked', await ev("document.querySelectorAll('#pickerMask .pk-check:checked').length"))
        await ev("(function(){let c=document.querySelectorAll('#pickerMask .pk-check');c[0].click();c[2].click();let s=document.querySelector('#pickerMask select');})()")
        await asyncio.sleep(0.2)
        print('count label:', await ev("document.querySelector('#pickCount').textContent"))
        await shot('demo-19-group-manual-picker.png')
        await click('#pickerMask [data-a="pickerOk"]'); await asyncio.sleep(0.4)
        print('after manual add: refs', await ev("document.querySelectorAll('#refList [data-ref]').length"), '| toast:', await toast())
        await shot('demo-20-group-form-refs.png')
        await click('.foot [data-a="saveG"]'); await asyncio.sleep(0.8)
        print('after save toast:', await toast(), '| panel:', await ptitle(), '| g count:', await ev('db.g.length'), '|', (await pbody(220)))
        print('new group:', await ev("JSON.stringify((()=>{let g=db.g.find(x=>x.name==='外带用印双人复核规则组');return g?{id:g.id,v:g.v,refs:g.refs,org:g.org,seal:g.seal,biz:g.biz,agent:g.agent}:null})())"))
        await shot('demo-21-group-manual-saved.png')
        await closeAll()

        # ---- S9 调用记录 ----
        print('\n== S9 调用记录')
        await click('[data-a="go:5"]')
        print('title', await ev("document.querySelector('#main .heading h1').textContent"), '| total', await ev("document.querySelector('#total').textContent"))
        print('row1:', (await ev("document.querySelector('#result tbody tr').innerText.replace(/\\s+/g,' ')"))[:220])
        await shot('demo-22-log-list.png')
        await click('#result tbody tr [data-a^="open:"]'); await asyncio.sleep(0.5)
        print('log detail:', await ptitle(), '|', (await pbody(760)))
        await shot('demo-23-log-detail.png')
        await closeAll()

        # ---- S10 日常反馈 ----
        print('\n== S10 日常反馈')
        await click('[data-a="go:6"]')
        print('title', await ev("document.querySelector('#main .heading h1').textContent"), '| total', await ev("document.querySelector('#total').textContent"), '| tree', (await ev("[...document.querySelectorAll('#tree .tree-item')].map(e=>e.innerText.trim().replace(/\\s+/g,' ')).join(' | ')")))
        await shot('demo-24-feedback-list.png')
        await click('#result tbody tr [data-a^="open:"]'); await asyncio.sleep(0.5)
        print('fb detail:', await ptitle(), '|', (await pbody(420)))
        print('fb acts:', await ev("[...document.querySelectorAll('#mask [data-a]')].map(e=>e.dataset.a+'::'+(e.innerText||'').trim()).join('||')"))
        await shot('demo-25-feedback-detail.png')
        # click 受理
        r = await clickText('受理')
        print('click 受理 ->', r, '| toast:', await toast(), '| title:', await ptitle())
        print('fb after:', await ev("JSON.stringify(db.f.find(f=>f.id==='F1'))"))
        print('body after accept:', (await pbody(300)))
        await shot('demo-26-feedback-accepted.png')
        await closeAll()

        # ---- S11 AI 助手 ----
        print('\n== S11 AI 助手')
        await ev("document.querySelector('#nav .nav-ai').click()"); await asyncio.sleep(0.5)
        print('panel:', await ptitle(), '| chips:', await ev("[...document.querySelectorAll('#mask .chip, #mask [data-a^=\"aiAsk\"]')].map(e=>e.innerText.trim()).join(' | ').slice(0,200)"))
        async def ask(q):
            await ev("(function(){let el=document.querySelector('#question');el.value=%s;document.querySelector('#mask [data-a=\"askSend\"]').click()})()" % json.dumps(q, ensure_ascii=False))
            await asyncio.sleep(0.8)
        await ask('有哪些未落地条款')
        print('A1 tail:', (await ev("document.querySelector('#chatlog').innerText.replace(/\\n+/g,' | ')"))[-420:])
        await shot('demo-27-ai-query.png')
        await ask('把 R3 风险等级改为中风险')
        print('A2 card:', await ev("document.querySelector('.ai-op')?document.querySelector('.ai-op').innerText.replace(/\\n+/g,' | '):''"))
        await shot('demo-28-ai-confirm.png')
        await click('#mask [data-a^="aiDo:"]'); await asyncio.sleep(0.7)
        print('after aiDo R3:', await ev("JSON.stringify({risk:get('R3').risk,v:get('R3').v})"), '| tail:', (await ev("document.querySelector('#chatlog').innerText.replace(/\\n+/g,' | ')"))[-200:])
        await shot('demo-29-ai-done.png')
        await closeAll()

        # ---- S12 收尾总览（回退前） ----
        print('\n== S12 总览（回退前）')
        await click('[data-a="go:0"]')
        await asyncio.sleep(0.6)
        print('metrics:', await metrics())
        print('todo:', await ev("(function(){let t=document.querySelector('#main').innerText.replace(/\\s+/g,' ');let i=t.indexOf('待办事项');return t.slice(i,i+110)})()"))
        await shot('demo-30-overview-before-restore.png')

        # ---- S13 历史版本恢复 ----
        print('\n== S13 历史版本')
        await click('[data-a="go:1"]')
        await click('#result [data-a="moremenu:P1"]')
        print('menu:', await ev("[...document.querySelectorAll('#popmenu .pop-item')].map(b=>b.innerText.trim()).join('|')"))
        await click('#popmenu [data-a="hist:P1"]'); await asyncio.sleep(0.5)
        print('hist panel:', await ptitle(), '| items:', await ev("[...document.querySelectorAll('#mask .ver')].map(e=>e.innerText.replace(/\\s+/g,' ').slice(0,50)).join(' || ').slice(0,420)"))
        await shot('demo-31-history.png')
        await ev("document.querySelector('#mask .ver summary button[data-a=\"restore:P1:5\"]').click()"); await asyncio.sleep(0.8)
        print('restore toast:', await toast(), '| panel:', await ptitle(), '|', (await pbody(200)))
        print('P1 after restore:', await ev("JSON.stringify({v:get('P1').v,c1v:get('C1').v,c1:get('C1').body, r1pending:pending(get('R1'))})"))
        await shot('demo-32-restored.png')
        await closeAll()
        print('left panel rule pending count:', await ev("JSON.stringify(db.r.filter(pending).map(r=>r.id))"))
        print('left unmet:', await ev("JSON.stringify(db.c.filter(c=>unmet(c)).map(c=>c.id))"))
        print('ERRORS', errs())
try: asyncio.run(main())
finally:
    proc.terminate()
    try: proc.wait(timeout=5)
    except Exception: proc.kill()
    shutil.rmtree(profile, ignore_errors=True)
