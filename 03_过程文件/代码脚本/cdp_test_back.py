import asyncio, json, base64, os, subprocess, sys, time, urllib.request, tempfile, shutil
import websockets

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
PORT = 9334
URL = 'http://127.0.0.1:8765/index.html'
OUT = r'F:\agentShare\data\demo-backups\shots'
os.makedirs(OUT, exist_ok=True)
profile = tempfile.mkdtemp(prefix='cdp-shot2-')
proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
                         f'--remote-debugging-port={PORT}', f'--user-data-dir={profile}', '--window-size=1400,900', 'about:blank'],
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
    async with websockets.connect(get_ws(), max_size=30_000_000) as ws:
        mid = 0
        events = []
        async def send(method, params=None):
            nonlocal mid
            mid += 1
            myid = mid
            await ws.send(json.dumps({'id': myid, 'method': method, 'params': params or {}}))
            while True:
                msg = json.loads(await ws.recv())
                if msg.get('id') == myid:
                    return msg
                events.append(msg)
        async def ev(expr):
            r = await send('Runtime.evaluate', {'expression': expr, 'returnByValue': True, 'awaitPromise': True})
            res = r.get('result', {})
            if 'exceptionDetails' in res:
                return ('EXC', res['exceptionDetails'].get('text'))
            return res.get('result', {}).get('value')
        async def shot(name):
            r = await send('Page.captureScreenshot', {'format': 'png'})
            open(os.path.join(OUT, name), 'wb').write(base64.b64decode(r['result']['data']))
        await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable')
        await send('Emulation.setDeviceMetricsOverride', {'width': 1100, 'height': 900, 'deviceScaleFactor': 1, 'mobile': False})
        await send('Page.navigate', {'url': URL})
        await asyncio.sleep(3)
        await ev('document.querySelector(\'[data-a="go:1"]\').click()')
        await asyncio.sleep(0.6)
        # open P1
        await ev('document.querySelector(\'[data-a="open:P1"]\').click()')
        await asyncio.sleep(0.5)
        print('head html', await ev('document.querySelector(".head").innerHTML'))
        print('head buttons', await ev('[...document.querySelectorAll(".head button")].map(b=>b.dataset.a+"|"+b.className)'))
        # switch tab multiple times
        await ev('document.querySelector(\'[data-a="ptab:1"]\').click()'); await asyncio.sleep(0.2)
        await ev('document.querySelector(\'[data-a="ptab:2"]\').click()'); await asyncio.sleep(0.2)
        await ev('document.querySelector(\'[data-a="ptab:1"]\').click()'); await asyncio.sleep(0.3)
        print('active after switches', await ev('document.querySelector(".body .seg .sel")?.textContent'))
        # open a clause from clause tab
        cid = await ev('document.querySelector(\'.body [data-a^="open:C"]\')?.dataset.a')
        print('clause link', cid)
        await ev('document.querySelector(\'.body [data-a^="open:C"]\').click()'); await asyncio.sleep(0.4)
        print('clause modal title', await ev('document.querySelector(".head h2")?.textContent'))
        # back
        await ev('document.querySelector(\'.head button\').click()'); await asyncio.sleep(0.4)
        print('after back title', await ev('document.querySelector(".head h2")?.textContent'), 'active', await ev('document.querySelector(".body .seg .sel")?.textContent'))
        # back again should close to list
        await ev('document.querySelector(\'.head button\').click()'); await asyncio.sleep(0.4)
        print('after back2 mask hidden', await ev('document.querySelector("#mask").hidden'), 'title', await ev('document.querySelector(".head h2")?.textContent'))
        # reopen P1 -> default tab 0
        await ev('document.querySelector(\'[data-a="open:P1"]\').click()'); await asyncio.sleep(0.4)
        print('reopen active', await ev('document.querySelector(".body .seg .sel")?.textContent'))
        # stat link from tab
        await ev('document.querySelector(\'.body [data-a^="stat:"]\').click()'); await asyncio.sleep(0.4)
        print('stat title', await ev('document.querySelector(".head h2")?.textContent'))
        await ev('document.querySelector(\'.head button\').click()'); await asyncio.sleep(0.4)
        # gaps link from policy
        print('back active', await ev('document.querySelector(".body .seg .sel")?.textContent'))
        await ev('document.querySelector(\'.body [data-a^="gaps:"]\').click()'); await asyncio.sleep(0.4)
        print('gaps title', await ev('document.querySelector(".head h2")?.textContent'))
        await ev('document.querySelector(\'.head button\').click()'); await asyncio.sleep(3)
        # narrow width screenshot (390)
        await send('Emulation.setDeviceMetricsOverride', {'width': 390, 'height': 844, 'deviceScaleFactor': 1, 'mobile': True})
        await asyncio.sleep(1.0)
        print('active narrow', await ev('document.querySelector(".body .seg .sel")?.textContent'))
        await shot('7-narrow.png')
        errs = [e for e in events if e['method'] in ('Runtime.exceptionThrown',)]
        print('exceptions', len(errs), json.dumps(errs, ensure_ascii=False)[:800])

try:
    asyncio.run(main())
finally:
    proc.terminate()
    try: proc.wait(timeout=5)
    except Exception: proc.kill()
    shutil.rmtree(profile, ignore_errors=True)
