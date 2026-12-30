import asyncio, json, base64, os, subprocess, time, urllib.request, tempfile, shutil
import websockets
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
PORT = 9341
URL = 'http://127.0.0.1:8765/index.html?v=2'
OUT = r'F:\agentShare\data\demo-backups\shots'
os.makedirs(OUT, exist_ok=True)
profile = tempfile.mkdtemp(prefix='cdp-v2-')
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
            if 'exceptionDetails' in res:
                return 'EXC:' + str(res['exceptionDetails'].get('exception', {}).get('description') or res['exceptionDetails'].get('text'))
            return res.get('result', {}).get('value')
        async def shot(name):
            r = await send('Page.captureScreenshot', {'format': 'png'})
            open(os.path.join(OUT, name), 'wb').write(base64.b64decode(r['result']['data']))
            print('shot', name)
        await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable')
        await send('Emulation.setDeviceMetricsOverride', {'width': 1600, 'height': 1000, 'deviceScaleFactor': 1, 'mobile': False})
        await send('Page.navigate', {'url': URL}); await asyncio.sleep(3)
        print('1 nav', await ev('document.querySelector(\'[data-a="go:1"]\').click(); 1'))
        await asyncio.sleep(0.8)
        print('2 new click', await ev('document.querySelector(\'[data-a="new:1"]\').click(); 1'))
        await asyncio.sleep(0.8)
        print('3 methods', await ev('[...document.querySelector("#publisher").shadowRoot.querySelectorAll(".np-method b")].map(b=>b.textContent)'))
        print('4 kb click', await ev('document.querySelector("#publisher").shadowRoot.querySelector(\'[data-method="kb"]\').click(); document.querySelector("#publisher").shadowRoot.querySelector("#npStageKb").classList.contains("active")'))
        await asyncio.sleep(0.5)
        await shot('v2-modal-kb.png')
        print('5 kb gen', await ev('document.querySelector("#publisher").shadowRoot.querySelector("#npKbGenerate").click(); document.querySelector("#publisher").shadowRoot.querySelector("#npKbGenerate").textContent'))
        await asyncio.sleep(2.0)
        print('6 kb draft', await ev('(()=>{let r=document.querySelector("#publisher").shadowRoot; return {show:r.querySelector("#npKbDraft").style.display, items:r.querySelectorAll("#npKbDraftList .np-kb-draft-item").length, count:r.querySelector("#npKbDraftCount").textContent, names:[...r.querySelectorAll("#npKbDraftList .source-pill")].map(x=>x.textContent)}})()'))
        await shot('v2-modal-kb-draft.png')
        print('7 kb confirm', await ev('document.querySelector("#publisher").shadowRoot.querySelector("#npKbConfirm").click(); document.querySelector("#toast")?.textContent'))
        await asyncio.sleep(1.0)
        print('8 after kb', await ev('({publisher:!!document.querySelector("#publisher"), total:document.querySelector("#total")?.textContent})'))
        # third-party sys
        await ev('document.querySelector(\'[data-a="new:1"]\')?.click()')
        await asyncio.sleep(0.6)
        print('9 sys click', await ev('(()=>{let r=document.querySelector("#publisher")?.shadowRoot; if(!r){return "no publisher"} r.querySelector(\'[data-method="sys"]\').click(); return {active:r.querySelector("#npStageSys").classList.contains("active"),text:r.querySelector("#npSysGenerate").textContent}})()'))
        await asyncio.sleep(0.4)
        await shot('v2-modal-sys.png')
        await ev('document.querySelector("#publisher").shadowRoot.querySelector("#npSysGenerate").click()')
        await asyncio.sleep(2.0)
        print('10 sys draft', await ev('(()=>{let r=document.querySelector("#publisher").shadowRoot; return {show:r.querySelector("#npSysDraft").style.display, items:r.querySelectorAll("#npSysDraftList .np-kb-draft-item").length, sources:[...r.querySelectorAll("#npSysDraftList .source-pill")].map(x=>x.textContent)}})()'))
        await shot('v2-modal-sys-draft.png')
        print('11 sys confirm', await ev('document.querySelector("#publisher").shadowRoot.querySelector("#npSysConfirm").click(); document.querySelector("#toast")?.textContent'))
        await asyncio.sleep(0.8)
        print('12 count', await ev('db.p.length + "|" + db.p.slice(0,6).map(p=>p.name+"["+p.src+"]").join("; ")'))
        # close modal if still there? confirm closes.
        # policy detail tabs
        print('13 open P1', await ev('openItem("P1"); document.querySelector(".head h2")?.textContent'))
        await asyncio.sleep(0.4)
        print('14 tabs', await ev('[...document.querySelectorAll(".body .seg button")].map(b=>b.textContent)'))
        print('15 stat label', await ev('document.querySelector(\'.body [data-a^="stat:"]\')?.textContent'))
        print('16 stat click', await ev('document.querySelector(\'.body [data-a^="stat:"]\').click(); document.querySelector(".head h2")?.textContent'))
        await asyncio.sleep(0.4)
        print('17 stat panel h1/note', await ev('document.querySelector(".body h1")?.textContent'))
        await ev('document.querySelector(".head button").click()'); await asyncio.sleep(0.4)
        # history
        await ev('versions("P1")'); await asyncio.sleep(0.4)
        print('18 hist', await ev('({open:document.querySelectorAll("details.ver[open]").length, details:document.querySelectorAll("details.ver").length, restores:[...document.querySelectorAll("details.ver summary button")].map(b=>b.textContent), note:document.querySelector(".body .note")?.textContent})'))
        await shot('v2-history.png')
        print('19 restore click', await ev('document.querySelector(\'[data-a="restore:P1:1"]\').click(); 1'))
        await asyncio.sleep(0.6)
        print('20 after restore', await ev('({toast:document.querySelector("#toast")?.textContent, h2:document.querySelector(".head h2")?.textContent, v:get("P1").v, body:get("C1").body.slice(0,60), hist:get("P1").hist.map(h=>h.v)})'))
        await shot('v2-restored.png')
        errs = [e for e in events if e['method'] in ('Runtime.exceptionThrown',)]
        print('EXCEPTIONS', len(errs), json.dumps(errs, ensure_ascii=False)[:1500])
try:
    asyncio.run(main())
finally:
    proc.terminate()
    try: proc.wait(timeout=5)
    except Exception: proc.kill()
    shutil.rmtree(profile, ignore_errors=True)
