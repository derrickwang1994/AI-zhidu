import asyncio, json, os, subprocess, time, urllib.request, tempfile, shutil, sys
import websockets
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
URL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765/index.html?t=' + str(int(time.time()))
PORT = 9340
profile = tempfile.mkdtemp(prefix='cdp-con-')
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
            if 'exceptionDetails' in res: return ('EXC', res['exceptionDetails'].get('text'), res['exceptionDetails'].get('exception',{}).get('description'))
            return res.get('result', {}).get('value')
        await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable')
        await send('Page.navigate', {'url': URL})
        await asyncio.sleep(3)
        print('title', await ev('document.title'))
        print('main len', await ev('document.querySelector("#main")?.innerHTML.length'))
        for e in events:
            if e['method'] in ('Runtime.exceptionThrown',):
                d = e['params']['exceptionDetails']; print('EXC:', d.get('text'), (d.get('exception') or {}).get('description'), 'line', d.get('lineNumber'), 'col', d.get('columnNumber'), d.get('url'))
            if e['method'] == 'Log.entryAdded' and e['params']['entry'].get('level') == 'error' and 'favicon' not in str(e['params']['entry']):
                print('LOG ERR', e['params']['entry'].get('text'), e['params']['entry'].get('url'))
        # evaluate some state
        print('monitor exists', await ev('!!document.querySelector("#monitor")'))
try: asyncio.run(main())
finally:
    proc.terminate()
    try: proc.wait(timeout=5)
    except Exception: proc.kill()
    shutil.rmtree(profile, ignore_errors=True)
