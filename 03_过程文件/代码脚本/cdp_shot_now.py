import asyncio, json, os, subprocess, time, urllib.request, tempfile, shutil, sys
import base64, websockets
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
URL = 'http://127.0.0.1:8765/index.html?t=' + str(int(time.time()))
PORT = 9341
SHOTS = r'F:\agentShare\data\demo-backups\shots'
profile = tempfile.mkdtemp(prefix='cdp-shot-')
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
            if 'exceptionDetails' in res.get('result', {}):
                return ('EXC', json.dumps(res['result']['exceptionDetails'], ensure_ascii=False)[:400])
            return res.get('result', {}).get('value')
        async def shot(name):
            await asyncio.sleep(0.5)
            r = await send('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False})
            data = base64.b64decode(r['result']['data'])
            open(os.path.join(SHOTS, name), 'wb').write(data)
            print('shot', name, len(data))
        await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable')
        await send('Page.navigate', {'url': URL})
        await asyncio.sleep(2.5)
        for tab, name in [(1, 'cur-list-policy.png'), (2, 'cur-list-clause.png'), (3, 'cur-list-rule.png'), (4, 'cur-list-group.png')]:
            await ev(f'document.querySelector(\'[data-a="go:{tab}"]\').click()')
            await asyncio.sleep(0.8)
            await shot(name)
        await ev('document.querySelector(\'[data-a="new:3"]\').click()')
        await asyncio.sleep(0.6)
        await shot('cur-rule-form.png')
        await ev('document.querySelector(\'[data-a="back"]\').click()')
        await asyncio.sleep(0.5)
        await ev('document.querySelector(\'[data-a="edit:G1"]\').click()')
        await asyncio.sleep(0.8)
        await shot('cur-group-form.png')
        print('body text group form', (await ev('document.querySelector(".body").innerText'))[:400])
        print('errors', json.dumps([e for e in events if e['method'] in ('Runtime.exceptionThrown', 'Log.entryAdded')], ensure_ascii=False)[:800])
try: asyncio.run(main())
finally:
    proc.terminate()
    try: proc.wait(timeout=5)
    except Exception: proc.kill()
    shutil.rmtree(profile, ignore_errors=True)
