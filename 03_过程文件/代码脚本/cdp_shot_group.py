import asyncio, json, base64, os, subprocess, sys, time, urllib.request, tempfile, shutil
import websockets

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
PORT = 9333
URL = 'http://127.0.0.1:8765/index.html'
OUT = r'F:\agentShare\data\demo-backups\shots'
os.makedirs(OUT, exist_ok=True)
profile = tempfile.mkdtemp(prefix='cdp-shot-')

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
        async def reader_task():
            while True:
                try:
                    msg = json.loads(await ws.recv())
                    events.append(msg)
                except Exception:
                    break
        task = asyncio.create_task(reader_task())
        async def ev(expr):
            r = await send('Runtime.evaluate', {'expression': expr, 'returnByValue': True, 'awaitPromise': True})
            res = r.get('result', {}).get('result', {})
            if 'exceptionDetails' in r.get('result', {}):
                print('EVAL EXC', expr[:80], r['result']['exceptionDetails'].get('text'))
            return res.get('value')
        async def shot(name):
            r = await send('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False})
            data = base64.b64decode(r['result']['data'])
            open(os.path.join(OUT, name), 'wb').write(data)
            print('shot', name, len(data))
        await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable')
        await send('Emulation.setDeviceMetricsOverride', {'width': 1600, 'height': 1000, 'deviceScaleFactor': 1, 'mobile': False})
        await send('Page.navigate', {'url': URL})
        await asyncio.sleep(3)
        print('title', await ev('document.title'))
        await ev('document.querySelector(\'[data-a="go:4"]\').click()')
        await asyncio.sleep(1)
        await shot('g-list.png')
        print('open G1?', await ev('!!document.querySelector(\'[data-a="open:G1"]\')'))
        await ev('document.querySelector(\'[data-a="open:G1"]\').click()')
        await asyncio.sleep(1)
        await shot('g-detail.png')
        print('head', await ev('document.querySelector(".head h2")?.textContent'))
        print('body text', (await ev('document.querySelector(".body").innerText'))[:900])
        print('errors', json.dumps([e for e in events if e['method'] in ('Runtime.exceptionThrown', 'Log.entryAdded')], ensure_ascii=False)[:1200])
        task.cancel()

try:
    asyncio.run(main())
finally:
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except Exception:
        proc.kill()
    shutil.rmtree(profile, ignore_errors=True)
