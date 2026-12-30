import asyncio, json, os, subprocess, time, urllib.request, tempfile, shutil, sys
import base64, websockets
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
URL = 'http://127.0.0.1:8765/index.html?t=' + str(int(time.time()))
PORT = 9343
SHOTS = r'F:\agentShare\data\demo-backups\shots'
profile = tempfile.mkdtemp(prefix='cdp-test-v3-')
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
            if 'exceptionDetails' in res.get('result', {}) or 'exceptionDetails' in res:
                ed = res.get('exceptionDetails') or r.get('result', {}).get('exceptionDetails', {})
                return ('EXC', json.dumps(ed, ensure_ascii=False)[:500])
            return res.get('result', {}).get('value')
        async def shot(name):
            await asyncio.sleep(0.5)
            r = await send('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False})
            data = base64.b64decode(r['result']['data'])
            open(os.path.join(SHOTS, name), 'wb').write(data)
            print('shot', name, len(data))
        async def click(sel):
            v = await ev("(function(){let el=document.querySelector(%s);if(!el)return 'NOTFOUND';el.click();return 'ok'})()" % json.dumps(sel))
            if v != 'ok': print('CLICK FAIL', sel, v)
            await asyncio.sleep(0.35)
            return v
        async def ptitle():
            return await ev("document.querySelector('#mask .head h2')?document.querySelector('#mask .head h2').textContent:''")
        def errs():
            out = []
            for e in events:
                if e['method'] == 'Runtime.exceptionThrown':
                    d = e['params']['exceptionDetails']; out.append('EXC: ' + str(d.get('text')) + ' ' + str((d.get('exception') or {}).get('description'))[:200])
                if e['method'] == 'Log.entryAdded' and e['params']['entry'].get('level') == 'error' and 'favicon' not in str(e['params']['entry']):
                    out.append('LOG: ' + str(e['params']['entry'].get('text'))[:200])
            return out
        await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable')
        await send('Page.navigate', {'url': URL})
        await asyncio.sleep(3)

        print('== 0 initial ==', await ev('document.title'), 'errors', errs())
        print('nav buttons', await ev('[...document.querySelectorAll("#nav button")].map(b=>b.textContent.trim()).join("|")'))
        print('assistant btn', await ev('!!document.querySelector("#nav .nav-ai")'))

        # ---------- 1 制度库 ----------
        await click('[data-a="go:1"]')
        print('== 1 制度库 ==')
        print('hash', await ev('location.hash'), 'group select count', await ev('document.querySelectorAll("select#group,select#second").length'))
        print('tree html:', (await ev('document.querySelector("#tree").innerText'))[:220])
        print('tree items', await ev('[...document.querySelectorAll("#tree .tree-item")].map(e=>e.textContent.trim()).join(" | ")'))
        print('total', await ev('document.querySelector("#total").textContent'), 'rows', await ev('document.querySelectorAll("#result tbody tr").length'))
        await shot('v3-01-policy-list.png')
        await ev('document.querySelector("#tree .tree-item").click()'); await asyncio.sleep(0.4)
        print('after tree click total', await ev('document.querySelector("#total").textContent'), 'active', await ev('document.querySelector("#tree .tree-item.on")?.textContent.trim()'))
        await ev("document.querySelector('[data-a=\"treeRoot\"]').click()"); await asyncio.sleep(0.3)

        # popover
        await click('[data-a="moremenu:P1"]')
        print('popmenu hidden', await ev('document.querySelector("#popmenu")?.hidden'), 'items:', await ev('[...document.querySelectorAll("#popmenu .pop-item")].map(b=>b.textContent.trim()).join("|")'))
        await shot('v3-02-policy-menu.png')
        await click('#popmenu [data-a="hist:P1"]')
        print('panel title', await ptitle())
        print('history versions', await ev('[...document.querySelectorAll(".body .ver .ver-t")].map(e=>e.textContent.trim().slice(0,20)).join(" || ")'))
        print('restore buttons', await ev('[...document.querySelectorAll(".body .ver summary button")].map(b=>b.dataset.a).join(",")'))
        await shot('v3-03-history.png')
        # restore V1
        await click('.body .ver summary button[data-a="restore:P1:1"]')
        await asyncio.sleep(0.5)
        print('after restore: P1 v=', await ev('get("P1").v'), 'intro=', (await ev('get("P1").intro')), 'c1 body=', (await ev('get("C1").body'))[:20], 'panel title', await ptitle())
        await shot('v3-04-restored.png')
        await click('#mask [data-a="close"]')

        # ---------- 2 条款库 ----------
        await click('[data-a="go:2"]')
        print('== 2 条款库 ==')
        print('hash', await ev('location.hash'), 'title', await ev('document.querySelector("#main .heading h1").textContent'))
        print('cols', await ev('[...document.querySelectorAll("#result th")].map(e=>e.textContent).join("|")'))
        print('rows', await ev('document.querySelectorAll("#result tbody tr").length'), 'total', await ev('document.querySelector("#total").textContent'))
        ti = await ev('[...document.querySelectorAll("#tree .tree-item")].map(e=>e.textContent.trim()).join(" | ")')
        print('tree items', (ti or '')[:300])
        print('first row text', (await ev('document.querySelector("#result tbody tr").innerText'))[:220].replace('\n', ' / '))
        await shot('v3-05-clause-list.png')
        await ev('document.querySelector("#tree .tree-item").click()'); await asyncio.sleep(0.4)
        print('clause filtered total', await ev('document.querySelector("#total").textContent'))
        # open clause detail
        await click('#result tbody tr')
        print('clause panel', await ptitle(), '| has 关联:', (await ev('document.querySelector(".body").innerText')).find('关联原子规则') >= 0)
        await click('#mask [data-a="close"]')

        # ---------- 3 原子规则 ----------
        await click('[data-a="go:3"]')
        print('== 3 原子规则 ==')
        print('ruleGroups cell', await ev('document.querySelector("#result a[data-a^=\\"ruleGroups\\"]")?.textContent'))
        await click('#result [data-a="ruleGroups:R6"]')
        print('panel', await ptitle(), '| body:', (await ev('document.querySelector(".body").innerText')).replace('\n', ' / ')[:180])
        await shot('v3-06-rule-groups.png')
        await click('#mask [data-a="close"]')
        await click('[data-a="new:3"]')
        print('rule form title', await ptitle(), 'cond rows', await ev('document.querySelectorAll("#condRows .cond-input").length'), 'labels', await ev('[...document.querySelectorAll("#condRows .cond-label")].map(e=>e.textContent).join(",")'))
        await click('[data-a="addCond"]'); await click('[data-a="addCond"]')
        print('after add rows', await ev('document.querySelectorAll("#condRows .cond-input").length'))
        await ev('(function(){let ins=document.querySelectorAll("#condRows .cond-input");ins[0].value="条件值A";ins[1].value="条件值B";ins[2].value="条件值C"})()')
        await click('#condRows .cond-row:nth-child(2) .cond-del')
        print('after del rows', await ev('[...document.querySelectorAll("#condRows .cond-input")].map(i=>i.value).join("|")'), 'labels', await ev('[...document.querySelectorAll("#condRows .cond-label")].map(e=>e.textContent).join(",")'))
        await shot('v3-07-rule-form-conds.png')
        await click('#mask [data-a="close"]')
        # edit R1 & save
        await click('[data-a="edit:R1"]')
        print('edit R1 title', await ptitle(), 'conds', await ev('[...document.querySelectorAll("#condRows .cond-input")].map(i=>i.value).join("|")'))
        await click('[data-a="addCond"]')
        await ev('(function(){let ins=document.querySelectorAll("#condRows .cond-input");ins[ins.length-1].value="外带申请未上传审批单"})()')
        await click('[data-a="saveR"]')
        await asyncio.sleep(0.6)
        print('R1 after save: v', await ev('get("R1").v'), 'conds', await ev('JSON.stringify(get("R1").conds)'), 'panel', await ptitle())
        await click('#mask [data-a="close"]')

        # ---------- 4 场景规则组 ----------
        await click('[data-a="go:4"]')
        print('== 4 场景规则组 ==')
        print('heading actions', await ev('[...document.querySelectorAll("#main .heading .flex button")].map(b=>b.textContent.trim()).join("|")'))
        await click('[data-a="new:4"]')
        print('new choice panel', await ptitle(), 'cards', await ev('[...document.querySelectorAll(".body .type-card b")].map(e=>e.textContent).join("|")'))
        await shot('v3-08-group-new-choice.png')
        await click('.body [data-a="newMode:manual"]')
        print('manual form', await ptitle(), 'refList note exists', await ev('!!document.querySelector("#refList .note")'), 'AI btn', await ev('!!document.querySelector(".body [data-a=\\"fillRefs\\"]")'), 'manual btn', await ev('!!document.querySelector(".body [data-a=\\"pickFormRefs\\"]")'))
        await click('.body [data-a="pickFormRefs"]')
        print('picker open', await ev('!!document.querySelector("#pickerMask")'), 'rows', await ev('document.querySelectorAll("#pickerMask .picker-row").length'), 'checked', await ev('document.querySelectorAll("#pickerMask .pk-check:checked").length'))
        await ev('(function(){let c=document.querySelectorAll("#pickerMask .pk-check");c[0].click();c[1].click();let s=document.querySelectorAll("#pickerMask select");if(s[1])s[1].value="可选";})()')
        await asyncio.sleep(0.3)
        await shot('v3-09-group-picker.png')
        print('picker count label', await ev('document.querySelector("#pickCount").textContent'))
        await click('#pickerMask [data-a="pickerOk"]')
        print('after pick refList rows', await ev('document.querySelectorAll("#refList [data-ref]").length'), 'picker closed', await ev('!document.querySelector("#pickerMask")'))
        # fill fields for AI match
        await ev('(function(){document.querySelector("#name").value="测试场景规则组";document.querySelector("#desc").value="合同签署前的授权与用印一致性检查";document.querySelector("#biz").value="合同签署";document.querySelector("#agent").value="合同审查智能体";})()')
        await click('.body [data-a="fillRefs"]')
        print('AI picker open', await ev('!!document.querySelector("#pickerMask")'), 'rows', await ev('document.querySelectorAll("#pickerMask .picker-row").length'), 'title', await ev('document.querySelector("#pickerMask h2")?.textContent'))
        if await ev('!!document.querySelector("#pickerMask")'):
            await shot('v3-10-group-ai-picker.png')
            await click('#pickerMask [data-a="pickerOk"]')
            print('after AI add refs', await ev('document.querySelectorAll("#refList [data-ref]").length'))
        await shot('v3-11-group-form-refs.png')
        await click('.body [data-a="saveG"]')
        await asyncio.sleep(0.6)
        print('after saveG: G9?', await ev('!!db.g.find(g=>g.id==="G9")'), 'count', await ev('db.g.length'), 'panel', await ptitle())
        if await ev('!!db.g.find(g=>g.id==="G9")'):
            print('G9', await ev('JSON.stringify({name:db.g.find(g=>g.id==="G9").name,refs:db.g.find(g=>g.id==="G9").refs})'))
        await click('#mask [data-a="close"]')
        # list popmenu includes 场景引用记录
        await click('[data-a="moremenu:G8"]')
        print('G8 menu', await ev('[...document.querySelectorAll("#popmenu .pop-item")].map(b=>b.textContent.trim()).join("|")'))
        await click('#popmenu [data-a="refs:G8"]')
        print('refs panel', await ptitle(), '|', (await ev('document.querySelector(".body").innerText')).replace('\n', ' / ')[:140])
        await click('#mask [data-a="close"]')
        # AI generated from rule flow
        await click('[data-a="new:4"]'); await click('.body [data-a="newMode:rule"]')
        print('rule base panel', await ptitle(), 'cards', await ev('document.querySelectorAll(".body .type-card").length'))
        await click('.body [data-a="baseRule:R6"]')
        print('after baseRule panel', await ptitle(), 'name val', await ev('document.querySelector("#name")?.value'), 'refs', await ev('document.querySelectorAll("#refList [data-ref]").length'))
        await shot('v3-12-group-ai-generated.png')
        await click('#mask [data-a="close"]')

        # ---------- 5 AI 助手 ----------
        print('== 5 制度AI助手 ==')
        await click('#nav .nav-ai')
        print('assistant panel', await ptitle())
        await shot('v3-13-assistant.png')
        async def send_q(q):
            await ev('(function(){let el=document.querySelector("#question");el.value=%s;document.querySelector("[data-a=\\"askSend\\"]").click()})()' % json.dumps(q, ensure_ascii=False))
            await asyncio.sleep(0.5)
        await send_q('印章外带相关制度')
        print('query chat tail', (await ev('document.querySelector("#chatlog").innerText'))[-120:].replace('\n', ' / '))
        await send_q('把 R3 风险等级改为中风险')
        print('pending cards', await ev('document.querySelectorAll(".ai-actions").length'), 'op text', (await ev('document.querySelector(".ai-op")?.innerText') or '').replace('\n', ' / '))
        await shot('v3-14-assistant-confirm.png')
        await click('.body [data-a^="aiDo:"]')
        await asyncio.sleep(0.5)
        print('after aiDo R3 risk=', await ev('get("R3").risk'), 'v=', await ev('get("R3").v'), 'panel still', await ptitle())
        await send_q('停用 G8')
        await click('.body [data-a^="aiDo:"]'); await asyncio.sleep(0.4)
        print('G8 on=', await ev('get("G8").on'))
        await send_q('把 C5 正文改为 外带印章须当日归还，逾期系统自动预警。')
        await click('.body [data-a^="aiDo:"]'); await asyncio.sleep(0.4)
        print('C5 body=', await ev('get("C5").body'), 'v=', await ev('get("C5").v'))
        print('assistant chat tail2', (await ev('document.querySelector("#chatlog").innerText'))[-260:].replace('\n', ' / '))
        await shot('v3-15-assistant-after.png')
        await click('#mask [data-a="close"]')

        # ---------- 6 assistant nav on overview & narrow screenshot ----------
        await click('[data-a="go:0"]')
        await shot('v3-16-overview.png')
        await send('Emulation.setDeviceMetricsOverride', {'width': 390, 'height': 900, 'deviceScaleFactor': 1, 'mobile': False})
        await click('[data-a="go:2"]'); await shot('v3-17-clause-390.png')
        await click('[data-a="go:1"]'); await shot('v3-18-policy-390.png')
        print('ERRORS', errs())
try: asyncio.run(main())
finally:
    proc.terminate()
    try: proc.wait(timeout=5)
    except Exception: proc.kill()
    shutil.rmtree(profile, ignore_errors=True)
