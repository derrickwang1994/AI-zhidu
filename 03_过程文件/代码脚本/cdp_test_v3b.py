import asyncio, json, os, subprocess, time, urllib.request, tempfile, shutil
import base64, websockets
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
URL = 'http://127.0.0.1:8765/index.html?t=' + str(int(time.time()))
PORT = 9344
SHOTS = r'F:\agentShare\data\demo-backups\shots'
profile = tempfile.mkdtemp(prefix='cdp-test-v3b-')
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
            if 'exceptionDetails' in res or 'exceptionDetails' in res.get('result', {}):
                ed = res.get('exceptionDetails') or res.get('result', {}).get('exceptionDetails', {})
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
        print('initial errors', errs())

        # A. popmenu closes when an item is clicked
        await click('[data-a="go:1"]')
        await click('[data-a="moremenu:P1"]')
        print('menu open, hidden=', await ev('document.querySelector("#popmenu").hidden'))
        await click('#popmenu [data-a="hist:P1"]')
        print('after item click: popmenu hidden=', await ev('document.querySelector("#popmenu").hidden'), 'panel=', await ptitle())
        await shot('v3b-01-history-clean.png')
        await click('#mask [data-a="close"]')

        # B. manual new group end-to-end
        await click('[data-a="go:4"]')
        before = await ev('db.g.length')
        await click('[data-a="new:4"]')
        await click('.body [data-a="newMode:manual"]')
        print('form title', await ptitle())
        await click('.body [data-a="pickFormRefs"]')
        await ev('(function(){let c=document.querySelectorAll("#pickerMask .pk-check");c[0].click();c[1].click()})()')
        await asyncio.sleep(0.2)
        await click('#pickerMask [data-a="pickerOk"]')
        print('refs after manual pick', await ev('document.querySelectorAll("#refList [data-ref]").length'))
        await ev('''(function(){
          let set=(id,v)=>{let el=document.getElementById(id);if(el){el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}))}};
          set('name','外带用印双人复核规则组');
          set('desc','印章外带与异地用印前的双人复核与审批一致性校验');
          set('biz','用印流程');
          set('agent','用印审查智能体');
        })()''')
        await asyncio.sleep(0.3)
        await shot('v3b-02-manual-form.png')
        print('field vals before save', await ev('JSON.stringify({name:(document.querySelector("#name")||{}).value,desc:(document.querySelector("#desc")||{}).value,org:(document.querySelector("#org")||{}).value,seal:(document.querySelector("#seal")||{}).value,ex:(document.querySelector("#ex")||{}).value,filetype:(document.querySelector("#filetype")||{}).value,agent:(document.querySelector("#agent")||{}).value})'))
        msg_before = await ev('document.querySelector("#toast").textContent')
        await click('.foot [data-a="saveG"]')
        await asyncio.sleep(0.6)
        print('toast after save:', await ev('document.querySelector("#toast").textContent'), '| prev toast:', msg_before)
        print('after saveG: g count', before, '->', await ev('db.g.length'), 'panel', await ptitle())
        last = await ev('JSON.stringify(db.g[0])')
        print('new group', (last or '')[:400])
        await shot('v3b-03-group-saved-detail.png')
        if await ev('!!document.querySelector("#mask [data-a=\\"close\\"]")'):
            await click('#mask [data-a="close"]')
        await click('[data-a="go:4"]')
        print('list total', await ev('document.querySelector("#total").textContent'), 'rows', await ev('document.querySelectorAll("#result tbody tr").length'))
        await shot('v3b-04-group-list-after.png')
        print('ERRORS', errs())
try: asyncio.run(main())
finally:
    proc.terminate()
    try: proc.wait(timeout=5)
    except Exception: proc.kill()
    shutil.rmtree(profile, ignore_errors=True)
