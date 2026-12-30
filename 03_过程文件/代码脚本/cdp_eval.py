import asyncio, json, os, subprocess, time, urllib.request, tempfile, shutil, sys
import websockets
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
URL = 'http://127.0.0.1:8765/index.html?t=' + str(int(time.time()))
PORT = 9345
EXPR_FILE = sys.argv[1]
profile = tempfile.mkdtemp(prefix='cdp-eval-')
proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', f'--remote-debugging-port={PORT}', f'--user-data-dir={profile}', '--window-size=1500,950', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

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
    expr = open(EXPR_FILE, encoding='utf-8').read()
    async with websockets.connect(get_ws(), max_size=40_000_000) as ws:
        mid = 0
        async def send(method, params=None):
            nonlocal mid; mid += 1; myid = mid
            await ws.send(json.dumps({'id': myid, 'method': method, 'params': params or {}}))
            while True:
                msg = json.loads(await ws.recv())
                if msg.get('id') == myid: return msg
        async def ev(expression):
            r = await send('Runtime.evaluate', {'expression': expression, 'returnByValue': True, 'awaitPromise': True})
            res = r.get('result', {})
            if 'exceptionDetails' in res:
                return ('EXC', res['exceptionDetails'].get('text'), str((res['exceptionDetails'].get('exception') or {}).get('description'))[:400])
            return res.get('result', {}).get('value')
        await send('Page.enable'); await send('Runtime.enable')
        await send('Page.navigate', {'url': URL})
        for _ in range(40):
            await asyncio.sleep(0.5)
            if await ev("typeof window.render==='function'||typeof db!=='undefined'"): break
        await asyncio.sleep(1)
        v = await ev(expr)
        if isinstance(v, (dict, list)):
            print(json.dumps(v, ensure_ascii=False, indent=1)[:20000])
        else:
            print(v)
try: asyncio.run(main())
finally:
    proc.terminate()
    try: proc.wait(timeout=5)
    except Exception: proc.kill()
    shutil.rmtree(profile, ignore_errors=True)
