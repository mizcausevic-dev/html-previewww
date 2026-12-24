"""Captures screenshots/ from the real app. Run from a scratch folder that holds the Studio demo (demo.py)."""
import pathlib,functools,threading,http.server,shutil,os,time
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parent.parent
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(R));H.log_message=lambda *a:None
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8766),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
files={p.as_posix():p.read_text(encoding='utf-8') for p in pathlib.Path('Studio').rglob('*.html')}
SEED='''async files=>{const root=await navigator.storage.getDirectory();let i=0;
 for(const [p,t] of Object.entries(files)){const s=p.split('/');let d=root;for(const n of s.slice(0,-1))d=await d.getDirectoryHandle(n,{create:true});
  const w=await(await d.getFileHandle(s.at(-1),{create:true})).createWritable();await w.write(t);await w.close()}
 window.showDirectoryPicker=async()=>root.getDirectoryHandle('Studio')}'''
S=R/'screenshots';errs=[];net=[]
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1440,'height':900},device_scale_factor=2)
    g.on('pageerror',lambda e:errs.append(str(e)));g.on('request',lambda r:net.append(r.url) if r.url.startswith('http') and ':8766' not in r.url else None)
    g.goto('http://127.0.0.1:8766/index.html');g.evaluate(SEED,files);g.click('nav [data-pick]');g.wait_for_timeout(3500)
    def snap(n):g.mouse.move(2,898);g.wait_for_timeout(900);g.screenshot(path=str(S/n))
    g.select_option('#sort','folder');g.wait_for_timeout(2500);snap('01-gallery.png')
    g.locator('.open[aria-label="Open Revenue pulse"]').click();g.wait_for_timeout(1500);snap('02-inspector.png');g.keyboard.press('Escape')
    g.click('#view >> text=List');g.select_option('#sort','name');g.wait_for_timeout(2500);snap('03-list-sorted.png')
    g.click('#view >> text=Grid');g.click('.menu summary');g.click('#theme');g.click('.menu summary');g.click('#chips >> text=marketing');g.locator('#zoom').fill('520');g.wait_for_timeout(2500);snap('04-light-folder.png')
    g.locator('#zoom').fill('280');g.click('.menu summary');g.click('#theme');g.click('#device >> text=Phone');g.click('.menu summary');g.click('#chips >> text=All pages');g.wait_for_timeout(2500);snap('05-phone-width.png')
    print('pages',len(files),g.inner_text('#status'),'errors',errs,'external requests',net)
    T=R/'source/tall';T.mkdir(exist_ok=True)
    g=b.new_page(viewport={'width':720,'height':980},device_scale_factor=2)
    g.goto('http://127.0.0.1:8766/index.html');g.evaluate(SEED,files);g.click('nav [data-pick]');g.wait_for_timeout(3000)
    def tsnap(n):g.mouse.move(2,978);g.wait_for_timeout(900);g.screenshot(path=str(T/n))
    g.locator('#zoom').fill('300');g.select_option('#sort','folder');g.wait_for_timeout(2000);tsnap('01.png')
    g.locator('.open[aria-label="Open Orbit landing page"]').click();g.click('#pdevice >> text=Fit');g.wait_for_timeout(1500);tsnap('02.png');g.keyboard.press('Escape')
    g.click('#view >> text=List');g.select_option('#sort','name');g.wait_for_timeout(2000);tsnap('03.png')
    g.click('#view >> text=Grid');g.click('.menu summary');g.click('#theme');g.click('.menu summary');g.click('#chips >> text=marketing');g.wait_for_timeout(2000);tsnap('04.png')
    g.click('.menu summary');g.click('#theme');g.click('#device >> text=Phone');g.click('.menu summary');g.click('#chips >> text=All pages');g.wait_for_timeout(2000);tsnap('05.png')
    b.close()
srv.shutdown()
