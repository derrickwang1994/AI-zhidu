import asyncio, json, base64, os, subprocess, time, urllib.request, tempfile, shutil
import websockets
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
PORT = 9342
URL = 'http://127.0.0.1:8765/index.html?v=3'
OUT = r'F:\agentShare\data\demo-backups\shots'
profile = tempfile.mkdtemp(prefix='cdp-v3-')
proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', f'--remote-debugging-port={PORT}', f'--user-data-dir={profile}', '--window-size=1400,900', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
    async with websockets.connect(get_ws(), max_size=30_000_000) as ws:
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
                return 'EXC:' + str(res['exceptionDetails'].get('exception', {}).get('description') or res['exceptionDetails'].get('text'))
            return res.get('result', {}).get('value')
        async def shot(name, full=False):
            r = await send('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': full})
            open(os.path.join(OUT, name), 'wb').write(base64.b64decode(r['result']['data']))
            print('shot', name)
        await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable')
        await send('Emulation.setDeviceMetricsOverride', {'width': 1600, 'height': 1000, 'deviceScaleFactor': 1, 'mobile': False})
        await send('Page.navigate', {'url': URL}); await asyncio.sleep(3)
        # hit kpi
        await ev('document.querySelector("#ovKpiHit").click()'); await asyncio.sleep(0.4)
        print('hit panel:', await ev('document.querySelector(".head h2")?.textContent'))
        await ev('document.querySelector(".head button").click()'); await asyncio.sleep(0.3)
        await ev('document.querySelector("#ovGovConflict").click()'); await asyncio.sleep(0.4)
        print('conflict panel:', await ev('document.querySelector(".head h2")?.textContent'), 'cards', await ev('document.querySelectorAll(".body .box").length'))
        await ev('document.querySelector(".head button").click()'); await asyncio.sleep(0.3)
        await ev('document.querySelector("#ovGovMiss").click()'); await asyncio.sleep(0.4)
        print('miss panel:', await ev('document.querySelector(".head h2")?.textContent'), 'rows', await ev('document.querySelectorAll(".body .box").length'))
        await ev('document.querySelector(".head button").click()'); await asyncio.sleep(0.3)
        await ev('document.querySelector("#ovKpiCalls").click()'); await asyncio.sleep(0.5)
        print('calls page total:', await ev('document.querySelector("#total")?.textContent'), 'active nav:', await ev('document.querySelector("#nav .active")?.textContent'))
        await ev('document.querySelector(\'[data-a="go:0"]\').click()'); await asyncio.sleep(0.6)
        await ev('document.querySelectorAll("[data-sys]")[0].click()'); await asyncio.sleep(0.5)
        print('sys rec total:', await ev('document.querySelector("#total")?.textContent'), 'drill:', await ev('document.querySelector("#scope .note")?.textContent?.trim()'))
        await ev('document.querySelector(\'[data-a="go:0"]\').click()'); await asyncio.sleep(0.6)
        await ev('document.querySelectorAll("[data-top]")[0].click()'); await asyncio.sleep(0.5)
        print('top rec total:', await ev('document.querySelector("#total")?.textContent'), 'drill:', await ev('document.querySelector("#scope .note")?.textContent?.trim()'))
        await ev('document.querySelector(\'[data-a="go:0"]\').click()'); await asyncio.sleep(0.6)
        await ev('document.querySelector("#ovKpiGov").click()'); await asyncio.sleep(0.3)
        # widths
        await send('Emulation.setDeviceMetricsOverride', {'width': 1366, 'height': 1050, 'deviceScaleFactor': 1, 'mobile': False})
        await asyncio.sleep(0.8); await shot('overview-1366.png')
        await send('Emulation.setDeviceMetricsOverride', {'width': 390, 'height': 1400, 'deviceScaleFactor': 1, 'mobile': True})
        await asyncio.sleep(0.8); await shot('overview-390.png')
        errs = [e for e in events if e['method'] in ('Runtime.exceptionThrown',)]
        print('EXCEPTIONS', len(errs), json.dumps(errs, ensure_ascii=False)[:1000])
try:
    asyncio.run(main())
finally:
    proc.terminate()
    try: proc.wait(timeout=5)
    except Exception: proc.kill()
    shutil.rmtree(profile, ignore_errors=True)
