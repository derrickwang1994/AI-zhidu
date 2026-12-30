import asyncio, json, subprocess, time, urllib.request, tempfile, shutil
import websockets

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
PORT = 9336
URL = 'http://127.0.0.1:8765/index.html'
profile = tempfile.mkdtemp(prefix='cdp-ver-')
proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', f'--remote-debugging-port={PORT}', f'--user-data-dir={profile}', '--window-size=1400,900', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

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
            await ws.send(json.dumps({'id': mid, 'method': method, 'params': params or {}}))
            while True:
                msg = json.loads(await ws.recv())
                if msg.get('id') == mid:
                    return msg
                events.append(msg)
        async def ev(expr):
            r = await send('Runtime.evaluate', {'expression': expr, 'returnByValue': True})
            res = r.get('result', {})
            if 'exceptionDetails' in res:
                print('EXC', res['exceptionDetails'].get('text'))
            return res.get('result', {}).get('value')
        async def click(sel):
            ok = await ev("(()=>{let e=document.querySelector(%s);if(!e)return false;e.click();return true})()" % json.dumps(sel))
            print('click', sel, ok)
            await asyncio.sleep(0.6)
        await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable')
        await send('Page.navigate', {'url': URL})
        await asyncio.sleep(3)
        await click('[data-a="go:1"]')
        await click('[data-a="open:P1"]')
        await click('[data-a="hist:P1"]')
        print('hist title', await ev("document.querySelector('.head h2')?.textContent"))
        print('version bodies', await ev("document.querySelectorAll('.body details').length"))
        print('orig-doc in version', await ev("document.querySelectorAll('.body .orig-doc').length"))
        await click('.body details summary')
        print('after expand orig-doc', await ev("document.querySelectorAll('.body .orig-doc').length"))
        print('has origin link', await ev("document.querySelectorAll('[data-a^=\"origin:\"]').length"))
        await click('[data-a^="origin:"]')
        print('origin panel title', await ev("document.querySelector('.head h2')?.textContent"), 'paras', await ev("document.querySelectorAll('.body .orig-doc p').length"))
        # check version compare view works
        await click('[data-a="back"]')
        await click('[data-a="open:P1"]')
        await click('[data-a="ptab:1"]')
        await click('[data-a^="open:C"]')
        print('clause detail title', await ev("document.querySelector('.head h2')?.textContent"))
        await click('[data-a^="origin:"]')
        print('clause origin title', await ev("document.querySelector('.head h2')?.textContent"), 'focus', await ev("document.querySelectorAll('.body .orig-doc p.focus').length"), 'paras', await ev("document.querySelectorAll('.body .orig-doc p').length"))
        for e in events:
            if e['method'] == 'Runtime.exceptionThrown':
                print('RUNTIME EXC', json.dumps(e['params'], ensure_ascii=False)[:500])
        print('done')

try:
    asyncio.run(main())
finally:
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except Exception:
        proc.kill()
    shutil.rmtree(profile, ignore_errors=True)
