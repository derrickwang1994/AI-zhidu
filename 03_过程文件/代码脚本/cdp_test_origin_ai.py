import asyncio, json, base64, os, subprocess, time, urllib.request, tempfile, shutil
import websockets

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
PORT = 9335
URL = 'http://127.0.0.1:8765/index.html'
OUT = r'F:\agentShare\data\demo-backups\shots'
os.makedirs(OUT, exist_ok=True)
profile = tempfile.mkdtemp(prefix='cdp-orig-')

proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
                         f'--remote-debugging-port={PORT}', f'--user-data-dir={profile}', '--window-size=1600,1000', 'about:blank'],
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

async def main():
    ws_url = get_ws()
    async with websockets.connect(ws_url, max_size=30_000_000) as ws:
        mid = 0
        events = []
        async def send(method, params=None):
            nonlocal mid
            mid += 1
            await ws.send(json.dumps({'id': mid, 'method': method, 'params': params or {}}))
            while True:
                msg = json.loads(await ws.recv())
                if msg.get('id') == mid:
                    return msg
                events.append(msg)
        async def ev(expr):
            r = await send('Runtime.evaluate', {'expression': expr, 'returnByValue': True, 'awaitPromise': True})
            res = r.get('result', {})
            if 'exceptionDetails' in res:
                print('EVAL EXC', expr[:100], json.dumps(res['exceptionDetails'], ensure_ascii=False)[:500])
            return res.get('result', {}).get('value')
        async def shot(name):
            r = await send('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False})
            data = base64.b64decode(r['result']['data'])
            open(os.path.join(OUT, name), 'wb').write(data)
            print('shot', name, len(data))
        async def click(sel):
            ok = await ev("(()=>{let e=document.querySelector(%s);if(!e)return false;e.click();return true})()" % json.dumps(sel))
            if not ok:
                print('MISSING SEL', sel)
            await asyncio.sleep(0.7)

        await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable')
        await send('Emulation.setDeviceMetricsOverride', {'width': 1600, 'height': 1000, 'deviceScaleFactor': 1, 'mobile': False})
        await send('Page.navigate', {'url': URL})
        await asyncio.sleep(3)

        # ---- 1. open P1 detail, origin tab ----
        await click('[data-a="go:1"]')
        await click('[data-a="open:P1"]')
        print('== origin tab ==')
        print('paras', await ev("document.querySelectorAll('.orig-doc p').length"))
        print('first para', await ev("document.querySelector('.orig-doc p')?.innerText.slice(0,80)"))
        print('edit btn', await ev("!!document.querySelector('[data-a^=\"editOrigin:\"]')"))
        await shot('o1-origin-view.png')

        # focus via clause tab
        await click('[data-a="ptab:1"]')
        print('clause detail link', await ev("document.querySelector('[data-a^=\"ptab:0:C\"]')?.dataset.a"))
        await click('[data-a^="ptab:0:C"]')
        print('focus paras', await ev("document.querySelectorAll('.orig-doc p.focus').length"), 'tab', await ev("document.querySelector('.body .seg .sel')?.textContent"))
        await shot('o2-origin-focus.png')

        # ---- 2. inline edit ----
        await click('[data-a^="editOrigin:"]')
        await asyncio.sleep(0.5)
        print('== edit mode ==')
        print('textarea exists', await ev("!!document.querySelector('#originText')"))
        print('ta len', await ev("document.querySelector('#originText')?.value.length"))
        await shot('o3-origin-edit.png')
        edited = await ev("""(()=>{let t=document.querySelector('#originText');let v=t.value;
            v=v.replace('集团印章管理部门批准后方可外带。','集团印章管理部门批准并抄送法务部门后方可外带。');
            v+='\\n第七条 【用印复核】用印前须复核审批单编号与用印份数。';
            t.value=v;return v})()""")
        print('edited tail', edited[-80:])
        print('p v before', await ev("get('P1').v"), 'clauses before', await ev("rows(get('P1')).length"), 'R2 cv', await ev("get('R2').cv"), 'R2 pending', await ev("pending(get('R2'))"))
        await click('[data-a^="saveOrigin:"]')
        await asyncio.sleep(1)
        print('toast', await ev("document.querySelector('#toast')?.textContent"))
        print('p v after', await ev("get('P1').v"), 'clauses after', await ev("rows(get('P1')).length"))
        print('R2 cv/pending', await ev("[get('R2').cv, pending(get('R2'))]"))
        print('tab labels', await ev("[...document.querySelectorAll('.body .seg button')].map(b=>b.textContent)"))
        print('orig text has new clause', await ev("document.querySelector('.orig-doc')?.innerText.includes('第七条')"))
        await shot('o4-origin-after-save.png')

        # clauses tab check
        await click('[data-a="ptab:1"]')
        print('clause count text', await ev("document.querySelector('.body .seg .sel')?.textContent"))
        print('new clause card', await ev("document.querySelector('.body')?.innerText.includes('用印复核')"))
        print('R2 pending shown', await ev("document.querySelector('.body')?.innerText.includes('条款待确认') || document.querySelector('.body')?.innerText.includes('待确认') || document.querySelector('.body')?.innerText.includes('条款已更新')"))
        print('clause tab body snippet', (await ev("document.querySelector('.body')?.innerText"))[:500].replace('\n',' | '))
        await shot('o5-clauses-after.png')
        await click('[data-a="ptab:2"]')
        print('rules tab snippet', (await ev("document.querySelector('.body')?.innerText"))[:500].replace('\n',' | '))
        await shot('o6-rules-after.png')

        # back to origin view and check version
        await click('[data-a="ptab:0"]')
        print('after edit back to view, textarea?', await ev("!!document.querySelector('#originText')"))

        # ---- 3. G1 AI rules ----
        print('== G1 AI ==')
        await click('[data-a="go:4"]')
        await click('[data-a="open:G1"]')
        print('detail refs before', await ev("get('G1').refs.length"), 'v', await ev("get('G1').v"))
        print('ai btn', await ev("!!document.querySelector('[data-a^=\"aiGroup:\"]')"), 'manual btn', await ev("!!document.querySelector('[data-a^=\"pickGroup:\"]')"))
        await shot('o7-group-detail.png')
        await click('[data-a^="aiGroup:"]')
        print('AI panel title', await ev("document.querySelector('.head h2')?.textContent"))
        print('cands', await ev("[...document.querySelectorAll('.body input[class=opt-check]')].map(i=>i.id+':'+i.closest('.option').innerText.split('\\n')[0])"))
        print('AI subtitles', await ev("[...document.querySelectorAll('.body .option .sub')].map(e=>e.textContent).slice(0,6)"))
        await shot('o8-ai-panel.png')
        # uncheck second candidate if exists
        await ev("(()=>{let c=[...document.querySelectorAll('.body input.opt-check')];if(c[1])c[1].checked=false})()")
        await click('[data-a^="addGroupRules:"]')
        await asyncio.sleep(1)
        print('toast', await ev("document.querySelector('#toast')?.textContent"))
        print('G1 refs after AI', await ev("get('G1').refs.map(a=>a.id+':'+a.m)"), 'v', await ev("get('G1').v"))
        print('head title', await ev("document.querySelector('.head h2')?.textContent"))
        print('body has new rule', await ev("document.querySelector('.body')?.innerText.includes('签署证书有效期校验')"))
        await shot('o9-g1-after-ai.png')

        # ---- 4. manual add G1 ----
        await click('[data-a^="pickGroup:"]')
        print('pick title', await ev("document.querySelector('.head h2')?.textContent"))
        print('pick count', await ev("document.querySelectorAll('.body input.opt-check').length"))
        await shot('o10-pick-panel.png')
        await ev("(()=>{let c=[...document.querySelectorAll('.body input.opt-check')];if(c[0])c[0].checked=true;if(c[1])c[1].checked=true; let s=document.querySelector('.body .option select'); if(s)s.value='可选';})()")
        await click('[data-a^="addGroupRules:"]')
        await asyncio.sleep(1)
        print('toast', await ev("document.querySelector('#toast')?.textContent"))
        print('G1 refs after manual', await ev("get('G1').refs.map(a=>a.id+':'+a.m+':v'+a.v)"), 'v', await ev("get('G1').v"))
        await shot('o11-g1-after-manual.png')

        # ---- 5. AI empty G6 and form AI ----
        await click('[data-a^="go:4"]')
        await click('[data-a="open:G6"]')
        await click('[data-a^="aiGroup:"]')
        print('G6 AI empty:', (await ev("document.querySelector('.body')?.innerText"))[:220].replace('\n',' | '))
        await shot('o12-g6-ai-empty.png')

        # ---- 6. groupForm AI fill ----
        await click('[data-a="edit:G2"]')
        print('form title', await ev("document.querySelector('.head h2')?.textContent"))
        await shot('o13-group-form.png')
        print('before selected refs', await ev("[...document.querySelectorAll('select[id^=ref]')].filter(s=>s.value!=='不执行').map(s=>s.id+':'+s.value)"))
        await click('[data-a="fillRefs"]')
        await asyncio.sleep(0.4)
        print('toast', await ev("document.querySelector('#toast')?.textContent"))
        print('after selected refs', await ev("[...document.querySelectorAll('select[id^=ref]')].filter(s=>s.value!=='不执行').map(s=>s.id+':'+s.value)"))
        await shot('o14-group-form-ai.png')

        print('ERRORS', json.dumps([e for e in events if e['method'] in ('Runtime.exceptionThrown',)], ensure_ascii=False)[:1500])
        logs = [e for e in events if e['method'] == 'Log.entryAdded' and e['params']['entry'].get('level') == 'error' and 'favicon' not in e['params']['entry'].get('text','').lower() and 'favicon' not in str(e['params']['entry'].get('url',''))]
        print('LOG ERRORS', json.dumps(logs, ensure_ascii=False)[:1000])

try:
    asyncio.run(main())
finally:
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except Exception:
        proc.kill()
    shutil.rmtree(profile, ignore_errors=True)
